# Direct実行検証（3_direct）

## 1. トークン集計サマリー

### 1.1 direct_first（キャッシュなし / 初回実行）

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_first_*`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
3_direct_first_type-to-interface             |    14.7s |   1    |    80,874 |     43,677 |       5
3_direct_first_early-return                  |    12.0s |   1    |    29,841 |     43,677 |       3
3_direct_first_line-comment                  |    15.2s |   1    |    51,700 |     72,795 |       5
3_direct_first_template-literal              |    15.5s |   1    |    51,845 |     72,795 |       5
3_direct_first_optional-chain                |    19.9s |   1    |    63,005 |     87,354 |       6
3_direct_first_default-param                 |    14.9s |   1    |    51,813 |     72,795 |       5
3_direct_first_reduce-refactor               |    13.9s |   1    |    51,761 |     72,795 |       5
3_direct_first_add-export                    |    15.0s |   1    |    51,612 |     72,795 |      17
```

**平均**: TIME 15.1s, IN(New) 54,056, CACHE 67,335

### 1.2 direct_cached（キャッシュあり / 2回目以降）

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_cached_*`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
3_direct_cached_type-to-interface            |    15.3s |   3    |     9,234 |    115,305 |      12
3_direct_cached_early-return                 |    12.5s |   3    |     2,579 |     70,941 |       3
3_direct_cached_line-comment                 |    15.8s |   3    |     4,154 |    120,359 |       5
3_direct_cached_template-literal             |    15.2s |   3    |     4,763 |    128,426 |       5
3_direct_cached_optional-chain               |    17.0s |   3    |     3,538 |    121,217 |       5
3_direct_cached_default-param                |    15.5s |   3    |     4,206 |    120,360 |       6
3_direct_cached_reduce-refactor              |    17.9s |   3    |     4,375 |    128,931 |      13
3_direct_cached_add-export                   |    13.8s |   3    |     4,215 |    120,334 |       8
```

**平均**: TIME 15.4s, IN(New) 4,633, CACHE 115,734

---

## 2. セッション詳細（-d 2）

### direct_first

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_first_* -d 2`

| タスク | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT | プロンプト |
|--------|-------------|------|-------|---------|-------|-----|----------|
| type-to-interface | 0be4cb1e-a84b-45d5-8636-f9937cd5d501 | 14.7s | 5 | 80,874 | 43,677 | 5 | sample_refactor.ts の OrderType を interface に変換して |
| early-return | e51b0f76-4626-480c-9a2b-794a11e736d4 | 12.0s | 3 | 29,841 | 43,677 | 3 | sample_refactor.ts の validateOrder を早期リターンにリファクタリングして |
| line-comment | e7a6dd7e-4635-4961-b882-247d00cd7402 | 15.2s | 5 | 51,700 | 72,795 | 5 | sample_refactor.ts の15行目の末尾に説明コメントを追加して |
| template-literal | 1b841534-f282-4cde-9039-c8abf2096313 | 15.5s | 5 | 51,845 | 72,795 | 5 | sample_refactor.ts の buildLabel の文字列連結をテンプレートリテラルに変換して |
| optional-chain | 021685fa-ded1-4212-88f3-71ed3d80534e | 19.9s | 6 | 63,005 | 87,354 | 6 | sample_refactor.ts の getNestedValue のnullチェックをオプショナルチェーンに変換して |
| default-param | d751952f-add6-4390-a7a1-c607ff688d8c | 14.9s | 5 | 51,813 | 72,795 | 5 | sample_refactor.ts の greet に引数のデフォルト値を追加して |
| reduce-refactor | 89cc2ebd-6f65-466c-863b-6bb67b6a02c1 | 13.9s | 5 | 51,761 | 72,795 | 5 | sample_refactor.ts の calculateTotal を reduce を使って書き換えて |
| add-export | b8d4fa8d-a28e-4da7-a729-224dd3874e12 | 15.0s | 5 | 51,612 | 72,795 | 17 | sample_refactor.ts の Helper クラスを export して |

### direct_cached

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_cached_* -d 2`

#### type-to-interface (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 9a39c28d-fc54-4ce2-9fba-1aa79d36bdc7 | 14.8s | 5 | 21,935 | 102,600 | 19 |
| 2 | b4e66d30-a36e-407a-a520-85e8bb8aef62 | 16.8s | 5 | 2,914 | 121,657 | 5 |
| 3 | 634954fb-3f5c-4703-8ebe-c776bf215b0f | 14.4s | 5 | 2,853 | 121,657 | 12 |

