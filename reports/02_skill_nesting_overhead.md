# 検証2: スキルのネストによる効率悪化

## 概要

本レポートでは、スキルのネスト/抽象化がトークン効率を悪化させるかを検証する。

---

## 試行の詳細

### 基礎検証

#### nested_skill_incorrect (ab) - ネスト + 短縮名

**呼び出し方法**: `/example-skill-ab`

**スキルファイル** (`.claude/skills/ab/SKILL.md`):

```markdown
---
name: example-skill-ab
description: ab
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-ab

SKILLSのaとbを実行してください
```

**呼び出されるスキル a** (`.claude/skills/a/SKILL.md`):

```markdown
---
name: example-skill-a
description: a
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-a

`./test`に
\`\`\`
a: <現在の時刻>
\`\`\`
を追加してください
```

**呼び出されるスキル b** (`.claude/skills/b/SKILL.md`):

```markdown
---
name: example-skill-b
description: b
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-b

`./test`に
\`\`\`
b: <現在の時刻>
\`\`\`
を追加してください
```

#### nested_skill_correct (cd) - ネスト + フルネーム

**呼び出し方法**: `/example-skill-cd`

**スキルファイル** (`.claude/skills/cd/SKILL.md`):

```markdown
---
name: example-skill-cd
description: cd
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-cd

SKILLSのexample-skill-cとexample-skill-dを実行してください
```

**呼び出されるスキル c** (`.claude/skills/c/SKILL.md`):

```markdown
---
name: example-skill-c
description: c
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-c

`./test`に
\`\`\`
c: <現在の時刻>
\`\`\`
を追加してください
```

**呼び出されるスキル d** (`.claude/skills/d/SKILL.md`):

```markdown
---
name: example-skill-b
description: b
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-d

`./test`に
\`\`\`
b: <現在の時刻>
\`\`\`
を追加してください
```

> [!warning] 査読時の注記（2026-01-22）
>
> このスキル定義には不整合があります（`name: example-skill-b`、`b: <現在の時刻>`）。
> 正しくは `name: example-skill-d`、`d: <現在の時刻>` であるべきです。
> コピペミスと思われますが、検証結果への影響はありません。

#### expanded_in_skills (ef) - 展開形式（ネストなし）

**呼び出し方法**: `/example-skill-ef`

**スキルファイル** (`.claude/skills/ef/SKILL.md`):

```markdown
---
name: example-skill-ef
description: ef
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

===example-skill-e

`./test`に
\`\`\`
e: <現在の時刻>
\`\`\`
を追加してください

===end example-skill-e

===example-skill-f

`./test`に
\`\`\`
f: <現在の時刻>
\`\`\`
を追加してください

===end example-skill-f
```

---

### Git検証

#### git_a - ネスト呼び出し

**呼び出し方法**: `/git-a`

**スキルファイル** (`.claude/skills/git-a/SKILL.md`):

```markdown
---
name: git-a
description: このワークフローは明示的に呼び出されない限り使用しません
allowed-tools: Bash, Read
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# git-a

SKILLSのgit-analyzeとgit-addとgit-commitを実行してください
```

**呼び出されるスキル git-analyze** (`.claude/skills/git-analyze/SKILL.md`):

```markdown
---
name: git-analyze
description: リポジトリの状態を確認
allowed-tools: Bash
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# git-analyze

## 変更量について確認する

`git diff --stat` コマンドを実行して、変更されたファイルの一覧と変更量を確認してください。

## 詳細な変更内容を確認する

変更行の多いファイルについて、`git diff <file>` コマンドを実行して詳細な変更内容を確認してください。

> [!important]
>
> - package.lock.json や yarn.lock のような依存関係のロックファイルの大幅な変更はgit diffで確認する必要はありません。

## ステージングの状態を確認する

`git status` コマンドを実行して、ステージングされているファイルとされていないファイルの状態を確認してください。
もし知らないファイルがステージングされている場合、別のタスクによってコミット作業が進行している可能性があります。

## 注意点

- 同時並行で他のタスクが進行している可能性があります。知らない変更があっても驚かないでください。

# 後の作業

- git add や git commit を行う前に、変更内容を十分に理解してください。
- 現在の変更内容をもとにユーザーに次の作業を提案
- 別のタスクのコミットが進行している場合、後の作業を中断してユーザーに確認してください。
```

