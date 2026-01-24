#!/usr/bin/env python3
"""
create-skill 評価ベンチマークスクリプト

各フェーズを個別に実行する:
  --phase direct -n 6      : スキル化なしで実行（初回1回 + キャッシュありN回）
  --phase direct-first     : スキル化なしで初回のみ実行（キャッシュなし想定）
  --phase direct-cached -n 6 : スキル化なしでキャッシュあり前提で実行
  --phase create           : create-skillでSkillを作成のみ
  --phase use -n 5         : 既存のSkillを使用して実行のみ
  --phase skill -n 5       : create-skillでSkill作成 + 作成したSkillで実行

待機時間は手動で確保する。

キャッシュ制御:
  - direct: 初回（キャッシュ無効）+ N回（キャッシュあり）をまとめて実行
  - direct-first/create: 自動的にキャッシュ無効化（初回実行コスト測定）
  - direct-cached/use: キャッシュ有効（2回目以降の高速化を測定）
  - DISABLE_PROMPT_CACHING=1: 環境変数で強制的にキャッシュ無効化も可能

実行例:
  # 通常実行（初回1回 + キャッシュあり6回）
  python run_create_skill_benchmark.py --phase direct -n 6

  # 初回実行のみ（キャッシュ自動無効化）
  python run_create_skill_benchmark.py --phase direct-first

  # キャッシュありのみ複数回実行
  python run_create_skill_benchmark.py --phase direct-cached -n 6

  # スキル作成のみ（キャッシュ自動無効化）
  python run_create_skill_benchmark.py --phase create

  # スキル使用のみ（既存スキルを使用、キャッシュあり）
  python run_create_skill_benchmark.py --phase use -n 6

  # スキル作成 + 使用
  python run_create_skill_benchmark.py --phase skill -n 6
"""

import argparse
import os
import re
import subprocess
import time

import benchmark_common as common

OUTPUT_FILE = "./sessions_config.json"
SKILLS_DIR = ".claude/skills"

_BENCHMARK_RUN_ID: str | None = None
_GROUP_BASE_BRANCHES: dict[str, str] = {}  # group_name -> branch_name


def _get_benchmark_run_id() -> str:
    """このスクリプト実行（1回）を識別するIDを返す。"""
    global _BENCHMARK_RUN_ID
    if _BENCHMARK_RUN_ID is None:
        _BENCHMARK_RUN_ID = f"{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}"
    return _BENCHMARK_RUN_ID


def _sanitize_refname_part(s: str) -> str:
    """
    ブランチ名に使えるように簡易サニタイズ。
    git-check-ref-format の厳密さまでは追わず、危険文字を '-' に寄せる。
    """
    s = s.strip()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^0-9A-Za-z._/-]+", "-", s)
    s = re.sub(r"-{2,}", "-", s)
    return s.strip("-") or "x"


def _ensure_group_base_branch(group_name: str) -> str:
    """
    グループ用のベースブランチを作成・取得する。
    初回は現在のHEADから派生させて空コミットを積む。

    Returns:
        ベースブランチ名（例: benchmark-groups/2_direct_arrow-function）
    """
    global _GROUP_BASE_BRANCHES

    if group_name in _GROUP_BASE_BRANCHES:
        return _GROUP_BASE_BRANCHES[group_name]

    branch_name = f"benchmark-groups/{group_name}"

    # 既にブランチが存在するかチェック
    result = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{branch_name}"],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        # 既存ブランチをそのまま使用
        _GROUP_BASE_BRANCHES[group_name] = branch_name
        return branch_name

    # 新規作成：現在のHEADから派生
    current_head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    ).stdout.strip()

    # ブランチを作成
    subprocess.run(
        ["git", "branch", branch_name, current_head],
        capture_output=True,
        text=True,
    )

    # そのブランチに切り替え
    subprocess.run(
        ["git", "checkout", branch_name],
        capture_output=True,
        text=True,
    )

    # 空コミットを積む
    result = subprocess.run(
        ["git", "commit", "--allow-empty", "-m", f"benchmark group start: {group_name}"],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        hash_result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
        )
        if hash_result.returncode == 0:
            print(f"グループベース作成: {branch_name} ({hash_result.stdout.strip()})")

    _GROUP_BASE_BRANCHES[group_name] = branch_name
    return branch_name


