#!/usr/bin/env python3
"""
sessions_config.jsonに記載されている各ハッシュ値に対応する
JSONLファイルの作成日時を表示するスクリプト
"""

import json
import os
from datetime import datetime
from pathlib import Path

# JSONLディレクトリ（環境変数LOG_TARGETが設定されていればそれを使用）
LOG_TARGET = os.environ.get("LOG_TARGET")
if not LOG_TARGET:
    # デフォルトはbenchmark_common.pyと同じパス
    LOG_TARGET = os.path.expanduser("~/.claude/projects/<project>/")
else:
    LOG_TARGET = os.path.expanduser(LOG_TARGET)

CONFIG_FILE = "./sessions_config.json"


def get_file_creation_time(file_path: Path) -> str | None:
    """ファイルの作成日時を取得（存在しない場合はNone）"""
    if not file_path.exists():
        return None

    # 作成日時を取得（macOS/Linuxではst_ctime、Windowsではst_ctime）
    stat = file_path.stat()
    creation_time = stat.st_ctime

    # 読みやすい形式に変換
    dt = datetime.fromtimestamp(creation_time)
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def main():
    # sessions_config.jsonを読み込む
    if not os.path.exists(CONFIG_FILE):
        print(f"エラー: {CONFIG_FILE} が見つかりません")
        return

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        config = json.load(f)

    # failedセッションを収集
    failed_sessions = set()
    if "failed" in config and isinstance(config["failed"], dict):
        for group_name, session_ids in config["failed"].items():
            if isinstance(session_ids, list):
                failed_sessions.update(session_ids)

    print(f"JSONLディレクトリ: {LOG_TARGET}")
    print("=" * 80)

    # 各グループごとに処理
    all_hashes = {}
    for group_name, hash_list in config.items():
        all_hashes[group_name] = hash_list

    # 全ハッシュを収集してソート
    total_hashes = []
    for group_name, hash_list in all_hashes.items():
        for hash_val in hash_list:
            total_hashes.append((group_name, hash_val))

    # ハッシュ値でソート
    total_hashes.sort(key=lambda x: x[1])

    # ファイルの存在確認と作成日時の取得
    found_files = []
    missing_files = []

    for group_name, hash_val in total_hashes:
        file_path = Path(LOG_TARGET) / f"{hash_val}.jsonl"
        creation_time = get_file_creation_time(file_path)

        if creation_time:
            found_files.append((group_name, hash_val, creation_time))
        else:
            missing_files.append((group_name, hash_val))

    # 結果を表示
    print(f"\n見つかったファイル: {len(found_files)}件")
    print(f"見つからなかったファイル: {len(missing_files)}件\n")

    if found_files:
        print("=" * 80)
        print("ファイル作成日時一覧")
        print("=" * 80)
        print(f"{'グループ名':<25} {'ハッシュ値':<40} {'作成日時':<20}")
        print("-" * 80)

        for group_name, hash_val, creation_time in found_files:
            hash_display = (
                f"\033[91m{hash_val}\033[0m"
                if hash_val in failed_sessions
                else hash_val
            )
            print(f"{group_name:<25} {hash_display:<40} {creation_time:<20}")

    if missing_files:
        print("\n" + "=" * 80)
        print("見つからなかったファイル")
        print("=" * 80)
        print(f"{'グループ名':<25} {'ハッシュ値':<40}")
        print("-" * 80)

        for group_name, hash_val in missing_files:
            hash_display = (
                f"\033[91m{hash_val}\033[0m"
                if hash_val in failed_sessions
                else hash_val
            )
            print(f"{group_name:<25} {hash_display:<40}")


if __name__ == "__main__":
    main()