**呼び出されるスキル git-add** (`.claude/skills/git-add/SKILL.md`):

```markdown
---
name: git-add
description: git add を実行してファイルをステージング
allowed-tools: Bash, Read
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# 前の作業

ステージングすべきファイルを特定してあるべきです。
そうでない場合、この後の作業を中断してユーザーに確認してください。

# git-add

## ステージングする

適切なファイルを `git add <file>` コマンドでステージングしてください。

## ステージングの確認

ステージングが正しく行われたことを確認するために、`git status` コマンドを実行してステージングされたファイルの一覧を表示してください。
その結果をもとに、ステージングが正しく反映されていることを確認してください。

# 後の作業

- git commit
- git stash
```

**呼び出されるスキル git-commit** (`.claude/skills/git-commit/SKILL.md`):

```markdown
---
name: git-commit
description: git commit を実行してコミットを作成
allowed-tools: Bash
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# git-commit

ステージングしたファイルに基づいて、適切なコミットメッセージを作成してください。
コミットのテンプレートは以下の通りです

\`\`\`
<タイプ>(<スコープ>): <概要>
<空行>

- <詳細な説明1>
- <詳細な説明2>
- ...
  <空行>
  co-authored-by: <あなた(AIエージェント)のモデル名> <メールアドレスっぽい文字列>
  \`\`\`

# コミットを作成する

作成したコミットメッセージを使用して、`git commit -m "<コミットメッセージ>"` コマンドでコミットを作成してください。

- コミットメッセージないの改行は `\n` で表現しても反映されないことに注意してください。
- 改行を用いてコミットメッセージを入力してください。
  - もしできない場合は`-m`を複数使用することで改行することができます

# コミットの確認

コミットが正しく作成されたことを確認するために、`git log -1` コマンドを実行して最新のコミット情報を表示してください。
その結果をもとに、コミットメッセージが正しく反映されていることを確認してください。
```

#### git_commit_flow - 展開形式（ネストなし）

**呼び出し方法**: `/git-commit-flow`

**スキルファイル**: 検証1のGit検証セクションを参照

（git-analyze, git-add, git-commitの内容が`===section`形式で1つのファイルに展開されている）

---

## 検証対象スキルの設計意図

### 基礎検証（ab/cd/ef）

同じ結果（ファイルにタイムスタンプを追加）を得るための3つの異なるアプローチ：

```
ab（ネスト + 短縮名）
├── "SKILLSのaとbを実行してください"
├── → Skill a を呼び出し → 実際の作業
└── → Skill b を呼び出し → 実際の作業

cd（ネスト + フルネーム）
├── "SKILLSのexample-skill-cとexample-skill-dを実行してください"
├── → Skill c を呼び出し → 実際の作業
└── → Skill d を呼び出し → 実際の作業

ef（展開形式 - ネストなし）
├── ===example-skill-e 内容を直接記述 ===end
└── ===example-skill-f 内容を直接記述 ===end
```

**期待される結果**:

- ef（展開形式）が最も効率的
- ab（短縮名）が最も非効率（スキル検索コスト発生）

### Git検証（git-a/git-commit-flow）

```
git-a（ネスト呼び出し）
├── "SKILLSのgit-analyzeとgit-addとgit-commitを実行してください"
├── → Skill git-analyze を呼び出し → 作業
├── → Skill git-add を呼び出し → 作業
└── → Skill git-commit を呼び出し → 作業

git-commit-flow（展開形式 - ネストなし）
├── ===git-analyze 内容を直接記述 ===end
├── ===git-add 内容を直接記述 ===end
└── ===git-commit 内容を直接記述 ===end
```

**期待される結果**:

