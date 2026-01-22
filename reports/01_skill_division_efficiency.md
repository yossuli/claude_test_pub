# 検証1: /commandsを使う場合と使わない場合の比較

## 概要

本レポートでは、`/command`形式でスキルを呼び出す場合と、プロンプトで直接指示する場合のトークン効率を比較検証する。

---

## 試行の詳細

### 基礎検証

#### expanded_in_skills (ef)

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

#### inline_skills (gh)

**呼び出し方法**: プロンプトで直接指示（スキルなし）

**実際のプロンプト**:

```
./test`に
\`\`\`
g: <現在の時刻>
h: <現在の時刻>
\`\`\`
を追加してください
```

---

### JSDoc検証

#### jsdoc_inline

**呼び出し方法**: プロンプトで直接指示（スキルなし）

**実際のプロンプト**:

```
./sample_functions.ts の processOrder にJSDocを追加してください
```

#### jsdoc_simple

**呼び出し方法**: `/jsdoc-simple ./sample_functions.ts の processOrder`

**スキルファイル** (`.claude/skills/jsdoc-simple/SKILL.md`):

```markdown
---
name: jsdoc-simple
description: 指定された関数にJSDocを追加
allowed-tools: Read, Write, StrReplace
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# jsdoc-simple

指定されたファイルの指定された関数にJSDocコメントを追加してください。
```

#### jsdoc_detailed

**呼び出し方法**: `/jsdoc-detailed ./sample_functions.ts の processOrder`

**スキルファイル** (`.claude/skills/jsdoc-detailed/SKILL.md`):

```markdown
---
name: jsdoc-detailed
description: 指定された関数にJSDocを追加（詳細な実装方針付き）
allowed-tools: Read, Write, StrReplace
model: claude-sonnet-4-5-20250929
context: standard
user-invocable: true
---

# jsdoc-detailed

## 目的

指定されたファイルの指定された関数にJSDocコメントを追加する

## JSDocの形式

- @description: 関数の説明
- @param: 各引数の説明（型は推論されるため省略可）
- @returns: 戻り値の説明
- @example: 使用例（可能であれば）

## 注意事項

- 指定された関数のみを変更すること
- 他の関数やコードには手を加えないこと
- 既存のコードロジックは変更しないこと
```

---

### Git検証

#### git_commit_flow

**呼び出し方法**: `/git-commit-flow`

**スキルファイル** (`.claude/skills/git-commit-flow/SKILL.md`):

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

===end git-commit
```

#### manual_short

**呼び出し方法**: プロンプトで直接指示（スキルなし）

**実際のプロンプト**:

```
適切なファイルのみをコミットしてください
```

#### manual_detailed

**呼び出し方法**: プロンプトで直接指示（スキルなし）

**実際のプロンプト**:

```
リポジトリの状態を確認して、適切なファイルをステージングしてください。その後、適切なコミットメッセージを作成してコミットを作成してください。
```

#### inline

**呼び出し方法**: プロンプトで直接指示（スキルなし）

**実際のプロンプト**:

```
以下を全て実行してください

（git-commit-flowスキルの本文部分をそのまま使用）
```

---

## 検証対象スキルの設計意図

### 基礎検証（ef vs inline_skills/gh）

| スキル                  | 方式                   | 設計意図                           |
| ----------------------- | ---------------------- | ---------------------------------- |
| expanded_in_skills (ef) | `===section`形式で展開 | 同じ内容を1つのスキルに埋め込み    |
| inline_skills (gh)      | インライン指示         | スキルを使わずプロンプトで直接指示 |

**期待**: 展開形式（ef）はスキルコンテキストが安定しているため、キャッシュ効率が高い

### JSDoc検証

| スキル         | 方式             | 設計意図                 |
| -------------- | ---------------- | ------------------------ |
| jsdoc-detailed | 詳細な手順を記述 | 探索コスト削減           |
| jsdoc-simple   | 簡潔な指示のみ   | 追加の探索が必要な可能性 |
| jsdoc_inline   | スキルなし       | プロンプトで直接指示     |

### Git検証

| スキル          | 方式                   | 設計意図             |
| --------------- | ---------------------- | -------------------- |
| git-commit-flow | `===section`形式で展開 | 一度の読み込みで完結 |
| manual_short    | 短い手動指示           | スキルなし           |
| manual_detailed | 詳細な手動指示         | スキルなし           |
| inline          | インライン指示         | 最も簡潔な指示       |

---

## 検証結果

### 基礎検証（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills,inline_skills`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
expanded_in_skills                           |    18.1s |   20   |     3,444 |    147,119 |      21
inline_skills                                |    18.1s |   19   |     4,208 |    158,370 |      24
```

**要点**:

- IN(New): expanded(3,444) < inline(4,208) → **展開形式が18%効率的**
- CACHE: expanded(147,119) < inline(158,370) → 展開形式の方がキャッシュ利用率が高い

### 重要な発見: キャッシュ蓄積による逆転現象

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills,inline_skills -d 1`

