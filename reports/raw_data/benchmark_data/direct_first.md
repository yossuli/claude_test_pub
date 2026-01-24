# Direct実行検証（キャッシュなし / direct_first）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_first_type-to-interface,direct_first_early-return,direct_first_line-comment,direct_first_arrow-function,direct_first_template-literal,direct_first_optional-chain,direct_first_default-param,direct_first_reduce-refactor,direct_first_add-export`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
direct_first_type-to-interface               |    16.5s |   1    |    85,487 |     43,713 |       5
direct_first_early-return                    |    19.3s |   1    |    56,922 |     72,855 |       5
direct_first_line-comment                    |    24.6s |   1    |    81,787 |    101,997 |       7
direct_first_arrow-function                  |    15.8s |   1    |    56,333 |     72,855 |       5
direct_first_template-literal                |    19.3s |   1    |    68,369 |     87,426 |       6
direct_first_optional-chain                  |    19.9s |   1    |    56,536 |     72,855 |       5
direct_first_default-param                   |    26.2s |   1    |    83,275 |    101,997 |      29
direct_first_reduce-refactor                 |    18.1s |   1    |    56,358 |     72,855 |      12
direct_first_add-export                      |    15.0s |   1    |    56,199 |     72,855 |       7
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_first_* -d 1`

### direct_first_type-to-interface (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | 40c5dc23-565a-40f8-8a3e-8fcbc33a602d | 16.5s | 5     | 85,487  | 43,713 | 5   |

### direct_first_early-return (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | 3cc808b0-9e90-45d1-ba24-c527d75e2f6f | 19.3s | 5     | 56,922  | 72,855 | 5   |

### direct_first_line-comment (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | d18c8b76-a860-4f9f-a18d-a1bc4b5d0851 | 24.6s | 7     | 81,787  | 101,997 | 7   |

### direct_first_arrow-function (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | b38b01cf-63d6-4fe7-88d8-16833a31eb3c | 15.8s | 5     | 56,333  | 72,855 | 5   |

### direct_first_template-literal (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | e216bedf-8b62-4fc8-9e68-0dbfd727f990 | 19.3s | 6     | 68,369  | 87,426 | 6   |

### direct_first_optional-chain (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | 05fe9fe4-3d68-4c7a-8ab8-6fb93afff4a2 | 19.9s | 5     | 56,536  | 72,855 | 5   |

### direct_first_default-param (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 80ba2588-49f1-4ac7-b3f4-c5ce99cc79d0 | 26.2s | 7     | 83,275  | 101,997 | 29  |

### direct_first_reduce-refactor (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | 57139035-59f0-49ff-bdbc-7ab52cb4e567 | 18.1s | 5     | 56,358  | 72,855 | 12  |

### direct_first_add-export (1セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | d87218a9-93ee-4139-97fc-72774f8f7bfa | 15.0s | 5     | 56,199  | 72,855 | 7   |

---

## 3. タスク定義

対象ファイル: `sample_refactor.ts`

### type-to-interface

**プロンプト**: `sample_refactor.ts の OrderType を interface に変換して`

**検証条件**:

- 元のパターン: `^type\s+OrderType\s*=`
- 期待パターン: `^interface\s+OrderType`
- 対象行: 3

### early-return

**プロンプト**: `sample_refactor.ts の validateOrder を早期リターンにリファクタリングして`

**検証条件**:

- 関数範囲: 9-23行目
- 期待パターン: `if\s*\(\s*!`（否定条件による早期リターン）

### line-comment

**プロンプト**: `sample_refactor.ts の15行目の末尾に説明コメントを追加して`

**検証条件**:

- 対象行: 15
- 期待パターン: `//`

### arrow-function

**プロンプト**: `sample_refactor.ts の buildLabel をアロー関数に変換して`

**検証条件**:

- 元のパターン: `^function\s+buildLabel`
- 期待パターン: `^const\s+buildLabel\s*=`
- 対象行: 33

### template-literal

**プロンプト**: `sample_refactor.ts の buildLabel の文字列連結をテンプレートリテラルに変換して`

**検証条件**:

- 元のパターン: `return\s+"ID:\s*"\s*\+`
- 期待パターン: `return\s+\``
- 対象行: 34

### optional-chain

**プロンプト**: `sample_refactor.ts の getNestedValue のnullチェックをオプショナルチェーンに変換して`

**検証条件**:

- 関数範囲: 22-27行目
- 期待パターン: `\?.`

### default-param

**プロンプト**: `sample_refactor.ts の greet に引数のデフォルト値を追加して`

**検証条件**:

- 元のパターン: `^function\s+greet\s*\(name:\s*string\)`
- 期待パターン: `^function\s+greet\s*\([^)]*=`
- 対象行: 29

### reduce-refactor

**プロンプト**: `sample_refactor.ts の calculateTotal を reduce を使って書き換えて`

**検証条件**:

- 関数範囲: 37-43行目
- 期待パターン: `\.reduce\(`

### add-export

**プロンプト**: `sample_refactor.ts の Helper クラスを export して`

**検証条件**:

- 元のパターン: `^class\s+Helper\s*\{`
- 期待パターン: `^export\s+class\s+Helper`
- 対象行: 45

---

## 4. 備考

- 各タスクは `DISABLE_PROMPT_CACHING=1` 環境変数でキャッシュを無効化して実行
- 成功率: 9/9 (100%)
- これは `direct_cached` との比較のためのベースラインデータ