def _save_commit_ref(commit_hash: str, message: str) -> None:
    """
    detachedで作ったコミットを「実行ごとのブランチ名前空間」に保存する。
    - umbrella: refs/heads/benchmark-runs/<run_id> （最後のコミットを指す）
    - per commit: refs/heads/benchmark-runs/<run_id>/<phase_task>/<short>
    """
    run_id = _get_benchmark_run_id()
    # message 例: "benchmark: direct_cached_reduce-refactor"
    msg = message.removeprefix("benchmark:").strip()
    msg = _sanitize_refname_part(msg)
    short = commit_hash[:7]

    umbrella = f"benchmark-runs/{run_id}"
    per_commit = f"{umbrella}/{msg}/{short}"

    # per-commit branch（ユニークなので原則成功）
    subprocess.run(["git", "branch", per_commit, commit_hash], capture_output=True, text=True)
    # umbrella branch（最新へ更新）
    subprocess.run(["git", "branch", "-f", umbrella, commit_hash], capture_output=True, text=True)


def git_commit_and_reset(filepath: str, message: str, original_content: str, session_uuid: str | None = None, group_name: str | None = None) -> None:
    """
    変更をコミットしてファイルを元に戻す

    Args:
        session_uuid: セッションUUID（JSONLファイル名）。指定された場合、
            そのUUIDをブランチ名としてコミットする。
        group_name: グループ名（例: 2_direct_arrow-function）。
            指定された場合、グループベースブランチから派生させる。
    """
    # 変更があるかチェック
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            current_content = f.read()
    except FileNotFoundError:
        current_content = ""

    has_changes = (current_content != original_content)

    # 現在の位置を取得（復帰用）
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
    )
    original_branch = result.stdout.strip() or "HEAD"
    head_result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    original_head = head_result.stdout.strip()

    # グループベースブランチを取得/作成（指定されていれば）
    base_ref = "HEAD"
    if group_name:
        group_base = _ensure_group_base_branch(group_name)
        base_ref = group_base
        # 一旦元のブランチに戻る（_ensure_group_base_branchが切り替えている可能性）
        if original_branch != "HEAD":
            subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True)
        elif original_head:
            subprocess.run(["git", "checkout", original_head], capture_output=True, text=True)

    # セッションUUIDをブランチ名として切り替え（指定されていれば）
    if session_uuid:
        result = subprocess.run(
            ["git", "checkout", "-B", session_uuid, base_ref],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"  エラー: git checkout -B {session_uuid} failed: {result.stderr.strip()}")
            return
    else:
        result = subprocess.run(
            ["git", "checkout", "--detach", base_ref],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"  エラー: git checkout --detach failed: {result.stderr.strip()}")
            return

    # 変更があればステージ、なければ空コミット
    if has_changes:
        result = subprocess.run(
            ["git", "add", "--", filepath],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"  エラー: git add failed for {filepath}: {result.stderr.strip()}")
            # 元に戻す
            if original_branch != "HEAD":
                subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True)
            elif original_head:
                subprocess.run(["git", "checkout", original_head], capture_output=True, text=True)
            return

        result = subprocess.run(
            ["git", "commit", "-m", message],
            capture_output=True,
            text=True,
        )
    else:
        # 変更なしの場合も空コミットを作成
        result = subprocess.run(
            ["git", "commit", "--allow-empty", "-m", message],
            capture_output=True,
            text=True,
        )

    if result.returncode != 0:
        print(f"  エラー: git commit failed: {result.stderr.strip()}")
        # 元に戻す
        if original_branch != "HEAD":
            subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True)
        elif original_head:
            subprocess.run(["git", "checkout", original_head], capture_output=True, text=True)
        return

    # コミットハッシュを取得して出力
    hash_result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
    )
    if hash_result.returncode == 0:
        commit_hash = hash_result.stdout.strip()
        if session_uuid:
            status = "(空)" if not has_changes else ""
            print(f"  コミット: {commit_hash} (ブランチ: {session_uuid}) {status}")
        else:
            print(f"  コミット: {commit_hash}")
        # 実行ごとのブランチ名前空間にも保存（reflog/GCに依存しない）
        _save_commit_ref(commit_hash, message)

    # 元の位置に戻る
    if original_branch != "HEAD":
        subprocess.run(["git", "checkout", original_branch], capture_output=True, text=True)
    elif original_head:
        subprocess.run(["git", "checkout", original_head], capture_output=True, text=True)

    # target_fileを元のコンテンツに書き戻す（gitではなく直接ファイル操作）
    # 注: git checkout後のworking directory状態に関わらず、常に初期状態に復元する
    #     これにより前タスクの変更が次タスクに引き継がれることを防ぐ
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(original_content)