セッション単位の推移を横並びで比較：

| #        | ef IN(New) | ef ツール呼び出し       | gh IN(New) | gh ツール呼び出し                 | 差       |
| -------- | ---------- | ----------------------- | ---------- | --------------------------------- | -------- |
| 1        | 5,232      | Read→Edit (2)           | 5,158      | Read→Bash→Edit (3)                | +74      |
| 2        | 1,571      | Read→Bash→Edit (3)      | 1,708      | Read→Bash→Edit (3)                | -137     |
| 3        | 2,314      | Read→Bash→Edit (3)      | 1,851      | Read→Edit (2)                     | +463     |
| 4        | 1,957      | Read→Bash→Edit (3)      | 1,983      | Read→Bash→Edit (3)                | -26      |
| 5        | 2,531      | Read→Bash→Edit (3)      | 2,607      | Read→Bash→Edit (3)                | -76      |
| 6        | 2,362      | Read→Bash→Edit (3)      | 2,549      | Read→Bash→Edit (3)                | -187     |
| 7        | 2,520      | Read→Bash→Edit (3)      | 2,945      | Read→Bash→Edit (3)                | -425     |
| 8        | 2,864      | Read→Bash→Edit (3)      | 3,256      | Read→Bash→Edit (3)                | -392     |
| 9        | 2,772      | Read→Bash→Edit (3)      | 3,240      | Read→Bash→Edit (3)                | -468     |
| 10       | 2,958      | Read→Bash (2)           | 3,122      | Read→Bash→Edit (3)                | -164     |
| 11       | 3,457      | Read→Bash→Edit→Bash (4) | 3,256      | Read→Bash (2)                     | +201     |
| 12       | 2,137      | Read→Bash→Edit (3)      | **6,202**  | Read→Bash→Edit→Edit→Read→Edit (6) | -4,065   |
| 13       | 2,279      | Read→Bash→Edit (3)      | 3,714      | Read→Bash→Edit (3)                | -1,435   |
| 14       | 3,881      | Read→Bash→Edit (3)      | 3,741      | Read→Bash→Edit (3)                | +140     |
| 15       | 4,452      | Read→Bash→Edit→Bash (4) | **5,915**  | Read→Bash→Edit→Bash→Edit (5)      | -1,463   |
| 16       | 3,825      | Read→Bash→Edit (3)      | **16,734** | Read→Bash→Read→Edit (4)           | -12,909  |
| 17       | 4,539      | Read→Bash→Edit→Edit (4) | 4,898      | Read→Bash→Edit→Bash (4)           | -359     |
| 18       | 8,440      | Read→Bash→Edit (3)      | 4,308      | Read→Bash→Edit (3)                | +4,132   |
| 19       | 4,299      | Read→Bash→Edit (3)      | 2,760      | Read→Bash→Edit (3)                | +1,539   |
| 20       | 4,488      | Read→Bash→Edit (3)      | -          | -                                 | -        |
| **平均** | **3,444**  | 主に3 calls             | **4,208**  | 主に3 calls                       | **-764** |

**考察**:

- 初回（#1）は両者ほぼ同等
- #2以降、efはキャッシュ効果で安定して低い値を維持
- ghは#12, #15, #16で外れ値が発生（ツール呼び出しパターンが異常）
- efも#11, #15, #17で追加のツール呼び出しがあるが、IN(New)への影響は限定的
- 全体として、efの方がばらつきが小さく安定している

**典型的なパターン**:

- **ef（/command使用）**: Read→(Bash)→Edit の2-3 calls
- **gh（インライン指示）**: Read→Bash→Edit の3 calls

**外れ値の原因（show_skill_history.pyで確認）**:

- **#12 gh (6 calls)**: Edit失敗 → リトライ → Read再読み込み → Edit
- **#15 gh (5 calls)**: Edit後にBash(tail)で確認 → 追加Edit
- **#16 gh (4 calls)**: Read(offset:80)で再読み込み → IN(New)が16,734に増加

