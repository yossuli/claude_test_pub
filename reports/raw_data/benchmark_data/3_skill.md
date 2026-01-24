# Skill実行検証（3_skill = create + use）

## 1. トークン集計サマリー

### 1.1 create（スキル作成 / キャッシュなし）

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_create_*`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
3_create_type-to-interface                   |    24.5s |   1    |   121,618 |     87,354 |      32
3_create_early-return                        |    32.5s |   1    |   107,642 |    131,031 |      57
3_create_line-comment                        |    36.0s |   1    |   163,549 |    189,267 |      15
3_create_template-literal                    |    21.5s |   1    |    83,531 |    101,913 |       7
3_create_optional-chain                      |    23.0s |   1    |    85,550 |    101,913 |       7
3_create_default-param                       |    21.6s |   1    |    85,049 |    101,913 |      25
3_create_reduce-refactor                     |    23.1s |   1    |    85,735 |    101,913 |       9
3_create_add-export                          |    27.0s |   1    |    98,936 |    116,472 |      31
```

**平均**: TIME 26.2s, IN(New) 103,951, CACHE 116,472

### 1.2 use（スキル使用 / キャッシュあり）

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_use_*`

```
GROUP / SESSION                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
3_use_type-to-interface                      |    15.7s |   3    |     9,948 |    120,042 |       5
3_use_early-return                           |    19.2s |   3    |     4,632 |    125,770 |      14
3_use_line-comment                           |    24.5s |   3    |     6,261 |    233,434 |       9
3_use_template-literal                       |    16.7s |   3    |     4,538 |    125,831 |       9
3_use_optional-chain                         |    20.8s |   3    |     5,163 |    134,363 |      13
3_use_default-param                          |    14.9s |   3    |     4,439 |    125,709 |      10
3_use_reduce-refactor                        |    19.1s |   3    |     4,597 |    134,425 |      14
3_use_add-export                             |    14.2s |   3    |     4,355 |    125,562 |      13
```

**平均**: TIME 18.1s, IN(New) 5,492, CACHE 140,642

---

## 2. セッション詳細（-d 2）

### create

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_create_* -d 2`

| タスク | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|--------|-------------|------|-------|---------|-------|-----|
| type-to-interface | efd52546-3120-4ae2-9136-f20716d80873 | 24.5s | 8 | 121,618 | 87,354 | 32 |
| early-return | 2502b83c-d6da-4394-92a0-d8fea1b54bd7 | 32.5s | 9 | 107,642 | 131,031 | 57 |
| line-comment | c6cd66bc-338e-41af-8db7-ce91c76aafed | 36.0s | 13 | **163,549** | 189,267 | 15 |
| template-literal | 075c16ab-ef71-4e51-ab06-115b450f64b7 | 21.5s | 7 | 83,531 | 101,913 | 7 |
| optional-chain | ab3eeef5-049e-4cec-a955-4795cdb1cdc8 | 23.0s | 7 | 85,550 | 101,913 | 7 |
| default-param | 3d55408f-30ab-4781-a7e4-3c8b3a6c99ee | 21.6s | 7 | 85,049 | 101,913 | 25 |
| reduce-refactor | dfb8517f-abb7-4adf-9223-32556076017a | 23.1s | 7 | 85,735 | 101,913 | 9 |
| add-export | 0c20effd-3b2d-4528-b9cf-8321862012b6 | 27.0s | 8 | 98,936 | 116,472 | 31 |

