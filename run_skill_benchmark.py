#!/usr/bin/env python3
"""
スキル評価ベンチマークスクリプト

ab, cd, ef, gh の4パターンを固定順序で実行し、
成功したセッションのJSONLファイル（hash）を収集する。
トークン解析と集計は count_tokens.py が担当。

使い方:
    python run_skill_benchmark.py

出力:
    ./sessions_config.json に結果を保存（既存ファイルがあれば合成）

前提条件:
    - claude コマンドがPATHに存在すること
    - ./gh ファイルが存在すること
    - ./test ファイルに書き込み可能なこと
"""

import argparse
import os
import time

import benchmark_common as common

# =============================================================================
# 設定
# =============================================================================

AB = "nested_skill_incorrect"
CD = "nested_skill_correct"
EF = "expanded_in_skills"
GH = "inline_skills"

ALL_PATTERNS = [AB, CD, EF, GH]

# スキル名とプロンプトのマッピング
SKILLS = {
    AB: "/example-skill-ab",
    CD: "/example-skill-cd",
    EF: "/example-skill-ef",
    GH: None,  # ghファイルの内容を直接使用
}

# ghファイルのパス
GH_FILE = "./gh"

# テストファイル（成功判定用）
TEST_FILE = "./test"

# ベースパターンリスト（固定順序）
BASE_PATTERNS = [ EF, GH]

# 出力ファイル
OUTPUT_FILE = "./sessions_config.json"

# =============================================================================
# ユーティリティ関数
# =============================================================================

def get_test_file_lines() -> int:
    """./test ファイルの行数を取得"""
    if not os.path.exists(TEST_FILE):
        return 0
    with open(TEST_FILE, "r", encoding="utf-8") as f:
        return len(f.readlines())


def get_gh_prompt() -> str:
    """ghファイルの内容を読み込む"""
    with open(GH_FILE, "r", encoding="utf-8") as f:
        return f.read()


# =============================================================================
# メイン処理
# =============================================================================

def main(repeat_count: int = 5, no_cache: bool = False):
    """
    メイン処理

    Args:
        repeat_count: 各パターンの実行回数（デフォルト: 5）
        no_cache: Trueの場合、パターン名に_no_cacheを付与（デフォルト: False）
    """
    # 実行順序を生成
    execution_order = BASE_PATTERNS * repeat_count

    # no_cacheが有効な場合、パターン名に_no_cacheを付与
    if no_cache:
        execution_order = [f"{p}_no_cache" if p in ALL_PATTERNS else p for p in execution_order]
        # 結果格納用のキーも更新
        results = {f"{p}_no_cache" if p in ALL_PATTERNS else p: [] for p in ALL_PATTERNS}
        failed_hashes = {f"{p}_no_cache" if p in ALL_PATTERNS else p: [] for p in ALL_PATTERNS}
        all_patterns_for_output = [f"{p}_no_cache" if p in ALL_PATTERNS else p for p in ALL_PATTERNS]
    else:
        results = {p: [] for p in ALL_PATTERNS}
        failed_hashes = {p: [] for p in ALL_PATTERNS}
        all_patterns_for_output = ALL_PATTERNS

    print("=" * 60)
    print("スキル評価ベンチマーク開始")
    print(f"各パターンの実行回数: {repeat_count}")
    print(f"合計実行回数: {len(execution_order)}")
    if no_cache:
        print("モード: _no_cache付与")
    print("=" * 60)

    # related_hashes と failed_runs は初期化のみ
    related_hashes = {}  # 採用したhash -> 余りのhashリスト
    failed_runs = []  # 失敗情報（ログ用）

    # ghプロンプトを事前に読み込み
    gh_prompt = get_gh_prompt()

    for i, pattern in enumerate(execution_order, 1):
        print(f"\n[{i}/{len(execution_order)}] パターン: {pattern}")

        # 1. ./test の行数を記録
        lines_before = get_test_file_lines()
        print(f"  ./test 行数（実行前）: {lines_before}")

        # 2. JSONLファイル一覧を記録
        jsonl_before = common.get_jsonl_files()

        # 3. プロンプトを決定（_no_cacheが付いている場合は元のパターン名を使用）
        base_pattern = pattern.replace("_no_cache", "")
        if base_pattern == GH:
            prompt = gh_prompt
        else:
            prompt = SKILLS[base_pattern]

        # 4. claude -p を実行
        print(f"  実行中...")
        start_time = time.time()
        returncode, stdout, stderr = common.run_claude_command(prompt, timeout=300)
        elapsed = time.time() - start_time
        print(f"  実行時間: {elapsed:.1f}s, 終了コード: {returncode}")

        # 5. ./test の行数を再確認（2行増えたら成功）
        lines_after = get_test_file_lines()
        lines_added = lines_after - lines_before
        print(f"  ./test 行数（実行後）: {lines_after} (+{lines_added})")

        success = (lines_added == 2)

        # 6. JSONLファイルを特定
        jsonl_after = common.get_jsonl_files()
        new_hash, others = common.find_new_jsonl(jsonl_before, jsonl_after)

        if success:
            print(f"  結果: 成功")

            if new_hash:
                print(f"  JSONL hash: {new_hash}")
                results[pattern].append(new_hash)

                # 余りのhashがあれば関連付けを記録
                if others:
                    print(f"  関連hash: {others}")
                    related_hashes[new_hash] = others
            else:
                print(f"  警告: 新しいJSONLファイルが見つかりませんでした")
        else:
            print(f"  結果: 失敗（期待: +2行, 実際: +{lines_added}行）")

            # 失敗時もhashを記録
            if new_hash:
                print(f"  失敗したJSONL hash: {new_hash}")
                failed_hashes[pattern].append(new_hash)

                # 余りのhashがあれば関連付けを記録
                if others:
                    print(f"  関連hash: {others}")
                    related_hashes[new_hash] = others

            failed_runs.append({
                "order": i,
                "pattern": pattern,
                "lines_added": lines_added,
                "returncode": returncode,
                "stderr": stderr[:200] if stderr else "",
            })

    # 結果出力
    print("\n" + "=" * 60)
    print("実行完了")
    print("=" * 60)

    # 結果出力と保存
    output_data = {
        **results,
        "failed": failed_hashes,
        "related": related_hashes,
    }

    common.merge_results(output_data, OUTPUT_FILE, all_patterns_for_output)
    common.print_summary(results, failed_hashes, related_hashes, failed_runs, len(execution_order))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="スキル評価ベンチマークスクリプト")
    parser.add_argument(
        "-n",
        "--repeat",
        type=int,
        default=5,
        help="各パターンの実行回数（デフォルト: 5）",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="パターン名に_no_cacheを自動付与",
    )
    args = parser.parse_args()
    main(repeat_count=args.repeat, no_cache=args.no_cache)
