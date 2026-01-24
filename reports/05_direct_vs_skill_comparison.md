# 検証5: Direct実行 vs /create-skill 実行の比較

## 概要

本レポートでは、以下の2つの方式のトークン効率を比較検証する：

- **Direct実行（毎回文章で送る）**: スキルを作成せず、毎回プロンプトで直接指示を送る方式
- **Skill実行（/create-skill で自動生成して使う）**: `/create-skill` コマンドでプロンプトからスキルを自動生成し、作成されたスキルを `/{skill_name}` で呼び出す方式

---

## 検証設計

### 実行条件

- **Direct実行**: `python run_create_skill_benchmark.py --phase direct -n 3`
  - `direct_first`: 各タスク1回（キャッシュ無効化、`DISABLE_PROMPT_CACHING=1`）
  - `direct_cached`: 各タスク3回（キャッシュ有効）
- **Skill実行**: `python run_create_skill_benchmark.py --phase skill -n 3`
  - `create`: 各タスク1回（キャッシュ無効化、SKILL.md 生成）
  - `use`: 各タスク3回（キャッシュ有効）

### 対象タスク（7タスク）

| タスクID | プロンプト |
|----------|-----------|
| type-to-interface | `OrderType を interface に変換して` |
| early-return | `validateOrder を早期リターンにリファクタリングして` |
| line-comment | `15行目の末尾に説明コメントを追加して` |
| template-literal | `buildLabel の文字列連結をテンプレートリテラルに変換して` |
| optional-chain | `getNestedValue のnullチェックをオプショナルチェーンに変換して` |
| default-param | `greet に引数のデフォルト値を追加して` |
| reduce-refactor | `calculateTotal を reduce を使って書き換えて` |
| add-export | `Helper クラスを export して` |

### 除外タスク

- **arrow-function**: `3_create_arrow-function` が失敗（セッションID: `f8e7b665-545e-4d00-a47f-216c3a2b361d`）のため除外

---

## 検証結果

### Direct実行（毎回文章で送る）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_* -d -F`

| タスク | 平均TIME | セッション数 | 平均IN(New) | 平均CACHE |
|--------|---------|-------------|------------|-----------|
| type-to-interface | 15.2s | 4 | 27,144 | 97,398 |
| early-return | 12.4s | 4 | 9,395 | 64,125 |
| line-comment | 15.6s | 4 | 16,040 | 108,468 |
| template-literal | 15.3s | 4 | 16,534 | 114,518 |
| optional-chain | 17.7s | 4 | 18,405 | 112,751 |
| default-param | 15.3s | 4 | 16,108 | 108,469 |
| reduce-refactor | 16.9s | 4 | 16,222 | 114,897 |
| add-export | 14.1s | 4 | 16,064 | 108,449 |
| **平均** | **15.3s** | **4** | **16,989** | **103,634** |

### Skill実行（/create-skill で自動生成して使う）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_skill_* -d -F`

| タスク | 平均TIME | セッション数 | 平均IN(New) | 平均CACHE |
|--------|---------|-------------|------------|-----------|
| type-to-interface | 17.9s | 4 | 37,866 | 111,870 |
| early-return | 22.5s | 4 | 30,384 | 127,085 |
| line-comment | 27.4s | 4 | 45,583 | 222,392 |
| template-literal | 17.9s | 4 | 24,286 | 119,851 |
| optional-chain | 21.3s | 4 | 25,260 | 126,250 |
| default-param | 16.6s | 4 | 24,592 | 119,760 |
| reduce-refactor | 20.1s | 4 | 24,881 | 126,297 |
| add-export | 17.4s | 4 | 28,000 | 123,289 |
| **平均** | **20.1s** | **4** | **30,106** | **134,599** |

---

### フェーズ別詳細: create（スキル作成）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_create_* -d -F`

