# JSDocスキル定義

## スキル比較

| スキル | 詳細度 | 指示内容 |
|--------|--------|----------|
| jsdoc-simple | シンプル | 1行の指示のみ |
| jsdoc-detailed | 詳細 | 目的、形式、注意事項を明記 |

---

## jsdoc-simple/SKILL.md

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

**特徴**: 最小限の指示のみ。AIが自律的に判断して実装。

---

## jsdoc-detailed/SKILL.md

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

**特徴**: 詳細な手順と制約を明記。AIの探索コストを削減。

---

## 比較まとめ

| 項目 | jsdoc-simple | jsdoc-detailed |
|------|--------------|----------------|
| 指示行数 | 1行 | 15行 |
| JSDoc形式の指定 | なし | あり |
| 注意事項 | なし | あり |
| AIの自由度 | 高い | 制限あり |
| 探索コスト | 高い | 低い |
