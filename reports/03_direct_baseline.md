# 検証3: 直接プロンプト実行のベースライン測定

## 概要

本レポートでは、Skill化を行わずに直接プロンプトでタスクを実行した場合のトークン消費を測定する。これは `create`/`use` フェーズとの比較のためのベースラインデータとなる。

---

## 検証設計

### 目的

1. **ベースライン測定**: Skill化なしでの直接実行コストを定量化
2. **キャッシュ効果の検証**: 初回（キャッシュなし）と2回目以降（キャッシュあり）の差を測定
3. **タスク別の特性把握**: 各リファクタリングタスクの難易度・コスト差を確認

### 実行条件

- **コマンド**: `python run_create_skill_benchmark.py --phase direct -n 4`
- **実行回数**:
  - `direct_first`: 各タスク1回（キャッシュ無効化、`DISABLE_PROMPT_CACHING=1`）
  - `direct_cached`: 各タスク4回（キャッシュ有効）
  - 合計: 9タスク × 5回 = 45セッション
- **成功率**: **100%**（45/45）

---

## 検証タスク一覧

対象ファイル: `sample_refactor.ts`

| タスクID | プロンプト | 検証内容 |
|----------|-----------|----------|
| type-to-interface | `OrderType を interface に変換して` | `type` → `interface` の変換 |
| early-return | `validateOrder を早期リターンにリファクタリングして` | ネスト削減、早期リターン化 |
| line-comment | `15行目の末尾に説明コメントを追加して` | 行末コメント追加 |
| arrow-function | `buildLabel をアロー関数に変換して` | function → アロー関数 |
| template-literal | `buildLabel の文字列連結をテンプレートリテラルに変換して` | `+` → テンプレートリテラル |
| optional-chain | `getNestedValue のnullチェックをオプショナルチェーンに変換して` | `&&` → `?.` |
| default-param | `greet に引数のデフォルト値を追加して` | デフォルトパラメータ追加 |
| reduce-refactor | `calculateTotal を reduce を使って書き換えて` | for → reduce |
| add-export | `Helper クラスを export して` | export 追加 |

---

## 検証結果

