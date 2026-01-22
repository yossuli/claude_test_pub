#!/usr/bin/env python3
"""
JSDoc検証ベンチマークスクリプト

inline, jsdoc-simple, jsdoc-detailed の3パターンを固定順序で実行し、
成功したセッションのJSONLファイル（hash）を収集する。
トークン解析と集計は count_tokens.py が担当。

使い方:
    python run_jsdoc_benchmark.py

出力:
    ./sessions_config.json に結果を保存（既存ファイルがあれば合成）

前提条件:
    - claude コマンドがPATHに存在すること
    - ./sample_functions.ts ファイルが存在すること
    - gitリポジトリ内で実行すること
"""

import argparse
import os
import re
import subprocess
import time

import benchmark_common as common

# =============================================================================
# 設定
# =============================================================================

INLINE = "jsdoc_inline"
JSDOC_SIMPLE = "jsdoc_simple"
JSDOC_DETAILED = "jsdoc_detailed"

ALL_PATTERNS = [INLINE, JSDOC_SIMPLE, JSDOC_DETAILED]

# ターゲットファイルと関数
TARGET_FILE = "./sample_functions.ts"
TARGET_FUNCTION = "processOrder"

# プロンプト
PROMPTS = {
    INLINE: f"{TARGET_FILE} の {TARGET_FUNCTION} にJSDocを追加してください",
    JSDOC_SIMPLE: f"/jsdoc-simple {TARGET_FILE} の {TARGET_FUNCTION}",
    JSDOC_DETAILED: f"/jsdoc-detailed {TARGET_FILE} の {TARGET_FUNCTION}",
}


# ベースパターンリスト（混合順序、連続して同じパターンを実行しないように設計）
BASE_PATTERNS = [
    INLINE, JSDOC_SIMPLE, JSDOC_DETAILED,
]

# 出力ファイル
OUTPUT_FILE = "./sessions_config.json"

# =============================================================================
# ユーティリティ関数
# =============================================================================

def get_current_head() -> str:
    """現在のHEADコミットハッシュを取得"""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def git_restore_file(commit_hash: str, filepath: str) -> bool:
    """指定したコミットから特定のファイルのみ復元"""
    result = subprocess.run(
        ["git", "checkout", commit_hash, "--", filepath],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def read_file_content(filepath: str) -> str:
    """ファイルの内容を読み込む"""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def check_jsdoc_added(content: str, function_name: str) -> bool:
    """
    指定された関数の前にJSDocが追加されているかチェック

    Returns:
        True if JSDoc exists before the function
    """
    # JSDocパターン: /** で始まり */ で終わるコメント、その後に function_name
    pattern = rf'/\*\*[\s\S]*?\*/\s*function\s+{function_name}\s*\('
    return bool(re.search(pattern, content))


# =============================================================================
# メイン処理
# =============================================================================

def main(repeat_count: int = 1, no_cache: bool = False):
    """
    メイン処理

    Args:
        repeat_count: ベースパターンセットの実行回数（デフォルト: 1、各パターン7回）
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
    print("JSDoc検証ベンチマーク開始")
    print(f"ターゲット: {TARGET_FILE} の {TARGET_FUNCTION} 関数")
    print(f"ベースパターンセットの実行回数: {repeat_count}")
    print(f"合計実行回数: {len(execution_order)}")
    if no_cache:
        print("モード: _no_cache付与")
    print("=" * 60)

    # 開始時のHEADハッシュを取得・保存
    initial_head = get_current_head()
    print(f"開始時のHEAD: {initial_head[:8]}...")

    # related_hashes と failed_runs は初期化のみ
    related_hashes = {}  # 採用したhash -> 余りのhashリスト
    failed_runs = []  # 失敗情報（ログ用）

    for i, pattern in enumerate(execution_order, 1):
        print(f"\n[{i}/{len(execution_order)}] パターン: {pattern}")

        # 1. JSONLファイル一覧を記録
        jsonl_before = common.get_jsonl_files()

        # 2. プロンプトを取得（_no_cacheが付いている場合は元のパターン名を使用）
        base_pattern = pattern.replace("_no_cache", "")
        prompt = PROMPTS[base_pattern]

        # 3. claude -p を実行
        print(f"  実行中...")
        start_time = time.time()
        returncode, stdout, stderr = common.run_claude_command(prompt, timeout=300)
        elapsed = time.time() - start_time
        print(f"  実行時間: {elapsed:.1f}s, 終了コード: {returncode}")

        # 4. ファイル内容を確認
        try:
            current_content = read_file_content(TARGET_FILE)
        except FileNotFoundError:
            current_content = ""

        # 5. 成功判定
        jsdoc_added = check_jsdoc_added(current_content, TARGET_FUNCTION)
        success = jsdoc_added

        print(f"  JSDoc追加: {'あり' if jsdoc_added else 'なし'}")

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
            print(f"  結果: 失敗（JSDoc未追加）")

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
                "jsdoc_added": jsdoc_added,
                "returncode": returncode,
                "stderr": stderr[:200] if stderr else "",
            })

        # 7. 対象ファイルのみ元に戻す
        print(f"  リセット中...")
        if git_restore_file(initial_head, TARGET_FILE):
            print(f"  リセット完了")
        else:
            print(f"  警告: リセットに失敗しました")

    # 結果出力と保存
    output_data = {
        **results,
        "failed": failed_hashes,
        "related": related_hashes,
    }

    common.merge_results(output_data, OUTPUT_FILE, all_patterns_for_output)
    common.print_summary(results, failed_hashes, related_hashes, failed_runs, len(execution_order))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="JSDoc検証ベンチマークスクリプト")
    parser.add_argument(
        "-n",
        "--repeat",
        type=int,
        default=1,
        help="ベースパターンセットの実行回数（デフォルト: 1、各パターン7回）",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="パターン名に_no_cacheを自動付与",
    )
    args = parser.parse_args()
    main(repeat_count=args.repeat, no_cache=args.no_cache)