def get_skill_dirs() -> set[str]:
    """skills ディレクトリ内のサブディレクトリ名一覧を取得"""
    if not os.path.exists(SKILLS_DIR):
        return set()
    return {
        d for d in os.listdir(SKILLS_DIR)
        if os.path.isdir(os.path.join(SKILLS_DIR, d))
    }


TASKS = [
    {
        "id": "type-to-interface",
        "prompt": "sample_refactor.ts の OrderType を interface に変換して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_change",
            "original_pattern": r"^type\s+OrderType\s*=",
            "expected_pattern": r"^interface\s+OrderType",
            "expected_line": 3,
        },
    },
    {
        "id": "early-return",
        "prompt": "sample_refactor.ts の validateOrder を早期リターンにリファクタリングして",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "function_refactor",
            "function_start_line": 9,
            "function_end_line": 23,
            "expected_pattern": r"if\s*\(\s*!",  # 早期リターンは否定条件から始まることが多い
        },
    },
    {
        "id": "line-comment",
        "prompt": "sample_refactor.ts の15行目の末尾に説明コメントを追加して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_match",
            "line_number": 15,
            "pattern": r"//",
        },
    },
    {
        "id": "arrow-function",
        "prompt": "sample_refactor.ts の buildLabel をアロー関数に変換して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_change",
            "original_pattern": r"^function\s+buildLabel",
            "expected_pattern": r"^const\s+buildLabel\s*=",
            "expected_line": 36,
        },
    },
    {
        "id": "template-literal",
        "prompt": "sample_refactor.ts の buildLabel の文字列連結をテンプレートリテラルに変換して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_change",
            "original_pattern": r'return\s+"ID:\s*"\s*\+',
            "expected_pattern": r"return\s+`",
            "expected_line": 37,
        },
    },
    {
        "id": "optional-chain",
        "prompt": "sample_refactor.ts の getNestedValue のnullチェックをオプショナルチェーンに変換して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "function_refactor",
            "function_start_line": 22,
            "function_end_line": 27,
            "expected_pattern": r"\?\.",
        },
    },
    {
        "id": "default-param",
        "prompt": "sample_refactor.ts の greet に引数のデフォルト値を追加して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_change",
            "original_pattern": r"^function\s+greet\s*\(name:\s*string\)",
            "expected_pattern": r"^function\s+greet\s*\([^)]*=",
            "expected_line": 32,
        },
    },
    {
        "id": "reduce-refactor",
        "prompt": "sample_refactor.ts の calculateTotal を reduce を使って書き換えて",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "function_refactor",
            "function_start_line": 37,
            "function_end_line": 43,
            "expected_pattern": r"\.reduce\(",
        },
    },
    {
        "id": "add-export",
        "prompt": "sample_refactor.ts の Helper クラスを export して",
        "target_file": "./sample_refactor.ts",
        "check": {
            "type": "line_change",
            "original_pattern": r"^class\s+Helper\s*\{",
            "expected_pattern": r"^export\s+class\s+Helper",
            "expected_line": 48,
        },
    },
]


def read_file_lines(filepath: str) -> list[str]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read().splitlines()
    except FileNotFoundError:
        return []


def read_file_text(filepath: str) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def write_file_text(filepath: str, content: str) -> None:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)


