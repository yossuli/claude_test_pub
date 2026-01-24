# 検証4: Skill作成と使用の効率比較

## 概要

本レポートでは、`/create-skill` でSkillを作成し、それを使用した場合のトークン消費を測定する。直接プロンプト実行（direct）との比較により、Skill化の損益分岐点を算出する。

---

## 検証設計

### 目的

1. **Skill作成コストの測定**: `/create-skill` でSkillを作成するのに必要なトークン消費
2. **Skill使用コストの測定**: 作成したSkillを呼び出す場合のトークン消費
3. **直接実行との比較**: `direct_cached` と `use` の効率差
4. **損益分岐点の算出**: 何回使用すればSkill化が元を取れるか

### 実行条件

- **コマンド**: `python run_create_skill_benchmark.py --phase skill -n 4`
- **実行回数**:
  - `create`: 各タスク1回（Skill作成、キャッシュ無効化）
  - `use`: 各タスク4回（作成したSkillを使用、キャッシュ有効）
  - 合計: 9タスク × 5回 = 45セッション
- **成功率**:
  - create: 9/9 (100%)
  - use: 35/36 (97.2%) - `use_line-comment` で1回失敗

---

## 検証結果

### サマリー: create vs use vs direct

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A create_*,use_*,direct_cached_*`

| フェーズ | 平均TIME | 平均IN(New) | 平均CACHE | セッション数 |
|---------|----------|-------------|-----------|-------------|
| create（Skill作成） | 44.6s | **105,293** | 110,092 | 9 |
| use（Skill使用） | 18.1s | **5,502** | 134,523 | 36 |
| direct_cached（直接実行） | 19.4s | **5,161** | 142,516 | 36 |

---

### create フェーズ詳細（Skill作成）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A create_* -d 1`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
create_type-to-interface                     |    44.4s |   9    |   135,674 |    101,997 |      71
create_line-comment                          |    37.2s |   8    |   131,805 |     87,426 |      44
create_optional-chain                        |    49.8s |   8    |   100,655 |    116,568 |      42
create_add-export                            |    38.1s |   8    |   100,325 |    116,568 |      44
create_template-literal                      |    53.1s |   8    |    99,122 |    116,568 |      34
create_default-param                         |    39.3s |   8    |    98,761 |    116,568 |      32
create_early-return                          |    47.9s |   8    |    97,071 |    116,568 |      34
create_arrow-function                        |    40.7s |   8    |    96,846 |    116,568 |      40
create_reduce-refactor                       |    50.6s |   7    |    87,377 |    101,997 |       7
```

**要点**:
- 平均IN(New): **105,293**（直接実行の約20倍）
- 平均TIME: **44.6s**（直接実行の約2.3倍）
- CALLS: 7-9回（Skill定義ファイルの作成を含む）

---

### use フェーズ詳細（Skill使用）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A use_* -d 1`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
use_line-comment                             |    15.8s |   3    |    10,335 |    122,657 |       6
use_type-to-interface                        |    20.5s |   4    |     8,552 |    150,315 |      32
use_default-param                            |    21.4s |   4    |     5,036 |    167,554 |      33
use_reduce-refactor                          |    19.4s |   4    |     4,706 |    131,527 |       8
use_optional-chain                           |    19.3s |   4    |     4,602 |    130,933 |      12
use_template-literal                         |    18.4s |   4    |     4,589 |    131,208 |       7
use_arrow-function                           |    15.7s |   4    |     4,252 |    128,613 |      10
use_add-export                               |    15.5s |   4    |     4,129 |    128,038 |      10
use_early-return                             |    17.0s |   4    |     3,318 |     89,866 |       5
```

**要点**:
- 平均IN(New): **5,502**（direct_cachedの5,161とほぼ同等）
- 平均TIME: **18.1s**（direct_cachedの19.4sよりやや速い）

---

### direct_cached vs use 比較（タスク別）

| タスク | direct_cached IN(New) | use IN(New) | use/direct | 評価 |
|--------|----------------------|-------------|------------|------|
| type-to-interface | 9,037 | 8,552 | **0.95x** | use有利 |
| early-return | 4,984 | 3,318 | **0.67x** | use有利 |
| line-comment | 3,855 | 10,335 | **2.68x** | direct有利 |
| arrow-function | 3,932 | 4,252 | 1.08x | ほぼ同等 |
| template-literal | 5,259 | 4,589 | **0.87x** | use有利 |
| optional-chain | 6,869 | 4,602 | **0.67x** | use有利 |
| default-param | 4,386 | 5,036 | 1.15x | ほぼ同等 |
| reduce-refactor | 4,291 | 4,706 | 1.10x | ほぼ同等 |
| add-export | 3,837 | 4,129 | 1.08x | ほぼ同等 |
| **平均** | **5,161** | **5,502** | **1.07x** | ほぼ同等 |

**要点**:
- 全体平均では **直接実行とSkill使用はほぼ同等**
- `early-return`、`optional-chain` では use が大幅に有利（0.67x）
- `line-comment` では direct が大幅に有利（2.68x）- Skillの初回使用時にキャッシュウォームアップが発生

---

## 損益分岐点の分析

### 計算モデル

```
総コスト(N回使用) = create_cost + N × use_cost
直接実行コスト(N回) = first_cost + (N-1) × cached_cost
```

### 数値代入

| 項目 | 値 |
|------|-----|
| create_cost（Skill作成） | 105,293 |
| use_cost（Skill使用/1回） | 5,502 |
| direct_first（初回/キャッシュなし） | 66,807 |
| direct_cached（2回目以降） | 5,161 |

### 損益分岐点の計算

**ケース1: キャッシュが毎回リセットされる場合（最悪ケース）**

```
Skill化: 105,293 + N × 5,502
直接実行: N × 66,807

