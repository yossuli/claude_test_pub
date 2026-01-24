import argparse
import glob
import json
import os
import sys
import unicodedata
from collections import defaultdict
from datetime import datetime


def load_config(config_path):
    """設定ファイルを読み込む"""
    if not os.path.exists(config_path):
        return {}, set()
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        # failedセッションを収集
        failed_sessions = set()
        if "failed" in config and isinstance(config["failed"], dict):
            for group_name, session_ids in config["failed"].items():
                if isinstance(session_ids, list):
                    failed_sessions.update(session_ids)

        return config, failed_sessions
    except:
        return {}, set()


def parse_iso_time(ts_str):
    """ISO8601形式の文字列をdatetimeオブジェクトに変換"""
    try:
        if ts_str.endswith("Z"):
            ts_str = ts_str[:-1]
        return datetime.fromisoformat(ts_str)
    except:
        return None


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
        "calls": "calls",
        "total": "calls",
        "time": "duration",
        "duration": "duration",
    }
    return target_map.get(target)


def resolve_outlier_direction(direction):
    direction_map = {"high": "high", "low": "low", "both": "both"}
    return direction_map.get(direction)


def sanitize_target_text(text, max_width=40):
    """
    ターゲットテキストを半角文字のみに変換し、指定幅に収める

    Args:
        text: 変換するテキスト
        max_width: 最大幅（半角文字数）

    Returns:
        全角文字を*に置換し、幅を制限したテキスト
    """
    if not text:
        return ""

    result = []
    current_width = 0

    for char in text:
        # 文字の幅を取得（'F'=全角, 'W'=全角, 'H'=半角, 'Na'=半角, 'A'=曖昧）
        width = unicodedata.east_asian_width(char)

        if width in ('F', 'W', 'A'):  # 全角文字または曖昧な文字
            char = '*'
            char_width = 1
        else:  # 半角文字
            char_width = 1

        # 幅制限チェック
        if current_width + char_width > max_width:
            break

        result.append(char)
        current_width += char_width

    return ''.join(result)