def check_unchanged(new_lines: list[str], unchanged: list[dict]) -> tuple[bool, str]:
    """ダミーコードが変更されていないことを確認"""
    for item in unchanged:
        line_num = item["line"]
        pattern = item["pattern"]
        if line_num < 1 or line_num > len(new_lines):
            return False, f"unchanged_line_{line_num}_missing"
        if not re.search(pattern, new_lines[line_num - 1]):
            return False, f"unchanged_line_{line_num}_modified"
    return True, ""


def check_line_change(
    original_lines: list[str],
    new_lines: list[str],
    original_pattern: str,
    expected_pattern: str,
    expected_line: int,
    unchanged: list[dict] | None = None,
) -> tuple[bool, str]:
    """行の変更を検証（期待行番号とダミー未変更も確認）"""
    # 期待行で元のパターンが存在したか確認
    if expected_line < 1 or expected_line > len(original_lines):
        return False, f"expected_line_{expected_line}_out_of_range"
    if not re.search(original_pattern, original_lines[expected_line - 1]):
        return False, f"original_pattern_not_at_line_{expected_line}"

    # 変更後のファイルで期待パターンが期待行にあるか
    if expected_line > len(new_lines):
        return False, f"line_{expected_line}_missing_in_new_file"
    if not re.search(expected_pattern, new_lines[expected_line - 1]):
        return False, f"expected_pattern_not_at_line_{expected_line}"

    # ダミーコードが変更されていないか確認
    if unchanged:
        ok, reason = check_unchanged(new_lines, unchanged)
        if not ok:
            return False, reason

    return True, f"changed_at_line_{expected_line}"


def check_line_match(
    new_lines: list[str],
    line_number: int,
    pattern: str,
) -> tuple[bool, str]:
    """特定行にパターンが存在するか確認"""
    if line_number < 1 or line_number > len(new_lines):
        return False, f"line_{line_number}_out_of_range"
    if re.search(pattern, new_lines[line_number - 1]):
        return True, f"matched_at_line_{line_number}"
    return False, f"pattern_not_at_line_{line_number}"


def check_function_refactor(
    original_lines: list[str],
    new_lines: list[str],
    function_start_line: int,
    function_end_line: int,
    expected_pattern: str,
    unchanged: list[dict] | None = None,
) -> tuple[bool, str]:
    """関数内のリファクタリングを検証（範囲内で期待パターンが出現、ダミー未変更）"""
    # 範囲内の行でパターンを探す
    found_line = None
    for i in range(function_start_line - 1, min(function_end_line, len(new_lines))):
        if re.search(expected_pattern, new_lines[i]):
            found_line = i + 1
            break

    if found_line is None:
        return False, f"expected_pattern_not_in_range_{function_start_line}-{function_end_line}"

    # ダミーコードが変更されていないか確認
    if unchanged:
        ok, reason = check_unchanged(new_lines, unchanged)
        if not ok:
            return False, reason

    return True, f"pattern_found_at_line_{found_line}"


def check_jsdoc_added(
    original_lines: list[str],
    new_lines: list[str],
    function_pattern: str,
    expected_line_range: list[int],
) -> tuple[bool, str]:
    """JSDocが関数の前に追加されたか確認"""
    # 関数の行を特定
    func_line = None
    for i, line in enumerate(new_lines):
        if re.search(function_pattern, line):
            func_line = i + 1
            break

    if func_line is None:
        return False, "function_not_found"

    # 関数の前にJSDocがあるか確認
    jsdoc_start = None
    for i in range(func_line - 2, -1, -1):  # 関数の前の行を逆順に探す
        if re.search(r"^\s*/\*\*", new_lines[i]):
            jsdoc_start = i + 1
            break
        if re.search(r"^\s*\S", new_lines[i]) and not re.search(r"^\s*\*", new_lines[i]):
            break  # 別のコードがあればJSDocなし

    if jsdoc_start is None:
        return False, "jsdoc_not_found_before_function"

    return True, f"jsdoc_at_line_{jsdoc_start}_function_at_{func_line}"