### 基礎検証（キャッシュなし）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills_no_cache,inline_skills_no_cache`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
expanded_in_skills_no_cache                  |    24.0s |   13   |    55,795 |     94,158 |     121
inline_skills_no_cache                       |    21.3s |   13   |    51,597 |     88,553 |     132
```

**要点**:

- キャッシュなしでは、インラインの方がわずかに効率的
- これは展開形式がスキルファイルを読み込むオーバーヘッドがあるため

---

### JSDoc検証（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A jsdoc_detailed,jsdoc_simple,jsdoc_inline`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
jsdoc_detailed                               |    30.2s |   5    |     4,652 |    160,990 |      11
jsdoc_simple                                 |    33.2s |   5    |     5,640 |    231,785 |      20
jsdoc_inline                                 |    30.8s |   5    |     5,667 |    187,314 |      26
```

**要点**:

- IN(New): detailed(4,652) < simple(5,640) ≈ inline(5,667)
- **詳細スキルが最も効率的**（18%の改善）
- 各グループに外れ値（Edit複数リトライ）あり

### JSDoc検証（キャッシュなし）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A jsdoc_detailed_no_cache,jsdoc_simple_no_cache,jsdoc_inline_no_cache`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
jsdoc_inline_no_cache                        |    23.7s |   5    |    64,488 |     78,683 |       9
jsdoc_simple_no_cache                        |    17.8s |   5    |    50,115 |     72,855 |       6
jsdoc_detailed_no_cache                      |    43.0s |   5    |   124,151 |    154,453 |      18
```

**要点**:

- jsdoc_detailed_no_cacheにEdit複数リトライの外れ値が多く、平均値が大幅に上昇
- **外れ値を除くと3グループはほぼ同等**（~50,000 IN(New)）
- キャッシュなしでは詳細スキルの優位性は確認されない

---

### Git検証（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_commit_flow,git_a,manual_short,manual_detailed,inline`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
git_a (ネスト形式)                           |    45.9s |   5    |    12,931 |    414,609 |      33
git_commit_flow (展開形式)                   |    37.8s |   5    |     7,411 |    306,332 |      56
manual_short                                 |    32.4s |   5    |     7,125 |    295,604 |      41
manual_detailed                              |    36.8s |   5    |     7,706 |    327,018 |      75
inline                                       |    68.2s |   5    |    10,981 |    458,145 |     112
```

#### セッション別ツール呼び出しパターン

**情報ソース**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_commit_flow,git_a,manual_short,manual_detailed,inline`

| パターン        | /command | Skillコール | 典型的なツール呼び出し                                                     | Calls |
| --------------- | -------- | ----------- | -------------------------------------------------------------------------- | ----- |
| git_a           | Yes      | **あり**    | Skill(analyze)→Bash→Bash→Read→Skill(add)→Bash→Bash→Skill(commit)→Bash→Bash | 10-11 |
| git_commit_flow | Yes      | **なし**    | Bash(diff)→Bash(status)→Read→Bash(add)→Bash(status)→Bash(commit)→Bash(log) | 7-8   |
| manual_short    | No       | なし        | Bash(status)→Read→Bash(add+commit)→Bash(status)                            | 7-11  |
| manual_detailed | No       | なし        | Bash(status)→Bash(diff)→Bash(log)→Read→Bash(add+commit)→Bash(status)       | 9-10  |
| inline          | No       | なし        | Bash→Bash→Read→Bash→Bash→Bash→Bash→Bash                                    | 8-15  |

> [!note]
> `git_a` は `Total Calls: 9` のセッションも存在するため、Calls 範囲は `9-11` を含む可能性があります。

**要点**:

- **git_a（ネスト形式）**: Skillコールが発生（git-analyze, git-add, git-commit）→ IN(New) **12,931**
- **git_commit_flow（展開形式）**: `/command`使用でもSkillコールなし → IN(New) **7,411**（43%削減）
- IN(New): manual_short(7,125) ≈ git_commit_flow(7,411) < manual_detailed(7,706) << inline(10,981) << git_a(12,931)
- TIME: git_a(45.9s) > inline(68.2s) > git_commit_flow(37.8s) ≈ manual_detailed(36.8s) > manual_short(32.4s)
- **展開形式の/commandは手動指示と同程度に効率的、ネスト形式は非効率**

---

## ツール呼び出しパターン（show_skill_history.py出力）

**情報ソース**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills,inline_skills,git_commit_flow`

### expanded_in_skills（展開形式）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T18:18:57  | Read       | ~/claude_test/test
2026-01-21T18:19:01  | Edit       | ...
Total Calls: 2
```

→ **Skillコールなし**、直接作業（Read→Edit）

### inline_skills（インライン指示）

```
TIMESTAMP            | TOOL       | TARGET
2026-01-21T18:19:11  | Read       | ~/claude_test/test
2026-01-21T18:19:15  | Bash       | date '+%Y-%m-%d %H:%M:%S'
2026-01-21T18:19:19  | Edit       | ...
Total Calls: 3
```

