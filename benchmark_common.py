#!/usr/bin/env python3
"""
ベンチマークスクリプト共通モジュール

3つのベンチマークスクリプトで共通に使用される関数を提供します。
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Any


# JSONLディレクトリ
JSONL_DIR = os.path.expanduser("~/.claude/projects/<実際のディレクトリのパス>/")


def get_jsonl_files() -> set:
    """JSONLディレクトリ内のファイル一覧を取得"""
    if not os.path.exists(JSONL_DIR):
        return set()
    return set(Path(JSONL_DIR).glob("*.jsonl"))


def find_new_jsonl(before_files: set, after_files: set) -> tuple[str | None, list[str]]:
    """
    実行前後のファイル差分から新しいJSONLファイルを特定

    Returns:
        (採用したhash, 余りのhashリスト)
        新しいファイルがなければ (None, [])
    """
    new_files = after_files - before_files
    if not new_files:
        return None, []

    # 最新のものを採用
    sorted_files = sorted(new_files, key=lambda f: f.stat().st_mtime, reverse=True)
    newest = sorted_files[0]
    others = [f.stem for f in sorted_files[1:]]
    return newest.stem, others


def run_claude_command(prompt: str, timeout: int = 300) -> tuple[int, str, str]:
    """
    claude -p コマンドを実行

    Args:
        prompt: 実行するプロンプト
        timeout: タイムアウト時間（秒）

    Returns:
        (return_code, stdout, stderr)
    """
    cmd = ["claude", "-p", prompt]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Timeout"
    except Exception as e:
        return -1, "", str(e)


def merge_results(
    output_data: dict[str, Any],
    output_file: str,
    all_patterns: list[str],
) -> None:
    """
    既存ファイルと結果を合成して保存

    Args:
        output_data: 新しい結果データ
        output_file: 出力ファイルパス
        all_patterns: 全パターンのリスト
    """
    # 既存ファイルを読み込んで合成
    if os.path.exists(output_file):
        try:
            with open(output_file, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
            print(f"\n既存の {output_file} と合成します")

            # パターンごとのhashリストを合成（重複を避ける）
            for pattern in all_patterns:
                existing_list = existing_data.get(pattern, [])
                new_list = output_data.get(pattern, [])
                merged = existing_list + [h for h in new_list if h not in existing_list]
                output_data[pattern] = merged

            # failedを合成
            existing_failed = existing_data.get("failed", {})
            for pattern in all_patterns:
                existing_list = existing_failed.get(pattern, [])
                new_list = output_data["failed"].get(pattern, [])
                merged = existing_list + [h for h in new_list if h not in existing_list]
                output_data["failed"][pattern] = merged

            # relatedを合成
            existing_related = existing_data.get("related", {})
            output_data["related"] = {**existing_related, **output_data["related"]}

            # 既存のキーを保持
            for key in existing_data:
                if key not in output_data:
                    output_data[key] = existing_data[key]

        except (json.JSONDecodeError, KeyError) as e:
            print(f"\n警告: 既存ファイルの読み込みに失敗しました: {e}")
            print("新規ファイルとして保存します")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print(f"\n結果を {output_file} に保存しました")


def print_summary(
    results: dict[str, list[str]],
    failed_hashes: dict[str, list[str]],
    related_hashes: dict[str, list[str]],
    failed_runs: list[dict[str, Any]],
    total_runs: int,
) -> None:
    """
    結果のサマリーを出力

    Args:
        results: 成功したセッションのhash（パターンごと）
        failed_hashes: 失敗したセッションのhash（パターンごと）
        related_hashes: 関連付けられたhash
        failed_runs: 失敗した実行の詳細情報
        total_runs: 総実行回数
    """
    print("\n" + "=" * 60)
    print("実行完了")
    print("=" * 60)

    print("\n成功したセッション:")
    for pattern, hashes in results.items():
        print(f"  {pattern}: {len(hashes)}件")

    total_failed = sum(len(h) for h in failed_hashes.values())
    if total_failed:
        print(f"\n失敗したセッション:")
        for pattern, hashes in failed_hashes.items():
            if hashes:
                print(f"  {pattern}: {len(hashes)}件")

    if related_hashes:
        print(f"\n関連付けられたhash: {len(related_hashes)}件")

    if failed_runs:
        print(f"\n失敗した実行詳細: {len(failed_runs)}件")
        for run in failed_runs:
            order = run.get("order", "?")
            pattern = run.get("pattern") or run.get("skill", "?")
            detail = run.get("lines_added") or run.get("jsdoc_added")
            if detail is not None:
                if isinstance(detail, bool):
                    detail_str = "追加" if detail else "未追加"
                else:
                    detail_str = f"+{detail}行"
                print(f"  [{order}] {pattern}: {detail_str}")
            else:
                print(f"  [{order}] {pattern}")

    total_success = sum(len(h) for h in results.values())
    print(f"\n合計: {total_success}/{total_runs} 成功")