def validate_task(task: dict, original_lines: list[str], new_lines: list[str]) -> tuple[bool, str]:
    """タスクの成否を検証"""
    check = task["check"]
    check_type = check["type"]

    if check_type == "line_change":
        return check_line_change(
            original_lines,
            new_lines,
            check["original_pattern"],
            check["expected_pattern"],
            check["expected_line"],
            check.get("unchanged"),
        )

    if check_type == "line_match":
        return check_line_match(
            new_lines,
            check["line_number"],
            check["pattern"],
        )

    if check_type == "function_refactor":
        return check_function_refactor(
            original_lines,
            new_lines,
            check["function_start_line"],
            check["function_end_line"],
            check["expected_pattern"],
            check.get("unchanged"),
        )

    if check_type == "jsdoc_added":
        return check_jsdoc_added(
            original_lines,
            new_lines,
            check["function_pattern"],
            check["expected_line_range"],
        )

    return False, "unknown_check_type"


def build_create_prompt(task: dict) -> str:
    return f"/create-skill {task['prompt']}。"



def build_use_prompt(task: dict, skill_name: str) -> str:
    return f"/{skill_name} {task['prompt']}"


def collect_results_keys() -> list[str]:
    keys = []
    for task in TASKS:
        keys.extend([
            f"direct_{task['id']}",  # direct_first + direct_cached の全体
            f"direct_first_{task['id']}",
            f"direct_cached_{task['id']}",
            f"create_{task['id']}",
            f"use_{task['id']}",
            f"skill_{task['id']}",  # create + use の全体
        ])
    return keys


def _normalize_task_id_token(token: str) -> str:
    token = token.strip()
    # 結果キーっぽい入力（direct_xxx など）にも対応
    for prefix in (
        "direct_first_",
        "direct_cached_",
        "direct_",
        "create_",
        "use_",
        "skill_",
    ):
        if token.startswith(prefix):
            token = token[len(prefix):]
            break
    return token.strip()


def parse_task_ids_arg(task_ids: str | None) -> list[str] | None:
    """
    --task-ids の引数をパースして、TASKS の id（例: arrow-function）一覧にする。
    - カンマ区切り/空白混在OK
    - direct_arrow-function などの結果キー形式も受ける
    """
    if not task_ids:
        return None
    tokens = []
    for raw in task_ids.split(","):
        t = _normalize_task_id_token(raw)
        if t:
            tokens.append(t)
    # 重複除去（順序維持）
    seen: set[str] = set()
    out: list[str] = []
    for t in tokens:
        if t not in seen:
            out.append(t)
            seen.add(t)
    return out


def filter_tasks_by_ids(task_ids: list[str] | None) -> list[dict]:
    if not task_ids:
        return TASKS
    wanted = set(task_ids)
    tasks = [t for t in TASKS if t["id"] in wanted]
    unknown = [tid for tid in task_ids if tid not in {t["id"] for t in TASKS}]
    if unknown:
        raise ValueError(f"Unknown task id(s): {', '.join(unknown)}")
    return tasks