#### early-return (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | cf7942d4-a7f9-4347-a44b-6aa84b9840b5 | 11.2s | 3 | 5,264 | 68,260 | 3 |
| 2 | 9b648222-3798-4f2c-8b93-c90fe7106bd4 | 14.7s | 3 | 1,236 | 72,282 | 3 |
| 3 | 60e70a6d-888b-42b1-8aff-0934b93d7882 | 11.7s | 3 | 1,238 | 72,282 | 3 |

#### line-comment (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | e3f56b51-ecb0-4d30-88a0-ed0f103b6f2f | 13.6s | 5 | 6,763 | 117,668 | 5 |
| 2 | 2c31b3c1-36d0-4e6f-b203-7b5f0af59fe3 | 17.7s | 5 | 2,811 | 121,710 | 5 |
| 3 | 1ad8d1b6-08ed-45e4-b60d-ab4506a07403 | 16.0s | 5 | 2,888 | 121,700 | 5 |

#### template-literal (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | ef5e09a5-3e7d-4ed9-a785-26f9ac668c95 | 14.5s | 5 | 6,910 | 117,697 | 5 |
| 2 | b3c3cb79-e815-4c44-936c-ba852cd3cb2d | 14.1s | 5 | 2,925 | 121,739 | 5 |
| 3 | c2c0be31-2260-4229-9bbf-333c5b7a592a | 17.0s | 6 | 4,454 | 145,841 | 6 |

#### optional-chain (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 98b0a23d-b34d-47bd-85b1-c0b30492de6b | 16.2s | 5 | 7,011 | 117,699 | 5 |
| 2 | 0e10eb67-5f4b-4bb9-a22b-3a29964fc308 | 17.0s | 5 | 3,012 | 121,743 | 5 |
| 3 | c490ed0b-90f0-4cd0-a433-a0ab64b2c158 | 17.7s | 5 | 592 | 124,209 | 5 |

#### default-param (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 872ad8a1-54e5-47e3-8c3a-16884cc3e653 | 15.7s | 5 | 6,777 | 117,680 | 7 |
| 2 | 6e05ffc2-a935-4016-b0c7-68003ef2375b | 13.9s | 5 | 2,895 | 121,695 | 5 |
| 3 | a6d5f8f7-0599-4f3b-bc3c-784e40f98bd2 | 16.8s | 5 | 2,945 | 121,705 | 5 |

#### reduce-refactor (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 0a467da8-9a28-4960-a4c7-e1992e710495 | 15.0s | 5 | 6,949 | 117,663 | 5 |
| 2 | 67122b1c-ea7a-486e-b08a-711b2aaade4c | 21.5s | 6 | 3,220 | 147,459 | 29 |
| 3 | 4f3e1484-3dfc-4855-aa2b-395dcc2ad0ef | 17.3s | 5 | 2,956 | 121,672 | 5 |

#### add-export (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 89cbbe35-8441-486c-9c2f-a9f2585a0d51 | 14.0s | 5 | 6,942 | 117,673 | 13 |
| 2 | cd129255-b0b7-43b6-ae00-52a1fe4979ca | 13.4s | 5 | 2,910 | 121,658 | 5 |
| 3 | 5a526292-1e9e-4b2a-9f74-b4b452ab5192 | 14.2s | 5 | 2,793 | 121,670 | 5 |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_direct_first_*`

### direct_first 典型パターン

| タスク | パターン | Calls |
|--------|----------|-------|
| type-to-interface | Read → Edit | 2 |
| early-return | Read | 1 |
| line-comment | Read → Edit | 2 |
| template-literal | Read → Edit | 2 |
| optional-chain | Read → Edit → Edit | 3 |
| default-param | Read → Edit | 2 |
| reduce-refactor | Read → Edit | 2 |
| add-export | Read → Edit | 2 |

**典型的なフロー**: Read（ファイル読み込み）→ Edit（編集）の2ステップが多い

---

## 4. 備考

- **direct_first**: `DISABLE_PROMPT_CACHING=1` 環境変数でキャッシュを無効化して実行
- **direct_cached**: キャッシュ有効で実行
- **成功率**: 32/32 (100%)
- **キャッシュ削減効果**: IN(New) が 54,056 → 4,633（約12倍削減）
