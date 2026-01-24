#!/usr/bin/env python3
"""
特定のグループについて、時系列で何個目のセッションが失敗したかを表示するスクリプト
使い方: python show_failure_timeline.py "groupname"
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# JSONLディレクトリ（環境変数LOG_TARGETが設定されていればそれを使用）
LOG_TARGET = os.environ.get("LOG_TARGET")
if not LOG_TARGET:
    LOG_TARGET = os.path.expanduser("~/.claude/projects/<project>/")
else:
    LOG_TARGET = os.path.expanduser(LOG_TARGET)

CONFIG_FILE = "./sessions_config.json"


def get_file_creation_time(file_path: Path) -> datetime | None:
    """ファイルの作成日時を取得（存在しない場合はNone）"""
    if not file_path.exists():
        return None

    stat = file_path.stat()
    creation_time = stat.st_ctime
    return datetime.fromtimestamp(creation_time)


def collect_group_sessions(config: dict, group_name: str) -> tuple[list, set]:
    """指定されたグループの全セッションと失敗セッションを収集

    Returns:
        (全セッションリスト, 失敗セッションのセット)
    """
    all_sessions = []
    failed_sessions = set()

    # トップレベルのグループ（成功したセッション）
    if group_name in config and isinstance(config[group_name], list):
        all_sessions.extend(config[group_name])

    # failedグループ内のサブグループ（失敗したセッション）
    if "failed" in config and isinstance(config["failed"], dict):
        if group_name in config["failed"] and isinstance(
            config["failed"][group_name], list
        ):
            failed_list = config["failed"][group_name]
            all_sessions.extend(failed_list)
            failed_sessions.update(failed_list)

    return all_sessions, failed_sessions


def group_exists(config: dict, group_name: str) -> bool:
    """グループが存在するかチェック"""
    if group_name == "ignore" or group_name == "failed":
        return False

    # トップレベルまたはfailed内に存在するか
    has_top_level = group_name in config and isinstance(config[group_name], list)
    has_failed = (
        "failed" in config
        and isinstance(config["failed"], dict)
        and group_name in config["failed"]
        and isinstance(config["failed"][group_name], list)
    )

    return has_top_level or has_failed


def main():
    parser = argparse.ArgumentParser(
        description="特定のグループについて時系列で何個目のセッションが失敗したかを表示"
    )
    parser.add_argument("group", help="グループ名（例: direct_early-return）")
    parser.add_argument(
        "-c",
        "--config",
        default=CONFIG_FILE,
        help=f"設定ファイルのパス (default: {CONFIG_FILE})",
    )
    parser.add_argument(
        "-d",
        "--dir",
        default=LOG_TARGET,
        help=f"JSONLディレクトリのパス (default: {LOG_TARGET})",
    )
    args = parser.parse_args()

    # 設定ファイルを読み込む
    if not os.path.exists(args.config):
        print(f"エラー: {args.config} が見つかりません")
        sys.exit(1)

    with open(args.config, "r", encoding="utf-8") as f:
        config = json.load(f)

    # グループの存在チェック
    if not group_exists(config, args.group):
        print(f"エラー: グループ '{args.group}' が見つかりません")
        print("\n利用可能なグループ:")

        # トップレベルのグループ（リスト型のみ、ignoreとfailedを除く）
        available_groups = set()
        for key in config.keys():
            if key == "ignore" or key == "failed":
                continue
            if isinstance(config[key], list):
                available_groups.add(key)

        # failedグループ内のサブグループも追加
        if "failed" in config and isinstance(config["failed"], dict):
            for sub_key in config["failed"].keys():
                if isinstance(config["failed"][sub_key], list):
                    available_groups.add(sub_key)

        for group in sorted(available_groups):
            print(f"  - {group}")

        sys.exit(1)

    # グループの全セッションと失敗セッションを取得
    session_list, failed_sessions = collect_group_sessions(config, args.group)

    if not session_list:
        print(f"グループ '{args.group}' にはセッションがありません")
        sys.exit(0)

    # 各セッションの作成日時を取得
    sessions_with_time = []
    missing_sessions = []

    for session_id in session_list:
        file_path = Path(args.dir) / f"{session_id}.jsonl"
        creation_time = get_file_creation_time(file_path)

        if creation_time:
            is_failed = session_id in failed_sessions
            sessions_with_time.append((session_id, creation_time, is_failed))
        else:
            missing_sessions.append(session_id)

    # 時系列でソート
    sessions_with_time.sort(key=lambda x: x[1])

    # 結果を表示
    print(f"グループ: {args.group}")
    print(f"JSONLディレクトリ: {args.dir}")
    print("=" * 100)
    print(f"総セッション数: {len(session_list)}")
    print(f"見つかったファイル: {len(sessions_with_time)}件")
    print(f"見つからなかったファイル: {len(missing_sessions)}件")

    failed_count = sum(1 for _, _, is_failed in sessions_with_time if is_failed)
    success_count = len(sessions_with_time) - failed_count
    print(f"成功したセッション: {success_count}件")
    print(f"失敗したセッション: {failed_count}件")
    print("=" * 100)

    if sessions_with_time:
        print(f"\n{'順番':<6} {'状態':<8} {'作成日時':<20} {'セッションID':<40}")
        print("-" * 100)

        for idx, (session_id, creation_time, is_failed) in enumerate(
            sessions_with_time, 1
        ):
            status = "\033[91m失敗\033[0m" if is_failed else "\033[92m成功\033[0m"
            time_str = creation_time.strftime("%Y-%m-%d %H:%M:%S")
            session_display = (
                f"\033[91m{session_id}\033[0m" if is_failed else session_id
            )
            print(f"{idx:<6} {status:<8} {time_str:<20} {session_display:<40}")

    if missing_sessions:
        print("\n" + "=" * 100)
        print("見つからなかったセッション")
        print("=" * 100)
        for session_id in missing_sessions:
            is_failed = session_id in failed_sessions
            status = "\033[91m失敗\033[0m" if is_failed else "\033[92m成功\033[0m"
            session_display = (
                f"\033[91m{session_id}\033[0m" if is_failed else session_id
            )
            print(f"{status:<8} {session_display:<40}")

    # 失敗したセッションの順番をサマリー表示
    if failed_count > 0:
        print("\n" + "=" * 100)
        print("失敗したセッションの順番")
        print("=" * 100)
        failed_positions = [
            idx
            for idx, (_, _, is_failed) in enumerate(sessions_with_time, 1)
            if is_failed
        ]
        print(f"失敗した順番: {', '.join(map(str, failed_positions))}")
        print(
            f"失敗率: {failed_count}/{len(sessions_with_time)} ({100 * failed_count / len(sessions_with_time):.1f}%)"
        )


if __name__ == "__main__":
    main()