def extract_all_tool_calls(
    target_dir,
    ignore_groups,
    apply_groups,
    outlier_target,
    outlier_percent,
    outlier_direction,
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

    # Config読み込み
    config, failed_sessions = load_config(config_path)
    ignored_sids = set()
    for group_name, sids in config.items():
        if group_name in ignore_groups:
            ignored_sids.update(sids)
    apply_sids = set()
    if apply_groups:
        for group_name, sids in config.items():
            if group_name in apply_groups:
                apply_sids.update(sids)

    # データ構造
    tool_history = defaultdict(list)
    session_timestamps = {}
    session_durations = {}

    print(f"Target Directory: {target_dir}")
    print(f"Log Files:        {len(log_files)}")
    print("-" * 120)

    # --- ログ読み込み ---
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
                        if not sid:
                            continue

                        ts = entry.get("timestamp", "Unknown")[:19]
                        if sid not in session_timestamps:
                            session_timestamps[sid] = ts

                        msg = entry.get("message", {})
                        if not msg and entry.get("type") == "message":
                            msg = entry

                        role = msg.get("role")
                        content = msg.get("content")

                        if role == "assistant" and isinstance(content, list):
                            for block in content:
                                if (
                                    isinstance(block, dict)
                                    and block.get("type") == "tool_use"
                                ):
                                    tool_name = block.get("name")
                                    tool_input = block.get("input", {})

                                    # ターゲット情報の抽出（ツール種別ごとの主要な引数）
                                    target_info = ""

                                    if tool_name == "Skill":
                                        target_info = tool_input.get("skill", "")

                                    elif tool_name in ["Read", "Write"]:
                                        path = tool_input.get("file_path", "")
                                        home = os.path.expanduser("~")
                                        target_info = path.replace(
                                            home, "~"
                                        )  # パス短縮

                                    elif tool_name == "Bash":
                                        cmd = tool_input.get("command", "")
                                        # 改行をスペースに置換し、長すぎる場合は丸める
                                        target_info = cmd.replace("\n", " ")
                                        if len(target_info) > 60:
                                            target_info = target_info[:57] + "..."

                                    elif tool_name == "Grep":
                                        pattern = tool_input.get("pattern", "")
                                        path = tool_input.get(
                                            "path", ""
                                        ) or tool_input.get("include", "")
                                        target_info = f"'{pattern}' in {path}"

                                    elif tool_name == "Glob":
                                        target_info = tool_input.get("pattern", "")

                                    # その他のツールは入力の最初の値をとりあえず表示
                                    if not target_info and tool_input:
                                        # 辞書の最初の値を文字列化
                                        first_val = next(iter(tool_input.values()))
                                        if isinstance(first_val, str):
                                            target_info = first_val[:50]

                                    tool_history[sid].append(
                                        {
                                            "timestamp": ts,
                                            "tool_name": tool_name,
                                            "target": target_info,
                                            "input": tool_input,
                                        }
                                    )
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass

    for sid, calls in tool_history.items():
        timestamps = []
        for call in calls:
            ts = parse_iso_time(call.get("timestamp", ""))
            if ts:
                timestamps.append(ts)
        if len(timestamps) >= 2:
            session_durations[sid] = (max(timestamps) - min(timestamps)).total_seconds()
        else:
            session_durations[sid] = 0.0

    # --- グループ分け処理 ---
    groups_to_process = [
        (g, sids)
        for g, sids in config.items()
        if g not in ignore_groups and (not apply_groups or g in apply_groups)
    ]
    configured_sids = set()
    for group_name, sids in config.items():
        if group_name in ignore_groups:
            continue
        if apply_groups and group_name not in apply_groups:
            continue
        configured_sids.update(sids)

    for sid in ignored_sids:
        tool_history.pop(sid, None)
        session_timestamps.pop(sid, None)
    if apply_groups:
        for sid in list(tool_history.keys()):
            if sid not in apply_sids:
                tool_history.pop(sid, None)
                session_timestamps.pop(sid, None)

    # sessions_config.jsonに含まれていないセッションを除外
    for sid in list(tool_history.keys()):
        if sid not in configured_sids:
            tool_history.pop(sid, None)
            session_timestamps.pop(sid, None)

    # --- 表示ループ ---
    # ターゲットカラムの幅を40に縮小
    header = f"{'TIMESTAMP':<20} | {'TOOL':<10} | {'TARGET (Command / File / Skill)':<40} | {'ARGS (Others)'}"

    for group_name, sids in groups_to_process:
        valid_sids = [sid for sid in sids if sid in tool_history]
        valid_sids.sort(key=lambda x: session_timestamps.get(x, ""))

        if (
            outlier_target is not None
            and outlier_percent is not None
            and valid_sids
        ):
            if outlier_target == "calls":
                values = [len(tool_history[sid]) for sid in valid_sids]
            else:
                values = [session_durations.get(sid, 0.0) for sid in valid_sids]
            mean_value = sum(values) / len(values)
            valid_sids = [
                sid
                for sid in valid_sids
                if not should_exclude_outlier(
                    len(tool_history[sid])
                    if outlier_target == "calls"
                    else session_durations.get(sid, 0.0),
                    mean_value,
                    outlier_percent,
                    outlier_direction,
                )
            ]

        if not valid_sids:
            continue

        print(f"\n{'=' * 120}")
        print(f"GROUP: {group_name}")
        print(f"{'=' * 120}")

        for sid in valid_sids:
            calls = tool_history[sid]

            # failedセッションは赤く表示
            if sid in failed_sessions:
                sid_display = f"\033[91m{sid}\033[0m"
            else:
                sid_display = sid

            print(f"\n  GROUP: {group_name} | Session: {sid_display}")
            print(f"  {'-' * 116}")
            print(f"  {header}")
            print(f"  {'-' * 116}")

            for call in calls:
                t_name = call["tool_name"]
                t_input = call["input"].copy()

                # 詳細カラムに表示済みの情報は、ARGSカラムから削除してスッキリさせる
                if t_name == "Skill":
                    t_input.pop("skill", None)
                elif t_name == "Read":
                    t_input.pop("file_path", None)
                elif t_name == "Write":
                    t_input.pop("file_path", None)
                    t_input.pop("content", None)  # Writeの中身は長すぎるので非表示
                elif t_name == "Bash":
                    t_input.pop("command", None)
                elif t_name == "Grep":
                    t_input.pop("pattern", None)
                    t_input.pop("path", None)
                elif t_name == "Glob":
                    t_input.pop("pattern", None)

                args_display = str(t_input) if t_input else ""
                if len(args_display) > 40:
                    args_display = args_display[:37] + "..."

                # 色分け (ANSIエスケープシーケンス)
                # Skill: Cyan, Bash: Green, Read: Yellow, Write: Red
                t_color = t_name
                if t_name == "Skill":
                    t_color = f"\033[96m{t_name}\033[0m"
                elif t_name == "Bash":
                    t_color = f"\033[92m{t_name}\033[0m"
                elif t_name == "Read":
                    t_color = f"\033[93m{t_name}\033[0m"
                elif t_name == "Write":
                    t_color = f"\033[91m{t_name}\033[0m"

                # ANSIコード分の長さズレ補正のため、formatではなく文字列結合でパディング調整
                # (簡易的にcolor付き文字列の長さをツール名本来の長さに合わせる処理は複雑になるため、
                #  ここではカラム幅を少し余裕を持たせて対応)

                # 出力
                # 色コードを含むため、ljustでのパディングが崩れるのを防ぐために
                # 色なしの長さを計算してスペースを付与
                padding = " " * (10 - len(t_name))
                t_display = f"{t_color}{padding}"

                # ターゲットテキストを半角文字のみに変換し、幅を40に制限
                target_display = sanitize_target_text(call['target'], max_width=40)

                print(
                    f"  {call['timestamp']:<20} | {t_display} | {target_display:<40} | {args_display}"
                )

            print(f"  Total Calls: {len(calls)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Show FULL history of tool usage.")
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
            "(e.g. -O calls 50 [high|low|both])"
        ),
    )
    parser.add_argument(
        "-c",
        "--config",
        default=None,
        help="Path to sessions_config.json (default: <target_dir>/sessions_config.json)",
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
            print("エラー: -O TARGET は calls/total/time を指定してください。")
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

    extract_all_tool_calls(
        args.dir,
        ignore_groups,
        apply_groups,
        outlier_target,
        outlier_percent,
        outlier_direction,
        args.config,
    )
