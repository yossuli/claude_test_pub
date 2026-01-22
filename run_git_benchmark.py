#!/usr/bin/env python3
"""
Git検証ベンチマークスクリプト

git-a, git-commit-flow, manual_short, manual_detailed, inline の5パターンを
固定順序で実行し、成功したセッションのJSONLファイル（hash）を収集する。
トークン解析と集計は count_tokens.py が担当。

使い方:
    python run_git_benchmark.py

出力:
    ./sessions_config.json に結果を保存（既存ファイルがあれば合成）

前提条件:
    - claude コマンドがPATHに存在すること
    - ./manual_commit_flow_short, ./manual_commit_flow_detailed ファイルが存在すること
    - ./test2 ファイルが変更済み・未ステージング状態であること
    - gitリポジトリ内で実行すること
"""

import argparse
import os
import subprocess
import time

import benchmark_common as common

# =============================================================================
# 設定
# =============================================================================

GIT_A = "git_a"
GIT_COMMIT_FLOW = "git_commit_flow"
MANUAL_SHORT = "manual_short"
MANUAL_SHORT_WITH_USE_SKILL = "manual_short_with_use_skill"
MANUAL_DETAILED = "manual_detailed"
MANUAL_DETAILED_WITH_USE_SKILL = "manual_detailed_with_use_skill"
INLINE = "inline"

ALL_PATTERNS = [
    GIT_A,
    GIT_COMMIT_FLOW,
    MANUAL_SHORT,
    MANUAL_SHORT_WITH_USE_SKILL,
    MANUAL_DETAILED,
    MANUAL_DETAILED_WITH_USE_SKILL,
    INLINE,
]

# スキル名とプロンプトのマッピング
PATTERNS = {
    GIT_A: "/git-a",
    GIT_COMMIT_FLOW: "/git-commit-flow",
    MANUAL_SHORT: None,      # ファイルから読み込み
    MANUAL_DETAILED: None,   # ファイルから読み込み
    INLINE: None,            # git-commit-flowの中身 + プレフィックス
}

# プロンプトファイルのパス
MANUAL_SHORT_FILE = "./manual_commit_flow_short"
MANUAL_DETAILED_FILE = "./manual_commit_flow_detailed"
GIT_COMMIT_FLOW_FILE = "./.claude/skills/git-commit-flow/SKILL.md"


# ベースパターンリスト（固定順序）
BASE_PATTERNS = [
    GIT_A,
    GIT_COMMIT_FLOW,
    MANUAL_SHORT,
    MANUAL_SHORT_WITH_USE_SKILL,
    MANUAL_DETAILED,
    MANUAL_DETAILED_WITH_USE_SKILL,
    INLINE,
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


def git_reset(commit_hash: str) -> bool:
    """指定したコミットにリセット（--mixed）"""
    result = subprocess.run(
        ["git", "reset", commit_hash],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0




def read_file_content(filepath: str) -> str:
    """ファイルの内容を読み込む"""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def get_git_commit_flow_body() -> str:
    """git-commit-flowのSKILL.mdから本文部分を抽出"""
    content = read_file_content(GIT_COMMIT_FLOW_FILE)
    # フロントマター（---で囲まれた部分）の後の本文を取得
    parts = content.split("---")
    if len(parts) >= 3:
        return parts[2].strip()
    return content




# =============================================================================
# メイン処理
# =============================================================================

def main(repeat_count: int = 3, no_cache: bool = False):
    """
    メイン処理

    Args:
        repeat_count: 各パターンの実行回数（デフォルト: 3）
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
    print("Git検証ベンチマーク開始")
    print(f"各パターンの実行回数: {repeat_count}")
    print(f"合計実行回数: {len(execution_order)}")
    if no_cache:
        print("モード: _no_cache付与")
    print("=" * 60)

    # 開始時のHEADハッシュを取得・保存
    initial_head = get_current_head()
    print(f"開始時のHEAD: {initial_head[:8]}...")

    # プロンプトを事前に読み込み
    prompts = {
        GIT_A: PATTERNS[GIT_A],
        GIT_COMMIT_FLOW: PATTERNS[GIT_COMMIT_FLOW],
        MANUAL_SHORT: read_file_content(MANUAL_SHORT_FILE),
        MANUAL_SHORT_WITH_USE_SKILL:"Skills" + read_file_content(MANUAL_SHORT_FILE),
        MANUAL_DETAILED: read_file_content(MANUAL_DETAILED_FILE),
        MANUAL_DETAILED_WITH_USE_SKILL: "Skills" + read_file_content(MANUAL_DETAILED_FILE),
        INLINE: "以下を全て実行してください\n\n" + get_git_commit_flow_body(),
    }

    # related_hashes と failed_runs は初期化のみ
    related_hashes = {}  # 採用したhash -> 余りのhashリスト
    failed_runs = []  # 失敗情報（ログ用）

    for i, pattern in enumerate(execution_order, 1):
        print(f"\n[{i}/{len(execution_order)}] パターン: {pattern}")

        # 1. 現在のHEADを記録
        head_before = get_current_head()
        print(f"  HEAD（実行前）: {head_before[:8]}...")

        # 2. JSONLファイル一覧を記録
        jsonl_before = common.get_jsonl_files()

        # 3. プロンプトを取得（_no_cacheが付いている場合は元のパターン名を使用）
        base_pattern = pattern.replace("_no_cache", "")
        prompt = prompts[base_pattern]

        # 4. claude -p を実行
        print(f"  実行中...")
        start_time = time.time()
        returncode, stdout, stderr = common.run_claude_command(prompt, timeout=600)
        elapsed = time.time() - start_time
        print(f"  実行時間: {elapsed:.1f}s, 終了コード: {returncode}")

        # 5. HEADが変わったか確認（成功判定）
        head_after = get_current_head()
        print(f"  HEAD（実行後）: {head_after[:8]}...")

        success = (head_before != head_after)

        # 6. JSONLファイルを特定
        jsonl_after = common.get_jsonl_files()
        new_hash, others = common.find_new_jsonl(jsonl_before, jsonl_after)

        if success:
            print(f"  結果: 成功（コミットが作成された）")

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
            print(f"  結果: 失敗（コミットが作成されなかった）")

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
                "returncode": returncode,
                "stderr": stderr[:200] if stderr else "",
            })

        # 7. git reset で元に戻す
        print(f"  リセット中...")
        if git_reset(initial_head):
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
    parser = argparse.ArgumentParser(description="Git検証ベンチマークスクリプト")
    parser.add_argument(
        "-n",
        "--repeat",
        type=int,
        default=3,
        help="各パターンの実行回数（デフォルト: 3）",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="パターン名に_no_cacheを自動付与",
    )
    args = parser.parse_args()
    main(repeat_count=args.repeat, no_cache=args.no_cache)
