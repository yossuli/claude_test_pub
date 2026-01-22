# 基本スキル定義

## スキル関係図

```mermaid
graph TD
    subgraph nested_short [ネスト形式 - 短縮名]
        ab[ab] --> a[a]
        ab --> b[b]
    end

    subgraph nested_full [ネスト形式 - フルネーム]
        cd[cd] --> c[c]
        cd --> d[d]
    end

    subgraph expanded [展開形式]
        ef[ef]
        ef -.-> |"===section"| e_content["e の内容"]
        ef -.-> |"===section"| f_content["f の内容"]
    end

    subgraph atomic [アトミックスキル]
        a
        b
        c
        d
        e[e]
        f[f]
    end
```

---

## アトミックスキル（単体で動作）

### a/SKILL.md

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
```
a: <現在の時刻>
```
を追加してください
```

### b/SKILL.md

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
```
b: <現在の時刻>
```
を追加してください
```

### c/SKILL.md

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
```
c: <現在の時刻>
```
を追加してください
```

### d/SKILL.md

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
```
b: <現在の時刻>
```
を追加してください
```

> [!warning] 査読時の注記（2026-01-22）
>
> このスキル定義には以下の不整合があります：
> - `name: example-skill-b` → 正しくは `name: example-skill-d` であるべき
> - `b: <現在の時刻>` → 正しくは `d: <現在の時刻>` であるべき（スキルdなので）
>
> これはコピペミスと思われますが、実際の検証データには影響しません（実行結果としてファイルにb:が追加されるだけ）。

### e/SKILL.md

```markdown
---
name: example-skill-e
description: e
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-e

`./test`に
```
e: <現在の時刻>
```
を追加してください
```

### f/SKILL.md

```markdown
---
name: example-skill-f
description: f
allowed-tools: Read, Grep, Glob, Update
model: claude-sonnet-4-5-20250929
context: standard
---

# example-skill-f

`./test`に
```
f: <現在の時刻>
```
を追加してください
```

---

## ネスト形式（他スキルを呼び出す）

### ab/SKILL.md（短縮名で呼び出し）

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

**特徴**: `a` と `b` を短縮名で呼び出し → Skillツールが発生

### cd/SKILL.md（フルネームで呼び出し）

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

**特徴**: `example-skill-c` と `example-skill-d` をフルネームで呼び出し → Skillツールが発生

---

## 展開形式（内容を直接埋め込み）

### ef/SKILL.md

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
```
e: <現在の時刻>
```
を追加してください

===end example-skill-e

===example-skill-f

`./test`に
```
f: <現在の時刻>
```
を追加してください

===end example-skill-f
```

**特徴**: `===section` 構文で e と f の内容を直接埋め込み → **Skillツールが発生しない**

---

## 比較まとめ

| スキル | 形式 | 呼び出し方法 | Skillツール発生 |
|--------|------|-------------|-----------------|
| ab | ネスト | 短縮名（a, b） | あり |
| cd | ネスト | フルネーム（example-skill-c, example-skill-d） | あり |
| ef | 展開 | ===section で内容埋め込み | **なし** |
