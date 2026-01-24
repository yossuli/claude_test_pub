import argparse
import glob
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime


def parse_iso_time(ts_str):
    """ISO8601形式の文字列をdatetimeオブジェクトに変換"""
    try:
        # Python 3.11+なら fromisoformat で 'Z' 対応済みだが、
        # 古いバージョンのために 'Z' を除去して対処
        if ts_str.endswith("Z"):
            ts_str = ts_str[:-1]
        return datetime.fromisoformat(ts_str)
    except:
        return None


def load_config(config_path, ignore_groups, apply_groups):
    """設定ファイルを読み込み、session_id -> group_name のマッピングを作成する"""
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        session_to_group = {}
        failed_sessions = set()

        # failedセッションを収集
        if "failed" in config and isinstance(config["failed"], dict):
            for group_name, session_ids in config["failed"].items():
                if isinstance(session_ids, list):
                    failed_sessions.update(session_ids)

        for group_name, session_ids in config.items():
            if group_name == "ignore" or group_name == "failed" or group_name in ignore_groups:
                continue
            if apply_groups and group_name not in apply_groups:
                continue
            if isinstance(session_ids, list):
                for sid in session_ids:
                    session_to_group[sid] = group_name
        return config, session_to_group, failed_sessions
    except Exception as e:
        print(f"エラー: 設定ファイル読み込み失敗: {e}")
        sys.exit(1)


def parse_ignore_groups(ignore_group_args):
    groups = []
    for item in ignore_group_args or []:
        for name in item.split(","):
            name = name.strip()
            if name:
                groups.append(name)
    return set(groups)


def parse_apply_groups(apply_group_args):
    groups = []
    for item in apply_group_args or []:
        for name in item.split(","):
            name = name.strip()
            if name:
                groups.append(name)
    return set(groups)


def should_exclude_outlier(total_value, mean_value, percent, direction):
    if percent is None:
        return False
    if percent <= 0 or mean_value <= 0:
        return False
    threshold = mean_value * (percent / 100.0)
    if direction == "low":
        return (mean_value - total_value) > threshold
    if direction == "both":
        return abs(total_value - mean_value) > threshold
    return (total_value - mean_value) > threshold


def resolve_outlier_target(target):
    target_map = {
        "total": "total",
        "new": "new",
        "cache": "cache",
        "out": "out",
        "calls": "calls",
        "duration": "duration",
        "time": "duration",
    }
    return target_map.get(target)


def resolve_outlier_direction(direction):
    direction_map = {"high": "high", "low": "low", "both": "both"}
    return direction_map.get(direction)


def calculate_std_dev(values, mean):
    """
    標準偏差を計算する

    Args:
        values: 値のリスト
        mean: 平均値

    Returns:
        標準偏差（値が1つ以下の場合は0）
    """
    if len(values) <= 1:
        return 0.0
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return math.sqrt(variance)


def get_color_by_deviation(value, mean, std_dev, values=None):
    """
    平均値と標準偏差（または範囲）に基づいて5段階で色分けする

    データが少ない場合（2個以下）は範囲ベース、3個以上は標準偏差ベースで色分け

    色分けルール（標準偏差ベース）:
    - 平均 - 1.5σ以下: 非常に低い（青）
    - 平均 - 1.5σ ～ 平均 - 0.8σ: 低い（シアン）
    - 平均 - 0.8σ ～ 平均 + 0.8σ: 平均（デフォルト、色なし）
    - 平均 + 0.8σ ～ 平均 + 1.5σ: 高い（黄）
    - 平均 + 1.5σ以上: 非常に高い（赤）

    色分けルール（範囲ベース、データが2個の場合）:
    - 最小値: 低い（シアン）
    - 最大値: 高い（黄）

    Args:
        value: 評価する値
        mean: 平均値
        std_dev: 標準偏差
        values: 値のリスト（範囲ベースの色分けに使用、オプション）

    Returns:
        ANSIカラーコード（平均範囲内の場合は空文字列）
    """
    # データが1個の場合は色分けしない
    if values and len(values) <= 1:
        return ""

    # データが2個の場合は範囲ベースで色分け
    if values and len(values) == 2:
        min_val = min(values)
        max_val = max(values)
        if value == min_val:
            return "\033[96m"  # シアン（低い）
        elif value == max_val:
            return "\033[93m"  # 黄（高い）
        else:
            return ""  # デフォルト

    # 標準偏差が0の場合は全て平均として扱う
    if std_dev == 0:
        return ""

    # データが3個以上の場合は標準偏差ベースで色分け
    # 閾値を調整して、より多くの値に色がつくようにする
    deviation = (value - mean) / std_dev

    # 閾値: ±1.5σで青/赤、±0.8σでシアン/黄、それ以外は色なし
    # これにより、より多くの外れ値に色がつく
    if deviation <= -1.5:
        return "\033[94m"  # 青（非常に低い）
    elif deviation <= -0.8:
        return "\033[96m"  # シアン（低い）
    elif deviation <= 0.8:
        return ""  # デフォルト（平均範囲内）
    elif deviation <= 1.5:
        return "\033[93m"  # 黄（高い）
    else:
        return "\033[91m"  # 赤（非常に高い）