| タスク | TIME | CALLS | IN(New) | CACHE |
|--------|------|-------|---------|-------|
| type-to-interface | 24.5s | 8 | 121,618 | 87,354 |
| early-return | 32.5s | 9 | 107,642 | 131,031 |
| line-comment | 36.0s | 13 | **163,549** | 189,267 |
| template-literal | 21.5s | 7 | 83,531 | 101,913 |
| optional-chain | 23.0s | 7 | 85,550 | 101,913 |
| default-param | 21.6s | 7 | 85,049 | 101,913 |
| reduce-refactor | 23.1s | 7 | 85,735 | 101,913 |
| add-export | 27.0s | 8 | 98,936 | 116,472 |
| **平均** | **26.2s** | **8.3** | **103,951** | **116,472** |

**要点**:
- create フェーズは非常に高コスト（83,531〜163,549 IN(New)）
- キャッシュ無効化状態（`DISABLE_PROMPT_CACHING=1`）で測定
- SKILL.md ファイル生成処理のオーバーヘッドを含む

### フェーズ別詳細: use（スキル使用）

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_use_* -d -F`

| タスク | 平均TIME | セッション数 | 平均IN(New) | 平均CACHE |
|--------|---------|-------------|------------|-----------|
| type-to-interface | 15.7s | 3 | 9,948 | 120,042 |
| early-return | 19.2s | 3 | 4,632 | 125,770 |
| line-comment | 24.5s | 3 | 6,261 | 233,434 |
| template-literal | 16.7s | 3 | 4,538 | 125,831 |
| optional-chain | 20.8s | 3 | 5,163 | 134,363 |
| default-param | 14.9s | 3 | 4,439 | 125,709 |
| reduce-refactor | 19.1s | 3 | 4,597 | 134,425 |
| add-export | 14.2s | 3 | 4,355 | 125,562 |
| **平均** | **18.1s** | **3** | **5,492** | **140,642** |

---

### 比較: direct_cached vs use

**情報ソース**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_cached_*,3_use_* -d -F`

| タスク | direct_cached IN(New) | use IN(New) | 差 | 効率的な方 |
|--------|----------------------|-------------|-----|-----------|
| type-to-interface | 9,234 | 9,948 | -714 | direct_cached |
| early-return | 2,579 | 4,632 | -2,053 | direct_cached |
| line-comment | 4,154 | 6,261 | -2,107 | direct_cached |
| template-literal | 4,763 | 4,538 | **+225** | **use** |
| optional-chain | 3,538 | 5,163 | -1,625 | direct_cached |
| default-param | 4,206 | 4,439 | -233 | direct_cached |
| reduce-refactor | 4,375 | 4,597 | -222 | direct_cached |
| add-export | 4,215 | 4,355 | -140 | direct_cached |
| **平均** | **4,633** | **5,492** | **-859** | **direct_cached** |

**要点**:
- 8タスク中7タスクで `direct_cached` の方が効率的
- 唯一 `template-literal` のみ `use` が効率的（225トークン差）
- 平均で `use` は `direct_cached` より **859トークン多い**（18.5%増）

---

## 損益分岐点の算出

### 計算方法

損益分岐点 = create コスト / (direct_cached - use) の差分

ただし、今回の検証では **use が direct_cached より高コスト** であるため、損益分岐点は存在しない（回収不可能）。

| タスク | create コスト | direct_cached | use | 差 | 損益分岐点 |
|--------|-------------|---------------|-----|-----|-----------|
| type-to-interface | 121,618 | 9,234 | 9,948 | -714 | **回収不可** |
| early-return | 107,642 | 2,579 | 4,632 | -2,053 | **回収不可** |
| line-comment | 163,549 | 4,154 | 6,261 | -2,107 | **回収不可** |
| template-literal | 83,531 | 4,763 | 4,538 | +225 | **371回** |
| optional-chain | 85,550 | 3,538 | 5,163 | -1,625 | **回収不可** |
| default-param | 85,049 | 4,206 | 4,439 | -233 | **回収不可** |
| reduce-refactor | 85,735 | 4,375 | 4,597 | -222 | **回収不可** |
| add-export | 98,936 | 4,215 | 4,355 | -140 | **回収不可** |