def run_single_task(
    phase: str,
    task: dict,
    original_lines_by_file: dict[str, list[str]],
    original_text_by_file: dict[str, str],
    results: dict[str, list[str]],
    failed: dict[str, list[str]],
    related_hashes: dict[str, list[str]],
    failed_runs: list[dict],
    timeout: int,
    actual_skill_name: str | None = None,
    is_first_run: bool = False,
) -> tuple[bool, str | None]:
    """
    タスクを実行する。

    Args:
        is_first_run: 初回実行かどうか（directフェーズの初回はキャッシュ無効）

    Returns:
        (成功したか, 実際のスキル名)
        - createフェーズ: 作成されたスキル名を返す（失敗時はNone）
        - その他: スキル名はNone
    """
    target_file = task["target_file"]
    original_lines = original_lines_by_file[target_file]
    key = f"{phase}_{task['id']}"

    jsonl_before = common.get_jsonl_files()

    # createフェーズ: スキルディレクトリを監視
    if phase == "create":
        skills_before = get_skill_dirs()
        prompt = build_create_prompt(task)
    elif phase == "use":
        prompt = build_use_prompt(task, actual_skill_name or task["id"])
    else:
        prompt = task["prompt"]

    print()
    print("================================================")
    print(f"  実行中: {key}")

    # createフェーズとdirect_firstはキャッシュを無効化（フルコスト測定のため）
    # direct_cachedは明示的にキャッシュを有効化
    disable_cache = phase in ("create", "direct_first")
    old_cache_env = None
    if disable_cache:
        old_cache_env = os.environ.get("DISABLE_PROMPT_CACHING")
        os.environ["DISABLE_PROMPT_CACHING"] = "1"

    start_time = time.time()
    returncode, stdout, stderr = common.run_claude_command(prompt, timeout=timeout)
    elapsed = time.time() - start_time

    # 環境変数を復元
    if disable_cache:
        if old_cache_env is None:
            os.environ.pop("DISABLE_PROMPT_CACHING", None)
        else:
            os.environ["DISABLE_PROMPT_CACHING"] = old_cache_env

    print(f"  実行時間: {elapsed:.1f}s, 終了コード: {returncode}")

    # Claude Codeの出力を表示（各実行ごとに即座に表示）
    if stdout:
        print("  --- stdout ---")
        print(stdout)
        print("  --- stdout end ---")
    if stderr:
        print("  --- stderr ---")
        print(stderr)
        print("  --- stderr end ---")

    jsonl_after = common.get_jsonl_files()
    new_hash, others = common.find_new_jsonl(jsonl_before, jsonl_after)

    created_skill_name: str | None = None

    if phase == "create":
        # ディレクトリ差分から新しく作成されたスキルを検出
        skills_after = get_skill_dirs()
        new_skills = skills_after - skills_before
        if new_skills:
            created_skill_name = sorted(new_skills)[0]  # 複数あれば最初のものを採用
            if len(new_skills) > 1:
                print(f"  警告: 複数のスキルが作成されました: {new_skills}")
            skill_path = os.path.join(SKILLS_DIR, created_skill_name, "SKILL.md")
            success = os.path.exists(skill_path)
            if success:
                if created_skill_name != task["id"]:
                    print(f"  注意: 期待したスキル名 '{task['id']}' と異なる名前 '{created_skill_name}' で作成されました")
                reason = ""
            else:
                reason = "skill_md_not_found"
        else:
            success = False
            reason = "skill_not_created"
    else:
        new_lines = read_file_lines(target_file)
        success, reason = validate_task(task, original_lines, new_lines)

    if success:
        print("  結果: ✅ 成功")
        if phase == "create" and created_skill_name:
            print(f"  作成されたスキル: {created_skill_name}")
        if new_hash:
            print(f"  JSONL hash: {new_hash}")
            results[key].append(new_hash)
            if others:
                related_hashes[new_hash] = others
        else:
            print("  警告: 新しいJSONLファイルが見つかりませんでした")
    else:
        print(f"  結果: ❌ 失敗 ({reason})")
        if new_hash:
            # 失敗したセッションも両方に記録
            results[key].append(new_hash)
            failed[key].append(new_hash)
            if others:
                related_hashes[new_hash] = others
        failed_runs.append(
            {
                "phase": phase,
                "task": task["id"],
                "reason": reason,
                "returncode": returncode,
                "stderr": (stderr or "")[:200],
            }
        )

    if phase in ("direct_first", "direct_cached", "use", "create"):
        # グループ名を決定（環境変数のプレフィックスを考慮）
        group_prefix = os.environ.get("SESSIONS_GROUP_PREFIX", "")
        group_name = f"{group_prefix}{phase}_{task['id']}" if group_prefix else f"{phase}_{task['id']}"

        git_commit_and_reset(
            target_file,
            f"benchmark: {phase}_{task['id']}",
            original_text_by_file[target_file],
            session_uuid=new_hash,
            group_name=group_name,
        )

    return success, created_skill_name