- git-commit-flow（展開形式）がgit-a（ネスト）より効率的

---

## 検証結果

### 基礎検証（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A nested_skill_incorrect,nested_skill_correct,expanded_in_skills`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
nested_skill_incorrect (ab)                  |    32.7s |   4    |     8,590 |    309,140 |      76
nested_skill_correct (cd)                    |    32.7s |   4    |     6,367 |    305,763 |      53
expanded_in_skills (ef)                      |    18.1s |   20   |     3,444 |    147,119 |      21
```

#### セッション別ツール呼び出しパターン（show_skill_history.py出力）

**情報ソース**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A nested_skill_incorrect,nested_skill_correct,expanded_in_skills`

**nested_skill_incorrect (ab) - ネスト + 短縮名**:

| #   | ツール呼び出しパターン                                      | Calls |
| --- | ----------------------------------------------------------- | ----- |
| 1   | Skill(a)→Skill(b)→Read→Read→Bash(cat)→Bash(date)→Write      | 7     |
| 2   | Skill(a)→Read→Edit→Skill(b)→Read→Edit                       | 6     |
| 3   | Skill(a)→Read→Bash(date)→Edit→Skill(b)→Bash(date)→Read→Edit | 8     |
| 4   | Skill(a)→Read→Bash(date)→Edit→Skill(b)→Read→Bash(date)→Edit | 8     |

→ **Skillコールが必ず発生**、その後に各スキルの処理

**nested_skill_correct (cd) - ネスト + フルネーム**:

| #   | ツール呼び出しパターン                                      | Calls |
| --- | ----------------------------------------------------------- | ----- |
| 1   | Skill(c)→Read→Edit→Skill(d)→Read→Edit                       | 6     |
| 2   | Skill(c)→Read→Bash(date)→Edit→Skill(d)→Read→Bash(date)→Edit | 8     |
| 3   | Skill(c)→Skill(d)→Read→Bash(date)→Edit                      | 5     |
| 4   | Skill(c)→Read→Bash(date)→Edit→Skill(d)→Bash(date)→Read→Edit | 8     |

→ **Skillコールが必ず発生**、短縮名より効率的

**expanded_in_skills (ef) - 展開形式**:

| #    | ツール呼び出しパターン | Calls |
| ---- | ---------------------- | ----- |
| 1    | Read→Edit              | 2     |
| 2-20 | Read→(Bash)→Edit       | 2-4   |

→ **Skillコールなし**、直接作業のみ

**要点**:

- **ネスト vs 展開**: nested_incorrect(8,590) vs expanded(3,444) → ネストで**2.5倍**のトークン消費
- **時間**: nested(32.7s) vs expanded(18.1s) → ネストで**1.8倍**の処理時間
- **短縮名 vs フルネーム**: incorrect(8,590) vs correct(6,367) → フルネームが**26%効率的**
- **Skillコール**: ネストでは6-8 calls、展開では2-4 calls

### 基礎検証（キャッシュなし）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A nested_skill_incorrect_no_cache,nested_skill_correct_no_cache,expanded_in_skills_no_cache`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
nested_skill_incorrect_no_cache              |    40.0s |   10   |   124,878 |    193,806 |     190
nested_skill_correct_no_cache                |    36.9s |   9    |   115,392 |    179,722 |     161
expanded_in_skills_no_cache                  |    24.0s |   13   |    55,795 |     94,158 |     121
```

**要点**:

- **ネスト vs 展開**: nested_incorrect(124,878) vs expanded(55,795) → ネストで**2.2倍**
- キャッシュなしでもネストのオーバーヘッドは顕著

---

### Git検証（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a,git_commit_flow`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
git_a (ネスト)                               |    45.9s |   5    |    12,931 |    414,609 |      33
git_commit_flow (展開)                       |    37.8s |   5    |     7,411 |    306,332 |      56
```

**要点**:

- **IN(New)**: git_a(12,931) vs git_commit_flow(7,411) → ネストで**1.7倍**のトークン消費
- **TIME**: git_a(45.9s) vs git_commit_flow(37.8s) → ネストで**1.2倍**の処理時間
- **CACHE**: git_a(414,609) vs git_commit_flow(306,332) → ネストで1.4倍のキャッシュ使用

### Git検証（キャッシュなし）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a_no_cache,git_commit_flow_no_cache`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
git_a_no_cache                               |    53.7s |   6    |   181,840 |    288,992 |      61
git_commit_flow_no_cache                     |    39.2s |   7    |   118,615 |    185,260 |      86
```

**要点**:

- **IN(New)**: git_a(181,840) vs git_commit_flow(118,615) → ネストで**1.5倍**
- キャッシュなしでもネストのオーバーヘッドは存在

---

## ツール呼び出しパターンの違い（show_skill_history.py出力）

**情報ソース**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A nested_skill_incorrect,nested_skill_correct,expanded_in_skills,git_a,git_commit_flow`

