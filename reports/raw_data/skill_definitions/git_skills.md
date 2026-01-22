# Gitスキル定義

## スキル関係図

```mermaid
graph TD
    subgraph nested [ネスト形式: git-a]
        git_a[git-a] --> git_analyze[git-analyze]
        git_a --> git_add[git-add]
        git_a --> git_commit[git-commit]
    end

    subgraph expanded [展開形式: git-commit-flow]
        git_commit_flow[git-commit-flow]
        git_commit_flow -.-> |"===section"| analyze_content["git-analyze の内容"]
        git_commit_flow -.-> |"===section"| add_content["git-add の内容"]
        git_commit_flow -.-> |"===section"| commit_content["git-commit の内容"]
    end

    subgraph atomic [アトミックスキル]
        git_analyze
        git_add
        git_commit
    end
```

---

## アトミックスキル

### git-analyze/SKILL.md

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

### git-add/SKILL.md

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

### git-commit/SKILL.md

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

```
<タイプ>(<スコープ>): <概要>
<空行>
- <詳細な説明1>
- <詳細な説明2>
- ...
<空行>
co-authored-by: <あなた(AIエージェント)のモデル名> <メールアドレスっぽい文字列>
```

# コミットを作成する

作成したコミットメッセージを使用して、`git commit -m "<コミットメッセージ>"` コマンドでコミットを作成してください。
- コミットメッセージないの改行は `\n` で表現しても反映されないことに注意してください。
- 改行を用いてコミットメッセージを入力してください。
  - もしできない場合は`-m`を複数使用することで改行することができます
例えば、以下のように実行します。

```
git commit -m "fix(login): 修正内容の概要

- 詳細な説明1
- 詳細な説明2
co-authored-by: Claude sonnet <claude-ai@example.com>
```

このようにすることで人間がコミットを確認する際に読みやすくなります。

もし`-m`を複数使用することで改行することができない場合、以下のように実行します。
```
git commit -m "fix(login): 修正内容の概要"-m "" -m "- 詳細な説明1" -m "- 詳細な説明2"
-m "co-authored-by: Claude sonnet <claude-ai@example.com>"
```

```
fix(login): 修正内容の概要

- 詳細な説明1
- 詳細な説明2
co-authored-by: Claude sonnet <claude-ai@example.com>
```
のようになります

# コミットの確認

コミットが正しく作成されたことを確認するために、`git log -1` コマンドを実行して最新のコミット情報を表示してください。
その結果をもとに、コミットメッセージが正しく反映されていることを確認してください。
```

---

## ネスト形式

### git-a/SKILL.md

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

**特徴**: 3つのスキルを順番に呼び出し → **Skillツールが発生**（git-analyze, git-add, git-commit）

---

## 展開形式

### git-commit-flow/SKILL.md

```markdown
---
name: git-commit-flow
description: リポジトリを分析して適切にコミットを実行
allowed-tools: Bash, Read
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

===git-analyze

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

===end git-analyze

===git-add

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

===end git-add

===git-commit

# git-commit

ステージングしたファイルに基づいて、適切なコミットメッセージを作成してください。
コミットのテンプレートは以下の通りです

```
<タイプ>(<スコープ>): <概要>
<空行>
- <詳細な説明1>
- <詳細な説明2>
- ...
<空行>
co-authored-by: <あなた(AIエージェント)のモデル名> <メールアドレスっぽい文字列>
```

# コミットを作成する

作成したコミットメッセージを使用して、`git commit -m "<コミットメッセージ>"` コマンドでコミットを作成してください。
- コミットメッセージないの改行は `\n` で表現しても反映されないことに注意してください。
- 改行を用いてコミットメッセージを入力してください。
  - もしできない場合は`-m`を複数使用することで改行することができます
例えば、以下のように実行します。

```
git commit -m "fix(login): 修正内容の概要

- 詳細な説明1
- 詳細な説明2
co-authored-by: Claude sonnet <claude-ai@example.com>
```

このようにすることで人間がコミットを確認する際に読みやすくなります。

もし`-m`を複数使用することで改行することができない場合、以下のように実行します。
```
git commit -m "fix(login): 修正内容の概要"-m "" -m "- 詳細な説明1" -m "- 詳細な説明2"
-m "co-authored-by: Claude sonnet <claude-ai@example.com>"
```

```
fix(login): 修正内容の概要

- 詳細な説明1
- 詳細な説明2
co-authored-by: Claude sonnet <claude-ai@example.com>
```
のようになります

# コミットの確認

コミットが正しく作成されたことを確認するために、`git log -1` コマンドを実行して最新のコミット情報を表示してください。
その結果をもとに、コミットメッセージが正しく反映されていることを確認してください。

===end git-commit
```

**特徴**: `===section` 構文で git-analyze, git-add, git-commit の内容を直接埋め込み → **Skillツールが発生しない**

---

## 比較まとめ

| スキル | 形式 | Skillツール発生 | 呼び出し回数 |
|--------|------|-----------------|-------------|
| git-a | ネスト | **あり** | 3回（analyze, add, commit） |
| git-commit-flow | 展開 | **なし** | 0回 |