def run_phase(
    phase: str,
    repeat_count: int,
    original_lines_by_file: dict[str, list[str]],
    original_text_by_file: dict[str, str],
    results: dict[str, list[str]],
    failed: dict[str, list[str]],
    related_hashes: dict[str, list[str]],
    failed_runs: list[dict],
    timeout: int,
    skill_name_map: dict[str, str] | None = None,
    tasks: list[dict] | None = None,
) -> dict[str, str]:
    """
    フェーズを実行し、タスクID -> 実際のスキル名のマッピングを返す。

    Args:
        skill_name_map: useフェーズで使用するスキル名マッピング（createフェーズで構築）

    Returns:
        タスクID -> 実際のスキル名のマッピング（createフェーズで構築、他は空dict）
    """
    print("=" * 60)
    print(f"Phase: {phase}")
    print("=" * 60)

    tasks_to_run = tasks or TASKS
    if skill_name_map is not None:
        # useフェーズ: スキルが作成されたタスクのみ実行
        tasks_to_run = [t for t in tasks_to_run if t["id"] in skill_name_map]
        if tasks is None and len(tasks_to_run) < len(TASKS):
            skipped = len(TASKS) - len(tasks_to_run)
            print(f"スキップ: {skipped}タスク（createフェーズで失敗）")

    total_runs = repeat_count * len(tasks_to_run)
    if phase == "create":
        total_runs = len(tasks_to_run)
    print(f"実行回数: {total_runs}")

    created_skill_map: dict[str, str] = {}

    if phase == "create":
        for task in tasks_to_run:
            success, skill_name = run_single_task(
                phase,
                task,
                original_lines_by_file,
                original_text_by_file,
                results,
                failed,
                related_hashes,
                failed_runs,
                timeout,
            )
            if success and skill_name:
                created_skill_map[task["id"]] = skill_name
        return created_skill_map

    for i in range(repeat_count):
        print(f"\n-- 周回 {i + 1}/{repeat_count} --")
        for task in tasks_to_run:
            actual_skill_name = skill_name_map.get(task["id"]) if skill_name_map else None
            run_single_task(
                phase,
                task,
                original_lines_by_file,
                original_text_by_file,
                results,
                failed,
                related_hashes,
                failed_runs,
                timeout,
                actual_skill_name=actual_skill_name,
                is_first_run=(i == 0),  # 初回のみTrue
            )

    return created_skill_map


def _create_benchmark_start_marker() -> None:
    """
    ベンチマーク実行開始を示す空コミットを現在のブランチ（mainまたはbench-worktree）に作成する。
    これにより Git 履歴上で「このタイミングでテストした」が視覚的に分かりやすくなり、
    各タスクのコミットがこの開始点から派生している構造が明確になる。
    """
    run_id = _get_benchmark_run_id()
    message = f"benchmark start: {run_id}"

    # 現在のブランチに空コミットを作成
    result = subprocess.run(
        ["git", "commit", "--allow-empty", "-m", message],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        # コミットハッシュを取得
        hash_result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
        )
        if hash_result.returncode == 0:
            commit_hash = hash_result.stdout.strip()
            print(f"ベンチマーク開始マーカー: {commit_hash} ({run_id})")
            # 参照として保存
            _save_commit_ref(commit_hash, message)
    else:
        print(f"警告: 開始マーカーコミットの作成に失敗: {result.stderr.strip()}")


