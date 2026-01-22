# JSDoc検証（キャッシュなし）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A jsdoc_inline_no_cache,jsdoc_simple_no_cache,jsdoc_detailed_no_cache -d 0`

```
GROUP                                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
jsdoc_inline_no_cache                              |    23.7s |   5    |    64,488 |     78,683 |       9
jsdoc_simple_no_cache                              |    17.8s |   5    |    50,115 |     72,855 |       6
jsdoc_detailed_no_cache                            |    43.0s |   5    |   124,151 |    154,453 |      18
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A jsdoc_inline_no_cache,jsdoc_simple_no_cache,jsdoc_detailed_no_cache -d 1`

### jsdoc_inline_no_cache (5セッション)

| #   | Session UUID                         | TIME      | CALLS | IN(New)     | CACHE   | OUT | 備考                        |
| --- | ------------------------------------ | --------- | ----- | ----------- | ------- | --- | --------------------------- |
| 1   | 5db2d4e2-4260-4581-bc83-1bd18018ed4d | **30.6s** | **9** | **123,902** | 101,997 | 20  | **外れ値**: Skillコール発生 |
| 2   | c9d4c070-d0e4-4f21-ad1b-886522a645ca | 22.5s     | 5     | 49,784      | 72,855  | 5   |                             |
| 3   | faece644-6864-44bf-8c46-e19821bcb99b | 22.7s     | 5     | 49,658      | 72,855  | 5   |                             |
| 4   | bc1ca760-8e1e-4f93-b2b9-198441ef89b0 | 21.8s     | 5     | 49,583      | 72,855  | 12  |                             |
| 5   | 201b67ed-c303-4fd3-8681-96e170a9f64a | 20.8s     | 5     | 49,513      | 72,855  | 5   |                             |

### jsdoc_simple_no_cache (5セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE  | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------ | --- |
| 1   | 09851c1f-a9d1-4ed1-a64e-0c396758fbce | 18.7s | 5     | 50,100  | 72,855 | 9   |
| 2   | 2b15f73d-a53e-4234-9fdd-dd9e9c239aea | 16.2s | 5     | 50,162  | 72,855 | 5   |
| 3   | 73b955dd-05f6-4329-aa1b-7e0b0ed1b665 | 18.2s | 5     | 50,310  | 72,855 | 5   |
| 4   | effecac0-1ba9-4a0a-922e-3198e8f8fc83 | 19.1s | 5     | 50,032  | 72,855 | 5   |
| 5   | 36526681-30fd-44ef-88fe-d2402233049c | 17.1s | 5     | 49,970  | 72,855 | 5   |

### jsdoc_detailed_no_cache (5セッション)

| #   | Session UUID                         | TIME      | CALLS  | IN(New)     | CACHE   | OUT | 備考                               |
| --- | ------------------------------------ | --------- | ------ | ----------- | ------- | --- | ---------------------------------- |
| 1   | 9ca53ccb-0b17-48b2-9dd5-33369fa29324 | **60.6s** | **15** | **182,128** | 218,565 | 27  | **外れ値**: Edit複数リトライ       |
| 2   | 288daf39-d0db-4dca-b3e8-3d10a65526fc | 42.2s     | 11     | 124,540     | 160,281 | 15  |                                    |
| 3   | 5d9b67f1-999f-4e94-8e5a-ed2ff3d6ebc3 | 23.5s     | 5      | 51,218      | 72,855  | 5   |                                    |
| 4   | ea56f2ac-e10b-43b2-bb1d-38e290b16d82 | **65.3s** | **17** | **211,806** | 247,707 | 27  | **外れ値**: Edit複数リトライ+Write |
| 5   | 55284567-c951-40ef-99cd-b488e5cdc3be | 23.6s     | 5      | 51,061      | 72,855  | 14  |                                    |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A jsdoc_inline_no_cache,jsdoc_simple_no_cache,jsdoc_detailed_no_cache`

### jsdoc_inline_no_cache

#### 典型パターン（#2-5）

| #   | TOOL | TARGET                            |
| --- | ---- | --------------------------------- |
| 1   | Read | ~/claude_test/sample_functions.ts |
| 2   | Edit | (JSDoc追加)                       |

Total Calls: 2

#### 外れ値 #1: 5db2d4e2-4260-4581-bc83-1bd18018ed4d

| #   | TOOL      | TARGET                                                   |
| --- | --------- | -------------------------------------------------------- |
| 1   | Read      | ~/claude_test/sample_functions.ts                        |
| 2   | **Skill** | **jsdoc-simple** ← 異常：インライン指示なのにSkillコール |
| 3   | Read      | ~/claude_test/sample_functions.ts                        |
| 4   | Edit      | ...                                                      |

Total Calls: 4

**原因**: インライン指示にも関わらずスキルを呼び出してしまった

### jsdoc_simple_no_cache

典型: Read → Edit (2 calls)

全セッションが安定したパターン

### jsdoc_detailed_no_cache

#### 典型パターン（#3, #5）

| #   | TOOL | TARGET                            |
| --- | ---- | --------------------------------- |
| 1   | Read | ~/claude_test/sample_functions.ts |
| 2   | Edit | (JSDoc追加)                       |

Total Calls: 2

#### 外れ値 #1: 9ca53ccb-0b17-48b2-9dd5-33369fa29324

| #   | TOOL | TARGET                       |
| --- | ---- | ---------------------------- |
| 1   | Read | sample_functions.ts          |
| 2   | Edit | ...                          |
| 3   | Edit | ... (リトライ)               |
| 4   | Read | sample_functions.ts (offset) |
| 5-7 | Edit | ... (リトライ)               |

Total Calls: 7

#### 外れ値 #4: ea56f2ac-e10b-43b2-bb1d-38e290b16d82

| #   | TOOL  | TARGET                       |
| --- | ----- | ---------------------------- |
| 1   | Read  | sample_functions.ts          |
| 2-6 | Edit  | ... (複数リトライ)           |
| 7   | Read  | sample_functions.ts (offset) |
| 8   | Write | sample_functions.ts          |

Total Calls: 8

---

## 4. 外れ値を除いた比較

| グループ                       | 外れ値除外後の平均 IN(New) |
| ------------------------------ | -------------------------- |
| jsdoc_inline_no_cache (#2-5)   | ~49,635                    |
| jsdoc_simple_no_cache (#1-5)   | ~50,115                    |
| jsdoc_detailed_no_cache (#3,5) | ~51,140                    |

**要点**: 外れ値を除くと3グループはほぼ同等のIN(New)値となる

> [!warning] 査読時の注記（2026-01-22）
>
> `jsdoc_detailed_no_cache` の #2（288daf39、IN(New)=124,540）について：
>
> - #1, #4 は明確な外れ値（Edit複数リトライ、IN(New) > 180,000）
> - #2 は CALLS=11 で、典型パターン（CALLS=5）より多いが、#1, #4 ほど極端ではない
> - #2 を除外した理由は「CALLS が典型パターンの2倍以上」という基準と推測される
> - より厳密には、#2 を含めた場合（#2,3,5）の平均は ~75,606 となり、他グループとの比較に影響する