### nested_skill_incorrect（ネスト + 短縮名）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T18:17:55  | Skill      | a                    ← Skillコール
2026-01-21T18:17:55  | Skill      | b                    ← Skillコール
2026-01-21T18:17:59  | Read       | ~/claude_test/test
2026-01-21T18:18:04  | Read       | ~/claude_test/test
2026-01-21T18:18:07  | Bash       | cat ...
2026-01-21T18:18:11  | Bash       | date '+%Y-%m-%d %H:%M:%S'
2026-01-21T18:18:14  | Write      | ~/claude_test/test
Total Calls: 7
```

**パターン**: Skill a, b を呼び出し → 各スキルのコンテキスト読み込み → 実際の作業

### nested_skill_correct（ネスト + フルネーム）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T18:18:25  | Skill      | c                    ← Skillコール
2026-01-21T18:18:28  | Read       | ~/claude_test/test
2026-01-21T18:18:32  | Edit       | ...
2026-01-21T18:18:36  | Skill      | d                    ← Skillコール
2026-01-21T18:18:39  | Read       | ~/claude_test/test
2026-01-21T18:18:43  | Edit       | ...
Total Calls: 6
```

**パターン**: Skill c を呼び出し → 作業 → Skill d を呼び出し → 作業

### expanded_in_skills（展開形式 - ネストなし）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T18:18:57  | Read       | ~/claude_test/test
2026-01-21T18:19:01  | Edit       | ...
Total Calls: 2
```

**パターン**: **Skillコールなし** → 直接作業のみ

---

### git_a（ネスト呼び出し）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T19:04:45  | Skill      | git-analyze          ← Skillコール
2026-01-21T19:04:49  | Bash       | git diff --stat
2026-01-21T19:04:50  | Bash       | git status
2026-01-21T19:04:55  | Bash       | file test2
2026-01-21T19:04:55  | Read       | ~/claude_test/test2
2026-01-21T19:05:05  | Skill      | git-add              ← Skillコール
2026-01-21T19:05:08  | Bash       | git add test2
2026-01-21T19:05:09  | Bash       | git status
2026-01-21T19:05:16  | Skill      | git-commit           ← Skillコール
2026-01-21T19:05:22  | Bash       | git commit -m "..."
2026-01-21T19:05:24  | Bash       | git log -1
Total Calls: 11
```

**パターン**: **3つのSkillを連続呼び出し** → 各Skillのコンテキストが都度読み込まれる