損益分岐点: 105,293 + 5,502N = 66,807N
           105,293 = 61,305N
           N ≈ 1.7回
```

→ **約2回使用でSkill化が有利に**

**ケース2: キャッシュが常に有効な場合（最良ケース）**

```
Skill化: 105,293 + N × 5,502
直接実行: 66,807 + (N-1) × 5,161

損益分岐点: 105,293 + 5,502N = 66,807 + 5,161(N-1)
           105,293 + 5,502N = 61,646 + 5,161N
           43,647 = -341N
```

→ **キャッシュが有効な場合、Skill化のメリットはほぼない**
（use と direct_cached がほぼ同等のため）

**ケース3: 現実的なシナリオ（キャッシュが時々切れる）**

キャッシュヒット率を80%と仮定:
```
直接実行: 0.2 × 66,807 + 0.8 × 5,161 = 17,490/回
Skill化: 0.2 × 5,502 × 1.5 + 0.8 × 5,502 = 6,053/回
（初回useは1.5倍のコスト想定）

損益分岐点: 105,293 / (17,490 - 6,053) ≈ 9.2回
```

→ **約10回使用でSkill化が有利に**

---

## 作成されたSkill一覧

| タスクID | 作成されたSkill名 | 説明 |
|----------|------------------|------|
| type-to-interface | `type-to-interface` | TypeをInterfaceに変換 |
| early-return | `refactor-to-early-return` | 早期リターンへのリファクタリング |
| line-comment | `add-inline-comment` | 行末コメント追加 |
| arrow-function | `function-to-arrow` | アロー関数への変換 |
| template-literal | `string-concat-to-template` | テンプレートリテラルへの変換 |
| optional-chain | `null-check-to-optional-chain` | オプショナルチェーンへの変換 |
| default-param | `add-default-param` | デフォルトパラメータ追加 |
| reduce-refactor | `loop-to-reduce` | reduceへの書き換え |
| add-export | `export-class` | exportの追加 |

---

## 外れ値の分析

### use フェーズの外れ値

| タスク | セッション | IN(New) | 他平均 | 原因 |
|--------|----------|---------|--------|------|
| use_line-comment | #1 | 25,359 | 2,824 | キャッシュウォームアップ |
| use_type-to-interface | #1 | 25,301 | 2,969 | キャッシュウォームアップ |
| use_early-return | #1 | 9,480 | 1,264 | キャッシュウォームアップ |

**パターン**: use フェーズの初回セッションでIN(New)が高くなる傾向

### 失敗セッション

| タスク | セッション | 原因 |
|--------|----------|------|
| use_line-comment | #2 (524d2aea...) | タスク失敗 |

---

## 考察

### 1. Skill使用と直接実行はほぼ同等

- use（5,502）と direct_cached（5,161）の差は**7%**程度
- タスクによってはuseの方が効率的（early-return: 0.67x）
- タスクによってはdirectの方が効率的（line-comment: 2.68x）

### 2. Skill作成コストは高い

- create（105,293）は direct_first（66,807）の**約1.6倍**
- Skill定義ファイルの生成に追加のトークンが必要
- CALLS数も7-9回と多い

### 3. Skill化の価値はキャッシュ状況に依存

| シナリオ | Skill化の価値 |
|---------|--------------|
| キャッシュ常に有効 | **ほぼなし**（use≈direct_cached） |
| キャッシュ毎回リセット | **高い**（約2回で元が取れる） |
| 現実的なシナリオ | **中程度**（約10回で元が取れる） |

### 4. Skill化のメリット・デメリット

**メリット**:
- 再利用可能な形式で手順を保存
- チーム内での共有が容易
- プロンプトの一貫性を保証

**デメリット**:
- 初期作成コストが高い（約105,000トークン）
- トークン効率の面では直接実行と大差なし
- Skill名の管理が必要

---

## 結論

### 主要な発見

1. **Skill使用と直接実行のトークン効率はほぼ同等**
   - use: 5,502 vs direct_cached: 5,161（差は7%）

2. **Skill作成コストは高い**
   - 約105,000トークン（direct_firstの1.6倍）

3. **損益分岐点はキャッシュ状況に大きく依存**
   - キャッシュ無効時: 約2回
   - キャッシュ有効時: メリットほぼなし
   - 現実的シナリオ: 約10回

### 推奨事項

| 状況 | 推奨 |
|------|------|
| 2-3回程度の使用 | 直接実行（Skill化のコストが見合わない） |
| 10回以上の反復使用 | Skill化を検討 |
| チーム共有が必要 | Skill化（トークン効率以外のメリット） |
| キャッシュが安定している | 直接実行で十分 |

### ベースライン数値

| 指標 | create | use | direct_first | direct_cached |
|------|--------|-----|--------------|---------------|
| 平均IN(New) | 105,293 | 5,502 | 66,807 | 5,161 |
| 平均TIME | 44.6s | 18.1s | 19.4s | 19.4s |