### use

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_use_* -d 2`

#### type-to-interface (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | cdba63ab-3f5e-4e5b-bd7f-a7b666090317 | 17.0s | 5 | 24,212 | 105,890 | 5 |
| 2 | 0a0fecfa-f35d-4228-9e1b-be2eb7cedb55 | 16.4s | 5 | 2,808 | 127,115 | 5 |
| 3 | 960397c6-7d13-45c1-ba21-1969c872feb2 | 13.8s | 5 | 2,825 | 127,120 | 5 |

#### early-return (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | badc751b-097e-4ea0-ad43-5563ce9e7008 | 23.3s | 5 | 7,670 | 122,775 | 5 |
| 2 | 16c2fa79-1eb2-4b86-b1bd-2a52f6100886 | 16.1s | 5 | 3,074 | 127,226 | 19 |
| 3 | 8b5941b7-4c85-49fe-bfa0-6b76c782cc2f | 18.1s | 5 | 3,152 | 127,308 | 19 |

#### line-comment (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | 4aa499e6-8c1a-48c1-9a8a-8783a2ba5eab | 25.6s | 9 | 9,535 | 230,695 | 9 |
| 2 | 09c9f7ca-e3ce-4ec5-873f-cc4637119f6a | 23.9s | 9 | 4,459 | 234,647 | 9 |
| 3 | c5a2d22d-efea-4851-9322-f2f0e15a4adc | 24.1s | 9 | 4,788 | 234,960 | 9 |

#### template-literal (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | d699d3d9-d77a-4e84-a7b8-8e1bd06efd6e | 16.0s | 5 | 7,435 | 122,803 | 15 |
| 2 | c968806d-9d10-46b2-8972-c23b9c138476 | 17.2s | 5 | 3,090 | 127,299 | 5 |
| 3 | ac22d5d0-0685-4c68-8acb-abe86b6f5226 | 16.7s | 5 | 3,089 | 127,390 | 7 |

#### optional-chain (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | f19f04e4-051f-4908-b7f7-12484b549242 | 21.8s | 5 | 7,696 | 122,920 | 19 |
| 2 | 20da35f1-eeef-49c9-b822-f7c42446a4ef | 22.8s | 6 | 4,774 | 152,723 | 6 |
| 3 | 948c4bfd-a0f5-4942-9cf7-0578bb173e56 | 17.6s | 5 | 3,020 | 127,446 | 14 |

#### default-param (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | e571ed6f-f4d4-461e-9251-df008a22caf5 | 16.2s | 5 | 7,374 | 122,719 | 5 |
| 2 | 2c01bd22-191c-4c1c-aea9-5e116d01867a | 13.4s | 5 | 3,037 | 127,257 | 5 |
| 3 | 8a3579c8-1f20-4c90-8141-bd4579d625ba | 15.2s | 5 | 2,907 | 127,150 | 19 |

#### reduce-refactor (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | a6e10760-92cb-4628-86b7-ea1ad8e5137d | 15.7s | 5 | 7,576 | 122,969 | 7 |
| 2 | 8018b89d-3b03-409f-87df-6b7ad4c8c1d6 | 20.3s | 5 | 3,024 | 127,335 | 5 |
| 3 | db7c2566-ee65-4c6c-b712-313d1bf6cc5a | 21.3s | 6 | 3,190 | 152,971 | 30 |

#### add-export (3セッション)

| # | Session UUID | TIME | CALLS | IN(New) | CACHE | OUT |
|---|-------------|------|-------|---------|-------|-----|
| 1 | ba188de0-712d-4950-b99a-a0e55598e5a6 | 12.3s | 5 | 7,172 | 122,639 | 21 |
| 2 | 647b7738-ef7b-4be1-9316-9230d3e51727 | 15.6s | 5 | 3,030 | 127,079 | 7 |
| 3 | 31a30424-f89f-413a-abc9-32d91c11df2d | 14.8s | 5 | 2,862 | 126,967 | 12 |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<project名> -c ./sessions_config.json -A 3_create_*,3_use_*`

### create 典型パターン

| タスク | パターン | Calls |
|--------|----------|-------|
| type-to-interface | Glob → Read → Edit → Bash(new_simple_skill.sh) | 4 |
| early-return | Glob → Read → Edit → Bash → Read | 5 |
| line-comment | Read → Edit → Edit → Edit → Bash → Read | 6 |
| template-literal | Read → Edit → Bash | 3 |
| optional-chain | Read → Edit → Bash | 3 |
| default-param | Read → Edit → Bash | 3 |
| reduce-refactor | Read → Edit → Bash | 3 |
| add-export | Glob → Read → Edit → Bash | 4 |

**典型的なフロー**:

1. (Glob) ファイル検索
2. Read: 対象ファイル読み込み
3. Edit: タスク実行（コード変更）
4. Bash: `new_simple_skill.sh` でスキル定義ファイル生成
5. (Read): 生成されたスキルファイル確認

### use 典型パターン

| タスク | パターン | Calls |
|--------|----------|-------|
| type-to-interface | Read → Edit | 2 |
| early-return | Read → Edit | 2 |
| line-comment | Read → Edit → Edit → Edit | 4 |
| template-literal | Read → Edit | 2 |
| optional-chain | Read → Edit | 2 |
| default-param | Read → Edit | 2 |
| reduce-refactor | Read → Edit | 2 |
| add-export | Read → Edit | 2 |

**典型的なフロー**: Read → Edit の2ステップが基本（direct_firstと同様）

---

## 4. 作成されたスキル一覧

| タスクID | 作成されたスキル名 | 呼び出しコマンド |
|----------|-------------------|------------------|
| type-to-interface | type-to-interface | /type-to-interface |
| early-return | refactor-early-return | /refactor-early-return |
| line-comment | add-inline-comment | /add-inline-comment |
| template-literal | string-concat-to-template | /string-concat-to-template |
| optional-chain | null-check-to-optional | /null-check-to-optional |
| default-param | add-default-param | /add-default-param |
| reduce-refactor | loop-to-reduce | /loop-to-reduce |
| add-export | export-class | /export-class |

---

## 5. 失敗タスク

| タスク | Session UUID | 理由 |
|--------|-------------|------|
| arrow-function | f8e7b665-545e-4d00-a47f-216c3a2b361d | create フェーズで失敗（skill_not_created） |

---

## 6. 備考

- **create**: `DISABLE_PROMPT_CACHING=1` 環境変数でキャッシュを無効化して実行
- **use**: キャッシュ有効で実行、作成されたスキルを `/{skill_name}` で呼び出し
- **成功率**: 31/32 (96.9%) - arrow-function のみ失敗
- **create のオーバーヘッド**: SKILL.md 生成処理（Bash + Read）が追加
- **use vs direct_cached**: use の平均IN(New) 5,492 vs direct_cached の平均IN(New) 4,633（use が 18.5% 高い）