**要点**:
- 唯一 `template-literal` のみ損益分岐点が存在（371回使用で元が取れる）
- 他の7タスクは use の方がコストが高いため、回収不可能

---

## 考察

### 1. /create-skill の初期コストは非常に大きい

- create フェーズの平均IN(New): **103,951**
- direct_first の平均IN(New): **54,056**
- 差: **+49,895**（約1.9倍）

`/create-skill` は単にタスクを実行するだけでなく、SKILL.md ファイルを生成する処理が追加されるため、大幅なオーバーヘッドが発生する。

### 2. use フェーズは direct_cached より効率が悪い

今回の検証では、use フェーズは direct_cached より平均 **18.5%** コストが高かった。

**考えられる原因**:
- `/create-skill` で自動生成されたスキルの定義が最適化されていない
- スキル呼び出し時のオーバーヘッド（スキルファイルの読み込み等）
- 検証回数が少なく（3回）、キャッシュが十分に温まっていない可能性

### 3. 長期的な傾向の可能性

過去の検証（[a-claude-code-skill-cached-token-analysis.md](../articles/a-claude-code-skill-cached-token-analysis.md)）では、繰り返し回数が増えるとスキル使用の方が安定して効率的になる傾向が観測された：

| # | Skill使用 IN(New) | 直接入力 IN(New) | 差 |
|---|-------------------|------------------|-----|
| 平均（20回） | 3,444 | 4,208 | **-764** |

この検証では、直接入力に外れ値（#12: 6,202、#15: 5,915、#16: **16,734**）が発生しやすく、スキル使用の方がばらつきが小さく安定していた。

**今回の検証との違い**:
- 今回: `/create-skill` で自動生成したスキルを使用
- 過去: 手動で定義したスキルを使用

手動で最適化されたスキル定義と、`/create-skill` で自動生成されたスキル定義では効率が異なる可能性がある。

### 4. /create-skill の価値

今回の検証結果からは、`/create-skill` でスキルを自動生成するメリットは限定的：

| 観点 | 評価 |
|------|------|
| 短期的な効率 | ❌ Direct実行の方が効率的 |
| 損益分岐点 | ❌ ほとんどのタスクで回収不可能 |
| 長期的な安定性 | ⚠️ 検証不十分（数回のみ） |
| スキル作成の手間 | ✅ 自動生成により軽減 |

---

## 結論

### 主要な発見

1. **`/create-skill` の初期コストは非常に大きい**
   - 平均 103,951 IN(New)（direct_first の約1.9倍）
   - SKILL.md 生成処理のオーバーヘッドを含む

2. **use フェーズは direct_cached より効率が悪い**
   - 8タスク中7タスクで direct_cached の方が効率的
   - 平均で use は direct_cached より 18.5% コストが高い

3. **損益分岐点はほとんど存在しない**
   - 唯一 `template-literal` のみ 371回使用で元が取れる
   - 他の7タスクは回収不可能

4. **長期的には逆転の可能性あり**
   - 過去の検証では繰り返し回数が増えるとスキル使用の方が安定
   - 直接入力は外れ値が発生しやすい傾向
   - 今回の検証回数（3〜4回）では十分な検証ができていない

### 推奨事項

| 状況 | 推奨アプローチ |
|------|----------------|
| 単発〜数回のタスク | Direct実行（毎回文章で送る） |
| 繰り返し実行（〜100回程度） | Direct実行 |
| 繰り返し実行（数百回以上） | 手動でスキルを定義して使用 |
| スキル作成の手間を省きたい | `/create-skill` を使用（効率は劣る） |

### 今後の検証事項

1. **検証回数の増加**: 数十回〜百回単位での比較
2. **手動定義スキルとの比較**: `/create-skill` 自動生成 vs 手動定義
3. **外れ値の発生頻度**: 長期的な安定性の検証

---

## Raw Data

詳細なセッションデータは以下を参照：

- [3_direct.md](raw_data/benchmark_data/3_direct.md) - Direct実行（direct_first + direct_cached）
- [3_skill.md](raw_data/benchmark_data/3_skill.md) - Skill実行（create + use）