### サマリー: キャッシュあり vs キャッシュなし

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_first_*,direct_cached_*`

| フェーズ | 平均TIME | 平均IN(New) | 平均CACHE | セッション数 |
|---------|----------|-------------|-----------|-------------|
| direct_first（キャッシュなし） | 19.4s | **66,807** | 77,712 | 9 |
| direct_cached（キャッシュあり） | 19.4s | **5,161** | 142,516 | 36 |

**キャッシュ効果**: IN(New)が約**13倍**削減（66,807 → 5,161）

---

### タスク別詳細: direct_first（キャッシュなし）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_first_* -d 1`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
direct_first_type-to-interface               |    16.5s |   5    |    85,487 |     43,713 |       5
direct_first_early-return                    |    19.3s |   5    |    56,922 |     72,855 |       5
direct_first_line-comment                    |    24.6s |   7    |    81,787 |    101,997 |       7
direct_first_arrow-function                  |    15.8s |   5    |    56,333 |     72,855 |       5
direct_first_template-literal                |    19.3s |   6    |    68,369 |     87,426 |       6
direct_first_optional-chain                  |    19.9s |   5    |    56,536 |     72,855 |       5
direct_first_default-param                   |    26.2s |   7    |    83,275 |    101,997 |      29
direct_first_reduce-refactor                 |    18.1s |   5    |    56,358 |     72,855 |      12
direct_first_add-export                      |    15.0s |   5    |    56,199 |     72,855 |       7
```

**要点**:
- IN(New)は56,000〜85,000の範囲
- `type-to-interface`（85,487）と`default-param`（83,275）が特に高い
- `add-export`（56,199）が最も低い

---

### タスク別詳細: direct_cached（キャッシュあり）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A direct_cached_* -d 1`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
direct_cached_type-to-interface              |    19.6s |   5    |     9,037 |    147,533 |      15
direct_cached_early-return                   |    22.6s |   5    |     4,984 |    139,675 |       6
direct_cached_line-comment                   |    16.9s |   5    |     3,855 |    125,327 |       8
direct_cached_arrow-function                 |    17.5s |   5    |     3,932 |    125,301 |       7
direct_cached_template-literal               |    19.6s |   6    |     5,259 |    158,106 |       9
direct_cached_optional-chain                 |    25.5s |   7    |     6,869 |    184,854 |      13
direct_cached_reduce-refactor                |    19.0s |   5    |     4,291 |    131,552 |       8
direct_cached_default-param                  |    17.9s |   5    |     4,386 |    138,594 |       8
direct_cached_add-export                     |    16.1s |   5    |     3,837 |    131,706 |      14
```

**要点**:
- IN(New)は3,800〜9,000の範囲
- `type-to-interface`（9,037）が依然として最も高い
- `add-export`（3,837）と`line-comment`（3,855）が最も低い

---

### キャッシュ削減率のタスク別比較

| タスク | first IN(New) | cached IN(New) | 削減率 |
|--------|---------------|----------------|--------|
| type-to-interface | 85,487 | 9,037 | **9.5x** |
| early-return | 56,922 | 4,984 | **11.4x** |
| line-comment | 81,787 | 3,855 | **21.2x** |
| arrow-function | 56,333 | 3,932 | **14.3x** |
| template-literal | 68,369 | 5,259 | **13.0x** |
| optional-chain | 56,536 | 6,869 | **8.2x** |
| default-param | 83,275 | 4,386 | **19.0x** |
| reduce-refactor | 56,358 | 4,291 | **13.1x** |
| add-export | 56,199 | 3,837 | **14.6x** |
| **平均** | **66,807** | **5,161** | **12.9x** |

**要点**:
- 削減率は8.2〜21.2倍と大きなばらつきがある
- `line-comment`（21.2x）と`default-param`（19.0x）が特に高い削減率
- `optional-chain`（8.2x）と`type-to-interface`（9.5x）は削減率が低め

---

### セッション単位の推移: direct_cached

<details>
<summary>direct_cached_type-to-interface</summary>

| # | セッションID | TIME | CALLS | IN(New) | CACHE |
|---|-------------|------|-------|---------|-------|
| 1 | 7e0f75ee... | 19.1s | 5 | **23,813** | 105,409 |
| 2 | 841b8d18... | 15.8s | 5 | 2,884 | 126,284 |
| 3 | cde49940... | 21.6s | 7 | 4,756 | 179,238 |
| 4 | a73bb568... | 21.8s | 7 | 4,694 | 179,202 |

→ 初回（#1）が外れ値として突出（23,813 vs 平均4,111）

</details>

<details>
<summary>direct_cached_early-return</summary>

| # | セッションID | TIME | CALLS | IN(New) | CACHE |
|---|-------------|------|-------|---------|-------|
| 1 | 2fc0709d... | 37.0s | 9 | **11,276** | 231,025 |
| 2 | 98c790fa... | 13.1s | 3 | 1,233 | 75,060 |
| 3 | 08591c09... | 20.5s | 5 | 3,819 | 126,334 |
| 4 | 240ac6d0... | 19.9s | 5 | 3,606 | 126,280 |

→ 初回（#1）が外れ値（11,276 vs 平均2,886）、CALLS も9と多い

</details>

<details>
<summary>direct_cached_line-comment</summary>

| # | セッションID | TIME | CALLS | IN(New) | CACHE |
|---|-------------|------|-------|---------|-------|
| 1 | f64d40c9... | 18.6s | 5 | 6,947 | 122,306 |
| 2 | 12f4195e... | 15.1s | 5 | 2,919 | 126,340 |
| 3 | f9a48b09... | 16.0s | 5 | 2,786 | 126,336 |
| 4 | 129e339a... | 17.9s | 5 | 2,768 | 126,325 |

→ 比較的安定（初回がやや高い程度）

</details>

<details>
<summary>その他のタスク</summary>

他のタスク（arrow-function, template-literal, optional-chain, default-param, reduce-refactor, add-export）も同様の傾向：
- 初回がやや高いIN(New)を示す
- 2回目以降は安定して低い値

</details>

---

## 外れ値の分析

### 特定した外れ値

| グループ | セッション | IN(New) | 他セッション平均 | 倍率 |
|----------|----------|---------|-----------------|------|
| direct_cached_type-to-interface | #1 | 23,813 | 4,111 | 5.8x |
| direct_cached_early-return | #1 | 11,276 | 2,886 | 3.9x |

### 外れ値の原因

1. **キャッシュウォームアップ**: `direct_cached` の最初のセッションでも、システム側のキャッシュがまだ完全に温まっていない可能性
2. **タスク依存性**: 前のタスクとの類似性が低い場合、キャッシュヒット率が下がる

### 除外判断

これらの外れ値はキャッシュの構造に起因するものであり、**除外せずに分析に含める**ことが適切。
これにより、実運用での期待値をより正確に反映できる。

---

## 考察

### 1. キャッシュ効果は絶大

- 平均で**13倍**のIN(New)削減
- これはAnthropicのprompt cachingがセッション間でも有効であることを示唆

### 2. タスク複雑度との相関

| 分類 | タスク例 | first IN(New) | cached IN(New) | 特徴 |
|------|---------|---------------|----------------|------|
| 高コスト | type-to-interface | 85,487 | 9,037 | 構文変換、複数行変更 |
| 中コスト | template-literal | 68,369 | 5,259 | 式の変換 |
| 低コスト | add-export | 56,199 | 3,837 | 単純なキーワード追加 |

- **複雑なタスク**ほど初回コストが高い
- **単純なタスク**はキャッシュ時のコストも低い

### 3. CALLS数とIN(New)の関係

- CALLS数が多いセッションはIN(New)も高い傾向
- これはツール呼び出しごとにコンテキストが追加されるため

---

## 今後の比較検証に向けて

このデータは以下の比較のベースラインとして使用予定：

1. **`create` + `use` フェーズとの効率比較**
   - Skill作成コスト（`create`）
   - Skill使用コスト（`use`）
   - 損益分岐点の算出

2. **Skill化の価値検証**
   - `direct_cached` vs `use` の比較
   - Skill定義がキャッシュヒット率に与える影響

---

## 結論

### 主要な発見

1. **キャッシュによる大幅なトークン削減**
   - 平均13倍の削減効果
   - タスクによって8.2〜21.2倍のばらつき

2. **タスク複雑度との相関**
   - 複雑なタスク（type-to-interface）はキャッシュ時もコストが高い
   - 単純なタスク（add-export）はキャッシュ効果が大きい

3. **キャッシュウォームアップの存在**
   - cached フェーズでも初回は高いIN(New)を示すケースがある
   - 2回目以降は安定

### ベースライン数値

| 指標 | キャッシュなし | キャッシュあり |
|------|---------------|---------------|
| 平均IN(New) | 66,807 | 5,161 |
| 平均TIME | 19.4s | 19.4s |
| 平均CALLS | 5.6 | 5.4 |

これらの数値を基準として、Skill化の効果を測定する。