def main(
    phase: str,
    repeat_count: int,
    timeout: int,
    task_ids: str | None = None,
) -> None:
    parsed_task_ids = parse_task_ids_arg(task_ids)
    try:
        tasks_to_run = filter_tasks_by_ids(parsed_task_ids)
    except ValueError as e:
        print(f"エラー: {e}")
        return

    files = {task["target_file"] for task in tasks_to_run}
    original_text_by_file = {path: read_file_text(path) for path in files}
    original_lines_by_file = {path: original_text_by_file[path].splitlines() for path in files}

    # ベンチマーク開始マーカーコミットを作成
    _create_benchmark_start_marker()

    keys = collect_results_keys()
    results = {k: [] for k in keys}
    failed = {k: [] for k in keys}
    related_hashes = {}
    failed_runs = []
    task_count = len(tasks_to_run)

    if phase == "direct":
        # 初回実行（キャッシュなし）
        run_phase(
            "direct_first",
            1,
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        # キャッシュあり実行
        run_phase(
            "direct_cached",
            repeat_count,
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        total_runs = task_count + repeat_count * task_count

        # direct_* に direct_first + direct_cached の結果を集約
        for task in tasks_to_run:
            task_id = task["id"]
            direct_key = f"direct_{task_id}"
            direct_first_key = f"direct_first_{task_id}"
            direct_cached_key = f"direct_cached_{task_id}"
            results[direct_key] = results[direct_first_key] + results[direct_cached_key]
            failed[direct_key] = failed[direct_first_key] + failed[direct_cached_key]
    elif phase == "direct-first":
        run_phase(
            "direct_first",
            1,  # 初回のみ実行
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        total_runs = task_count
    elif phase == "direct-cached":
        run_phase(
            "direct_cached",
            repeat_count,
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        total_runs = repeat_count * task_count
    elif phase == "create":
        run_phase(
            "create",
            1,
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        total_runs = task_count
    elif phase == "use":
        # 既存のスキルディレクトリから作成されたスキルを取得
        existing_skills = get_skill_dirs()
        skill_name_map = {}
        for task in tasks_to_run:
            task_id = task["id"]
            # タスクIDに対応するスキル名を探す（kebab-case変換）
            possible_names = [
                task_id.replace("_", "-"),
                task_id,
            ]
            for name in possible_names:
                if name in existing_skills:
                    skill_name_map[task_id] = name
                    break

        if not skill_name_map:
            print("\n警告: 利用可能なスキルが見つかりません。先に --phase create を実行してください")
            total_runs = 0
        else:
            print(f"\n検出されたスキル: {', '.join(skill_name_map.values())}")
            run_phase(
                "use",
                repeat_count,
                original_lines_by_file,
                original_text_by_file,
                results,
                failed,
                related_hashes,
                failed_runs,
                timeout,
                skill_name_map=skill_name_map,
                tasks=tasks_to_run,
            )
            total_runs = repeat_count * len(skill_name_map)
    else:  # phase == "skill"
        skill_name_map = run_phase(
            "create",
            1,
            original_lines_by_file,
            original_text_by_file,
            results,
            failed,
            related_hashes,
            failed_runs,
            timeout,
            tasks=tasks_to_run,
        )
        if skill_name_map:
            run_phase(
                "use",
                repeat_count,
                original_lines_by_file,
                original_text_by_file,
                results,
                failed,
                related_hashes,
                failed_runs,
                timeout,
                skill_name_map=skill_name_map,
                tasks=tasks_to_run,
            )
            total_runs = task_count + repeat_count * len(skill_name_map)
        else:
            print("\n警告: createフェーズで成功したタスクがないため、useフェーズをスキップします")
            total_runs = task_count

        # skill_* に create + use の結果を集約
        for task in tasks_to_run:
            task_id = task["id"]
            skill_key = f"skill_{task_id}"
            create_key = f"create_{task_id}"
            use_key = f"use_{task_id}"
            results[skill_key] = results[create_key] + results[use_key]
            failed[skill_key] = failed[create_key] + failed[use_key]

    output_data = {
        **results,
        "failed": failed,
        "related": related_hashes,
    }

    common.merge_results(output_data, OUTPUT_FILE, keys)
    common.print_summary(results, failed, related_hashes, failed_runs, total_runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="create-skill ベンチマーク")
    parser.add_argument(
        "--phase",
        choices=["direct", "direct-first", "direct-cached", "create", "use", "skill"],
        required=True,
        help="実行フェーズ (direct: 初回+キャッシュあり / direct-first: 初回のみ / direct-cached: キャッシュあり / create: スキル作成のみ / use: スキル使用のみ / skill: create + use)",
    )
    parser.add_argument(
        "-n",
        "--repeat",
        type=int,
        default=1,
        help="周回数 (direct: キャッシュありの周回数 / direct-first: 常に1回 / direct-cached/use: 全体の周回数 / create: 常に1回 / skill: use の周回数、create は常に1回)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="claude 実行タイムアウト秒数",
    )
    parser.add_argument(
        "--task-ids",
        help="実行するタスクIDをカンマ区切りで指定（例: arrow-function,template-literal）。direct_arrow-function 等の結果キー形式も可。未指定なら全タスク。",
    )

    args = parser.parse_args()
    main(
        phase=args.phase,
        repeat_count=args.repeat,
        timeout=args.timeout,
        task_ids=args.task_ids,
    )