def analyze_directory(
    target_dir,
    detail_level,
    ignore_groups,
    apply_groups,
    outlier_target,
    outlier_percent,
    outlier_direction,
    clamp_negative_duration,
    show_failed,
    config_path=None,
):
    target_dir = os.path.expanduser(target_dir)
    if config_path is None:
        config_path = os.path.join(target_dir, "sessions_config.json")
    else:
        config_path = os.path.expanduser(config_path)

    log_files = glob.glob(os.path.join(target_dir, "*.jsonl"))
    if not log_files:
        print(f"エラー: '{target_dir}' に .jsonl ファイルがありません。")
        sys.exit(1)

    # config読み込み
    config, session_to_group, failed_sessions = load_config(
        config_path, ignore_groups, apply_groups
    )

    # データ構造: sessions_data[session_id] = [ {turn_data}, ... ]
    sessions_data = defaultdict(list)
    active_turns = {}

    # --- ログ解析処理 ---
    for log_path in log_files:
        try:
            with open(log_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                        sid = entry.get("sessionId")

                        if not sid or sid not in session_to_group:
                            continue

                        # タイムスタンプ取得
                        ts_str = entry.get("timestamp")
                        current_dt = parse_iso_time(ts_str) if ts_str else None

                        msg = entry.get("message", {})
                        if not msg and entry.get("type") == "message":
                            msg = entry

                        role = msg.get("role")
                        content = msg.get("content")

                        # 1. ユーザー入力 (New Turn)
                        is_tool_result = False
                        if isinstance(content, list):
                            for item in content:
                                if (
                                    isinstance(item, dict)
                                    and item.get("type") == "tool_result"
                                ):
                                    is_tool_result = True
                                    break

                        if role == "user" and not is_tool_result:
                            # 前のターンがあれば確定して保存
                            if sid in active_turns:
                                sessions_data[sid].append(active_turns[sid])

                            user_text = "（テキストなし）"
                            if isinstance(content, str):
                                user_text = content
                            elif isinstance(content, list):
                                texts = [
                                    c.get("text", "")
                                    for c in content
                                    if c.get("type") == "text"
                                ]
                                if texts:
                                    user_text = " ".join(texts)

                            # プロンプト表示用に整形
                            clean_prompt = user_text.replace("\n", " ")
                            if len(clean_prompt) > 80:
                                clean_prompt = clean_prompt[:80] + "..."

                            # 新しいターンを開始
                            active_turns[sid] = {
                                "timestamp": ts_str[:19] if ts_str else "Unknown",
                                "start_dt": current_dt,  # 開始時間
                                "end_dt": current_dt,  # 終了時間（随時更新）
                                "duration": 0.0,  # 計算結果
                                "prompt": clean_prompt,
                                "api_calls": 0,
                                "new_input": 0,
                                "cache_read": 0,
                                "output": 0,
                            }

                        # 2. AI応答 (Usage集計 & 時間更新)
                        elif role == "assistant":
                            if sid in active_turns:
                                t = active_turns[sid]

                                # 時間の更新（最後のメッセージ時刻を終了時刻とする）
                                if current_dt and t["start_dt"]:
                                    t["end_dt"] = current_dt
                                    duration = (
                                        t["end_dt"] - t["start_dt"]
                                    ).total_seconds()
                                    # 非同期処理によりマイナスになる場合は0に丸める
                                    if clamp_negative_duration and duration < 0:
                                        duration = 0.0
                                    t["duration"] = duration

                                usage = entry.get("usage") or msg.get("usage")
                                if usage:
                                    t["api_calls"] += 1
                                    t["new_input"] += usage.get(
                                        "input_tokens", 0
                                    ) + usage.get("cache_creation_input_tokens", 0)
                                    t["cache_read"] += usage.get(
                                        "cache_read_input_tokens", 0
                                    )
                                    t["output"] += usage.get("output_tokens", 0)

                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass

    # 最後のターンを回収
    for sid, turn in active_turns.items():
        sessions_data[sid].append(turn)

    # --- 出力表示設定 ---
    mode_str = "Summary Only"
    if detail_level == 1:
        mode_str = "Session Level"
    if detail_level >= 2:
        mode_str = "Turn Level (Full Detail)"

    print(f"Target Directory: {target_dir}")
    print(f"Display Mode:     {mode_str} (Level {detail_level})")

    # ヘッダー（Level 2の場合はPROMPT列を追加）
    if detail_level >= 2:
        header = f"{'GROUP / SESSION / TIMESTAMP':<50} | {'TIME':<8} | {'CALLS':<6} | {'IN(New)':<9} | {'CACHE':<10} | {'OUT':<7} | {'PROMPT'}"
    else:
        header = f"{'GROUP / SESSION / TIMESTAMP':<50} | {'TIME':<8} | {'CALLS':<6} | {'IN(New)':<9} | {'CACHE':<10} | {'OUT':<7}"
    print("-" * len(header))
    print(header)
    print("-" * len(header))

    # グループのリストを作成（最後のグループを判定するため）
    # failed, related, ignoreなどのメタデータキーを除外
    groups_to_display = [
        (group_name, session_ids)
        for group_name, session_ids in config.items()
        if group_name not in ["failed", "related", "ignore"]
        and group_name not in ignore_groups
        and (not apply_groups or group_name in apply_groups)
        and isinstance(session_ids, list)
    ]

    for group_idx, (group_name, session_ids) in enumerate(groups_to_display):
        # デフォルトではfailedセッションを除外、show_failed=Trueの場合のみ含める
        if show_failed:
            valid_sids = [sid for sid in session_ids if sid in sessions_data]
        else:
            valid_sids = [sid for sid in session_ids if sid in sessions_data and sid not in failed_sessions]

        session_stats_list = []

        for sid in valid_sids:
            turns = sessions_data[sid]
            s_new = sum(t["new_input"] for t in turns)
            s_cache = sum(t["cache_read"] for t in turns)
            s_out = sum(t["output"] for t in turns)
            s_calls = sum(t["api_calls"] for t in turns)
            s_duration = sum(t["duration"] for t in turns)

            session_stats_list.append(
                {
                    "id": sid,
                    "new": s_new,
                    "cache": s_cache,
                    "out": s_out,
                    "calls": s_calls,
                    "duration": s_duration,
                    "turns": turns,
                }
            )

        if (
            outlier_target is not None
            and outlier_percent is not None
            and session_stats_list
        ):
            if outlier_target == "total":
                values = [
                    s["new"] + s["cache"] + s["out"]
                    for s in session_stats_list
                ]
            else:
                values = [s[outlier_target] for s in session_stats_list]
            mean_value = sum(values) / len(values)
            session_stats_list = [
                s
                for s in session_stats_list
                if not should_exclude_outlier(
                    s["new"] + s["cache"] + s["out"]
                    if outlier_target == "total"
                    else s[outlier_target],
                    mean_value,
                    outlier_percent,
                    outlier_direction,
                )
            ]

        # グループ集計
        g_new = sum(s["new"] for s in session_stats_list)
        g_cache = sum(s["cache"] for s in session_stats_list)
        g_out = sum(s["out"] for s in session_stats_list)
        g_calls = sum(s["calls"] for s in session_stats_list)
        g_duration = sum(s["duration"] for s in session_stats_list)

        count = len(valid_sids)
        if outlier_percent is not None:
            count = len(session_stats_list)
        if count == 0:
            if detail_level >= 2:
                print(
                    f"{group_name:<50} | {'-':^8} | {'0':^6} | {'-':^9} | {'-':^10} | {'-':^7} | {'-':^6}"
                )
            else:
                print(
                    f"{group_name:<50} | {'-':^8} | {'0':^6} | {'-':^9} | {'-':^10} | {'-':^7}"
                )
            continue

        # Level 0以上: グループ行（平均値）を表示
        avg_new = g_new / count
        avg_cache = g_cache / count
        avg_out = g_out / count
        avg_duration = g_duration / count  # 平均所要時間

        if detail_level >= 2:
            print(
                f"{group_name:<50} | {avg_duration:>7.1f}s | {count:^6} | {avg_new:>9,.0f} | {avg_cache:>10,.0f} | {avg_out:>7,.0f} | {'-':^6}"
            )
        else:
            print(
                f"{group_name:<50} | {avg_duration:>7.1f}s | {count:^6} | {avg_new:>9,.0f} | {avg_cache:>10,.0f} | {avg_out:>7,.0f}"
            )

        # Level 1以上: セッション行を表示
        if detail_level >= 1:
            # 標準偏差を計算（色分けに使用）
            durations = [s['duration'] for s in session_stats_list]
            calls_list = [s['calls'] for s in session_stats_list]
            new_list = [s['new'] for s in session_stats_list]
            cache_list = [s['cache'] for s in session_stats_list]
            out_list = [s['out'] for s in session_stats_list]

            duration_std = calculate_std_dev(durations, avg_duration)
            calls_std = calculate_std_dev(calls_list, g_calls / count if count > 0 else 0)
            new_std = calculate_std_dev(new_list, avg_new)
            cache_std = calculate_std_dev(cache_list, avg_cache)
            out_std = calculate_std_dev(out_list, avg_out)

            for s in session_stats_list:
                tree_prefix = "  └─ "
                sid = s["id"]

                # failedセッションは赤く表示（ANSIカラーコードあり/なしで表示用とパディング用を分ける）
                # show_failedがTrueの場合のみfailedセッションが表示されるが、
                # 表示される場合は常に赤くする
                if sid in failed_sessions:
                    sid_colored = f"\033[91m{sid}\033[0m"
                    sid_for_padding = sid  # パディング計算用（ANSIコードなし）
                else:
                    sid_colored = sid
                    sid_for_padding = sid

                # パディングを手動で計算（ANSIコード分の長さを除外）
                padding_needed = 50 - len(tree_prefix) - len(sid_for_padding)
                sid_display = tree_prefix + sid_colored + " " * padding_needed

                # 平均値と標準偏差（または範囲）に基づいて5段階で色分け
                # データが少ない場合は範囲ベース、多い場合は標準偏差ベース
                duration_color = get_color_by_deviation(s['duration'], avg_duration, duration_std, durations)
                calls_color = get_color_by_deviation(s['calls'], g_calls / count if count > 0 else 0, calls_std, calls_list)
                new_color = get_color_by_deviation(s['new'], avg_new, new_std, new_list)
                cache_color = get_color_by_deviation(s['cache'], avg_cache, cache_std, cache_list)
                out_color = get_color_by_deviation(s['out'], avg_out, out_std, out_list)

                # 色付き表示文字列を作成
                duration_display = f"{duration_color}{s['duration']:>7.1f}s\033[0m" if duration_color else f"{s['duration']:>7.1f}s"
                calls_display = f"{calls_color}{s['calls']:^6}\033[0m" if calls_color else f"{s['calls']:^6}"
                new_display = f"{new_color}{s['new']:>9,}\033[0m" if new_color else f"{s['new']:>9,}"
                cache_display = f"{cache_color}{s['cache']:>10,}\033[0m" if cache_color else f"{s['cache']:>10,}"
                out_display = f"{out_color}{s['out']:>7,}\033[0m" if out_color else f"{s['out']:>7,}"

                if detail_level >= 2:
                    print(
                        f"{sid_display} | {duration_display} | {calls_display} | {new_display} | {cache_display} | {out_display} | {'-':^6}"
                    )
                else:
                    print(
                        f"{sid_display} | {duration_display} | {calls_display} | {new_display} | {cache_display} | {out_display}"
                    )

                # Level 2以上: ターン行を表示
                if detail_level >= 2:
                    for t in s["turns"]:
                        ts_display = "       └ " + t["timestamp"][11:]  # 時刻のみ
                        if len(ts_display) > 48:
                            ts_display = ts_display[:48]
                        print(
                            f"{ts_display:<50} | {t['duration']:>7.1f}s | {t['api_calls']:^6} | {t['new_input']:>9,} | {t['cache_read']:>10,} | {t['output']:>7,} | {t['prompt']}"
                        )

            # detail_level >= 1の場合、各グループの後に横線を追加（最後のグループ以外）
            if detail_level >= 1 and group_idx < len(groups_to_display) - 1:
                print("-" * len(header))

    print("-" * len(header))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze Claude token usage and time.")
    parser.add_argument("dir", help="Target directory")
    parser.add_argument(
        "-I",
        "--ignore-group",
        action="append",
        default=[],
        help="Ignore group names (comma-separated, repeatable)",
    )
    parser.add_argument(
        "-A",
        "--apply-group",
        action="append",
        default=[],
        help="Apply group names (comma-separated, repeatable)",
    )
    parser.add_argument(
        "-O",
        "--exclude-outliers",
        nargs="+",
        metavar="ARG",
        default=None,
        help=(
            "Exclude outliers by TARGET mean±n%% "
            "(e.g. -O total 50 [high|low|both])"
        ),
    )

    parser.add_argument(
        "-d",
        "--detail",
        nargs="?",
        const=1,
        type=int,
        default=0,
        help="Detail level: 0=Group Avg, 1=Sessions, 2=Turns",
    )

    parser.add_argument(
        "-C",
        "--clamp-negative-duration",
        action="store_true",
        help="Clamp negative durations to 0 (for async processing results)",
    )
    parser.add_argument(
        "-c",
        "--config",
        default=None,
        help="Path to sessions_config.json (default: <target_dir>/sessions_config.json)",
    )
    parser.add_argument(
        "-F",
        "--show-failed",
        action="store_true",
        help="Show failed sessions (highlighted in red, hidden by default)",
    )

    args = parser.parse_args()
    ignore_groups = parse_ignore_groups(args.ignore_group)
    apply_groups = parse_apply_groups(args.apply_group)
    outlier_target = None
    outlier_percent = None
    outlier_direction = "high"
    if args.exclude_outliers:
        if len(args.exclude_outliers) < 2:
            print("エラー: -O は TARGET と PERCENT を指定してください。")
            sys.exit(1)
        outlier_target = resolve_outlier_target(args.exclude_outliers[0])
        if outlier_target is None:
            print(
                "エラー: -O TARGET は total/new/cache/out/calls/duration/time のいずれかを指定してください。"
            )
            sys.exit(1)
        try:
            outlier_percent = float(args.exclude_outliers[1])
        except ValueError:
            print("エラー: -O PERCENT は数値で指定してください。")
            sys.exit(1)
        if len(args.exclude_outliers) >= 3:
            outlier_direction = resolve_outlier_direction(
                args.exclude_outliers[2]
            )
            if outlier_direction is None:
                print(
                    "エラー: -O DIRECTION は high/low/both を指定してください。"
                )
                sys.exit(1)

    analyze_directory(
        args.dir,
        args.detail,
        ignore_groups,
        apply_groups,
        outlier_target,
        outlier_percent,
        outlier_direction,
        args.clamp_negative_duration,
        args.show_failed,
        args.config,
    )