### git_commit_flow（展開形式 - ネストなし）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T19:01:00  | Bash       | git diff --stat
2026-01-21T19:01:00  | Bash       | git status
2026-01-21T19:01:10  | Read       | ~/claude_test/test2
2026-01-21T19:01:15  | Bash       | git add test2
2026-01-21T19:01:18  | Bash       | git status
2026-01-21T19:01:26  | Bash       | git commit -m "..."
2026-01-21T19:01:28  | Bash       | git log -1
Total Calls: 7
```

**パターン**: **Skillコールなし** → 直接Bashコマンドを実行

---

## ネストのオーバーヘッド分析

### なぜネストは非効率なのか

1. **Skillコールのオーバーヘッド**
   - 各Skill呼び出しで、スキルファイルの内容がコンテキストに追加される
   - 複数のSkillを呼び出すと、それぞれのコンテキストが積み重なる

2. **コンテキストの重複**
   - ネストされたスキルが同じ情報を参照する場合、重複してトークンを消費
   - 展開形式なら一度の読み込みで完結

3. **スキル検索コスト（短縮名の場合）**
   - 短縮名（"a", "b"）だとスキル検索が発生
   - フルネーム（"example-skill-c"）だと直接参照できる

### 数値で見るオーバーヘッド

**情報ソース**: 上記の各検証結果から抽出したIN(New)トークン数

| 比較                   | ネスト  | 展開    | オーバーヘッド |
| ---------------------- | ------- | ------- | -------------- |
| 基礎（キャッシュあり） | 8,590   | 3,444   | **2.5倍**      |
| 基礎（キャッシュなし） | 124,878 | 55,795  | **2.2倍**      |
| Git（キャッシュあり）  | 12,931  | 7,411   | **1.7倍**      |
| Git（キャッシュなし）  | 181,840 | 118,615 | **1.5倍**      |

---

## 外れ値の分析と除外判断

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -d 1` および `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A <グループ名>`

### 特定した外れ値

| グループ                        | セッションID                         | 問題                  | 判断     |
| ------------------------------- | ------------------------------------ | --------------------- | -------- |
| nested_skill_incorrect_no_cache | 4872c8f5-d2bc-40cf-915d-1162c9ed8579 | OUT=666（異常に高い） | 除外推奨 |
| nested_skill_incorrect_no_cache | e4b94e4c-c7dd-4216-a87f-2c9a1b1092cd | OUT=370               | 除外検討 |
| nested_skill_correct_no_cache   | 69d4eeaf-ae00-4a02-baf0-d52bf9742116 | OUT=535               | 除外推奨 |

### 除外すべきでないケース

以下のパターンはスキル構造に起因するものであり、除外すべきではない：

- ネスト呼び出しによる追加のSkillコール（設計上の特性）
- 各Skill呼び出し後のコンテキスト読み込み
- 短縮名によるスキル検索

これらは「ネストのオーバーヘッド」として分析対象に含めるべきです。

---

## 結論

### 主要な発見

1. **ネストは1.5〜2.5倍のトークンオーバーヘッドを発生**
   - 複数のSkill呼び出しが原因
   - キャッシュの有無に関わらず顕著

2. **展開形式（`===section`）はネストを回避できる**
   - 同じ機能を1つのスキルファイルに埋め込む
   - Skillコールなしで直接作業可能

3. **スキル名はフルネームで指定すべき**
   - 短縮名（a, b）より26%効率的
   - スキル検索コストを削減

### オーバーヘッドの発生メカニズム

```
ネスト呼び出し:
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   ab スキル  │ → │   a スキル   │ → │   b スキル   │
│ (コンテキスト) │    │ (コンテキスト) │    │ (コンテキスト) │
└─────────────┘    └─────────────┘    └─────────────┘
       ↓                  ↓                  ↓
  トークン消費       トークン消費       トークン消費
       =                  +                  +
                   合計: 3つ分のコンテキスト

展開形式:
┌─────────────────────────────────────┐
│          ef スキル                   │
│  ===a 内容を直接埋め込み ===end      │
│  ===b 内容を直接埋め込み ===end      │
└─────────────────────────────────────┘
                ↓
          トークン消費 = 1つ分のコンテキスト
```

### 推奨事項

| 状況                             | 推奨アプローチ                              |
| -------------------------------- | ------------------------------------------- |
| 複数のステップを含むワークフロー | 展開形式（`===section`）で1つのスキルに統合 |
| スキルの再利用が必要             | ネストは最小限に、可能な限り展開            |
| スキル名の指定                   | 常にフルネームを使用                        |
| 新規スキル設計                   | ネストより展開を優先                        |