→ **Skillコールなし**、直接作業（Read→Bash→Edit）

### git_commit_flow（構造化スキル）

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

→ **Skillコールなし**、直接Bashコマンドを実行

---

## 外れ値の分析と除外判断

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -d 1` および `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A <グループ名>`

### 典型パターン（基準）

まず、各グループの正常なセッションにおける典型的なパターンを示します。

**inline_skills の典型パターン**:

```
| TOOL | TARGET                    |
|------|---------------------------|
| Read | ~/claude_test/test        |
| Bash | date '+%Y-%m-%d %H:%M:%S' |
| Edit | (ファイル編集)            |
Total Calls: 3, IN(New): ~2,500
```

**jsdoc系の典型パターン**:

```
| TOOL | TARGET                    |
|------|---------------------------|
| Read | target.ts                 |
| Edit | (JSDoc追加)               |
Total Calls: 2, IN(New): ~4,500
```

### 外れ値との比較

| グループ                     | 典型 Calls | 典型 IN(New) | 外れ値 Calls | 外れ値 IN(New)      | 追加されたツール    |
| ---------------------------- | ---------- | ------------ | ------------ | ------------------- | ------------------- |
| inline_skills #12            | 3          | ~2,500       | **6**        | **6,202**           | +Edit, +Read, +Edit |
| inline_skills #15            | 3          | ~2,500       | **5**        | **5,915**           | +Bash(tail), +Edit  |
| inline_skills #16            | 3          | ~2,500       | **4**        | **16,734**          | +Read(offset:80)    |
| jsdoc_inline (cached) #3     | 2          | ~2,000       | **19**       | **10,537**          | +Edit×17 (リトライ) |
| jsdoc_simple (cached) #5     | 2          | ~3,000       | **18**       | **9,774**           | +Edit×16 (リトライ) |
| jsdoc_detailed (cached) #3   | 2          | ~2,100       | **15**       | **10,312**          | +Edit×13 (リトライ) |
| jsdoc_inline_no_cache #1     | 2          | ~50,000      | **9**        | **123,902**         | +Skillコール発生    |
| jsdoc_detailed_no_cache #1,4 | 2          | ~51,000      | **15-17**    | **182,128-211,806** | +Edit複数リトライ   |

### 外れ値の詳細比較

**inline_skills #12（09e2d4f2...）**:

|        | 典型パターン | 外れ値                |
| ------ | ------------ | --------------------- |
| 1      | Read         | Read                  |
| 2      | Bash(date)   | Bash(date)            |
| 3      | Edit         | Edit ← 失敗           |
| 4      | -            | **Edit** ← リトライ   |
| 5      | -            | **Read** ← 再読み込み |
| 6      | -            | **Edit** ← 3回目      |
| **計** | 3 calls      | 6 calls (+3)          |

**inline_skills #16（1f8b222d...）**:

|        | 典型パターン | 外れ値                             |
| ------ | ------------ | ---------------------------------- |
| 1      | Read         | Read                               |
| 2      | Bash(date)   | Bash(date)                         |
| 3      | -            | **Read(offset:80)** ← 追加読み込み |
| 4      | Edit         | Edit                               |
| **計** | 3 calls      | 4 calls (+1)                       |

→ Readが追加されたことでIN(New)が**16,734**に急増（通常の6.7倍）

### 除外判断

これらの外れ値はすべて**一時的なエラー処理**（Edit失敗によるリトライ、追加のファイル読み込み）に起因しており、スキル構造の特性とは無関係です。

| 判断           | 理由                                                                   |
| -------------- | ---------------------------------------------------------------------- |
| **除外推奨**   | Edit失敗やリトライはスキル設計と無関係の偶発的事象                     |
| **除外しない** | ファイルサイズ増加による再読み込みはスキル設計の影響を受ける可能性あり |

---

## 結論

### 主要な発見

1. **展開形式（`===section`）はキャッシュ効率が高い**
   - 同じスキルコンテキストを繰り返し使用するため、キャッシュヒット率が安定
   - 繰り返し実行するほど効果が顕著

2. **詳細なスキルは探索コストを削減**
   - JSDoc検証でdetailed(4,652) vs simple(5,640) → 18%の改善
   - 明確な手順があると、追加の探索が不要

3. **インライン指示はばらつきが大きい**
   - セッションごとの結果が不安定
   - 外れ値が発生しやすい

### 推奨事項

| 状況                     | 推奨アプローチ                   |
| ------------------------ | -------------------------------- |
| 同じタスクを繰り返し実行 | 展開形式（`===section`）のスキル |
| 詳細な手順が必要         | 詳細スキル（探索コスト削減）     |
| 単発のタスク             | 手動短指示でも可                 |
