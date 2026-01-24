#!/usr/bin/env python3
"""
Benchmark履歴分析ツール

git reflogを使ってbenchmarkで記録した変更履歴を分析・一覧表示します。

使用例:
    # 全履歴を一覧表示
    python analyze_benchmark_history.py --list

    # directフェーズのみ、差分付き
    python analyze_benchmark_history.py --phase direct --show

    # 特定タスクの履歴
    python analyze_benchmark_history.py --task-id type-to-interface --show

    # 日時範囲指定
    python analyze_benchmark_history.py --since "2025-01-22 10:00" --until "2025-01-22 12:00"

    # 統計情報のみ
    python analyze_benchmark_history.py --stat
"""

import argparse
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime


@dataclass
class BenchmarkCommit:
    """Benchmarkコミットの情報"""

    hash: str
    date: datetime
    phase: str
    task_id: str
    message: str


def get_reflog_entries() -> list[dict]:
    """git reflogからすべてのエントリを取得"""
    result = subprocess.run(
        [
            "git",
            "log",
            "--all",
            "--reflog",
            "--format=%H|%aI|%s",
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Error: git log failed: {result.stderr}")
        return []

    entries = []
    for line in result.stdout.strip().split("\n"):
        if not line:
            continue
        parts = line.split("|", 2)
        if len(parts) >= 3:
            entries.append(
                {
                    "hash": parts[0],
                    "date": parts[1],
                    "message": parts[2],
                }
            )
    return entries


def parse_benchmark_commits(entries: list[dict]) -> list[BenchmarkCommit]:
    """benchmarkコミットのみを抽出してパース"""
    # コミットメッセージ形式: "benchmark: {phase}_{task_id}"
    pattern = re.compile(r"^benchmark:\s*(\w+)_(.+)$")

    commits = []
    for entry in entries:
        match = pattern.match(entry["message"])
        if match:
            phase = match.group(1)
            task_id = match.group(2)
            try:
                date = datetime.fromisoformat(entry["date"])
            except ValueError:
                continue
            commits.append(
                BenchmarkCommit(
                    hash=entry["hash"],
                    date=date,
                    phase=phase,
                    task_id=task_id,
                    message=entry["message"],
                )
            )
    return commits


def filter_commits(
    commits: list[BenchmarkCommit],
    phase: str | None = None,
    task_id: str | None = None,
    since: datetime | None = None,
    until: datetime | None = None,
) -> list[BenchmarkCommit]:
    """コミットをフィルタリング"""
    filtered = commits

    if phase:
        filtered = [c for c in filtered if c.phase == phase]

    if task_id:
        filtered = [c for c in filtered if c.task_id == task_id]
    if since:
        filtered = [c for c in filtered if c.date >= since]

    if until:
        filtered = [c for c in filtered if c.date <= until]

    return filtered


def get_commit_diff(commit_hash: str) -> str:
    """コミットの差分を取得（色付き）"""
    result = subprocess.run(
        ["git", "show", "--color=always", "--format=", commit_hash],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        # stdoutが空でも「変更なし」と誤認しない
        err = (result.stderr or "").strip()
        return f"(git show failed: {err})\n"
    return result.stdout


def get_commit_stat(commit_hash: str) -> str:
    """コミットの統計情報を取得（色付き）"""
    result = subprocess.run(
        ["git", "show", "--color=always", "--stat", "--format=", commit_hash],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        err = (result.stderr or "").strip()
        return f"(git show failed: {err})"
    return result.stdout.strip()


def print_list(commits: list[BenchmarkCommit]) -> None:
    """コミット一覧を表示"""
    if not commits:
        print("No benchmark commits found.")
        return

    # 列幅を計算
    max_phase = max(len(c.phase) for c in commits)
    max_task = max(len(c.task_id) for c in commits)

    print(f"{'Date':<19} | {'Phase':<{max_phase}} | {'Task ID':<{max_task}} | Hash")
    print("-" * (19 + 3 + max_phase + 3 + max_task + 3 + 7))

    for commit in commits:
        date_str = commit.date.strftime("%Y-%m-%d %H:%M:%S")
        print(
            f"{date_str} | {commit.phase:<{max_phase}} | "
            f"{commit.task_id:<{max_task}} | {commit.hash[:7]}"
        )

    print(f"\nTotal: {len(commits)} commits")


def print_show(commits: list[BenchmarkCommit]) -> None:
    """コミットの差分を表示"""
    if not commits:
        print("No benchmark commits found.")
        return

    for i, commit in enumerate(commits):
        if i > 0:
            print()
        date_str = commit.date.strftime("%Y-%m-%d %H:%M:%S")
        print(f"=== {commit.phase}_{commit.task_id} ({commit.hash[:7]}) ===")
        print(f"Date: {date_str}")
        print()
        diff = get_commit_diff(commit.hash)
        if diff:
            print(diff)
        else:
            print("(no changes)")


def print_stat(commits: list[BenchmarkCommit]) -> None:
    """コミットの統計情報を表示"""
    if not commits:
        print("No benchmark commits found.")
        return

    for commit in commits:
        date_str = commit.date.strftime("%Y-%m-%d %H:%M:%S")
        print(f"=== {commit.phase}_{commit.task_id} ({commit.hash[:7]}) ===")
        print(f"Date: {date_str}")
        stat = get_commit_stat(commit.hash)
        if stat:
            print(stat)
        else:
            print("(no changes)")
        print()


def parse_datetime(s: str) -> datetime:
    """日時文字列をパース（複数フォーマット対応）"""
    s = s.strip()
    # タイムゾーン付きはそのまま解釈
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is not None:
            return dt
    except ValueError:
        dt = None

    # タイムゾーンなしはローカルタイムとして扱う
    local_tz = datetime.now().astimezone().tzinfo
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
    ]
    for fmt in formats:
        try:
            naive = datetime.strptime(s, fmt)
            return naive.replace(tzinfo=local_tz)
        except ValueError:
            continue
    raise ValueError(f"Invalid datetime format: {s}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Benchmark履歴分析ツール",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  %(prog)s --list                          # 全履歴を一覧表示
  %(prog)s --phase direct --show           # directフェーズの差分を表示
  %(prog)s --task-id type-to-interface     # 特定タスクの履歴
  %(prog)s --since "2025-01-22 10:00"      # 日時以降のコミット
        """,
    )

    # フィルタオプション
    parser.add_argument(
        "--phase",
        choices=["direct", "create", "use"],
        help="フェーズで絞り込み",
    )
    parser.add_argument(
        "--task-id",
        help="タスクIDで絞り込み",
    )
    parser.add_argument(
        "--since",
        help="開始日時（例: '2025-01-22 10:00'）",
    )
    parser.add_argument(
        "--until",
        help="終了日時（例: '2025-01-22 12:00'）",
    )

    # 出力モード
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "--list",
        action="store_true",
        default=True,
        help="コミット一覧を表示（デフォルト）",
    )
    output_group.add_argument(
        "--show",
        action="store_true",
        help="各コミットの差分を表示",
    )
    output_group.add_argument(
        "--stat",
        action="store_true",
        help="変更統計のみ表示",
    )

    args = parser.parse_args()

    # 日時パース
    since = None
    until = None
    if args.since:
        try:
            since = parse_datetime(args.since)
        except ValueError as e:
            parser.error(str(e))
    if args.until:
        try:
            until = parse_datetime(args.until)
        except ValueError as e:
            parser.error(str(e))

    # reflogからエントリ取得
    entries = get_reflog_entries()
    if not entries:
        print("No git log entries found.")
        return

    # benchmarkコミットを抽出
    commits = parse_benchmark_commits(entries)

    # フィルタリング
    commits = filter_commits(
        commits,
        phase=args.phase,
        task_id=args.task_id,
        since=since,
        until=until,
    )

    # 日時順にソート（新しい順）
    commits.sort(key=lambda c: c.date, reverse=True)

    # 出力
    if args.show:
        print_show(commits)
    elif args.stat:
        print_stat(commits)
    else:
        print_list(commits)


if __name__ == "__main__":
    main()
