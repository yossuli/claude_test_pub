# JSDoc検証（キャッシュあり）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A jsdoc_inline,jsdoc_simple,jsdoc_detailed -d 0`

```
GROUP                                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
jsdoc_inline                                       |    30.8s |   5    |     5,667 |    187,314 |      26
jsdoc_simple                                       |    33.2s |   5    |     5,640 |    231,785 |      20
jsdoc_detailed                                     |    30.2s |   5    |     4,652 |    160,990 |      11
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<project名> -c ./sessions_config.json -A jsdoc_inline,jsdoc_simple,jsdoc_detailed -d 1`

### jsdoc_inline (5セッション)

| #   | Session UUID                         | TIME      | CALLS  | IN(New) | CACHE   | OUT | 備考                         |
| --- | ------------------------------------ | --------- | ------ | ------- | ------- | --- | ---------------------------- |
| 1   | 9913f584-352a-4bc1-8203-4eafbab2051b | 21.3s     | 5      | 11,448  | 101,105 | 12  |                              |
| 2   | 18dc04cc-e68e-4e9b-8f11-d4403f24031d | 26.9s     | 7      | 2,720   | 156,613 | 17  |                              |
| 3   | ed19cce2-2272-4827-88f2-8368ed0fbf9e | **63.8s** | **19** | 10,537  | 457,556 | 93  | **外れ値**: Edit複数リトライ |
| 4   | 10fd0613-315a-414c-9578-dfad030d3206 | 19.3s     | 5      | 1,732   | 110,644 | 5   |                              |
| 5   | d0a4df70-bd66-4599-9cd4-00233159ebac | 22.9s     | 5      | 1,896   | 110,651 | 5   |                              |

### jsdoc_simple (5セッション)

| #   | Session UUID                         | TIME      | CALLS  | IN(New)   | CACHE   | OUT | 備考                         |
| --- | ------------------------------------ | --------- | ------ | --------- | ------- | --- | ---------------------------- |
| 1   | 9a31363e-ae06-4f05-b5af-d30fc5285d44 | 19.7s     | 5      | 6,236     | 107,063 | 5   |                              |
| 2   | 70a9315a-8cc0-43f5-8b9d-7a2a39b25e6f | 37.1s     | 11     | 5,406     | 253,142 | 23  |                              |
| 3   | dbc0cfe8-90b5-4308-8e03-911e5656cdf2 | 19.7s     | 5      | 2,023     | 111,296 | 5   |                              |
| 4   | b5793faf-3490-4e2e-8c64-c68d3f5d55aa | 32.0s     | 11     | 4,759     | 251,991 | 17  |                              |
| 5   | 1b035b0a-d082-4b10-9372-8ce02a224845 | **57.4s** | **18** | **9,774** | 435,433 | 48  | **外れ値**: Edit複数リトライ |

### jsdoc_detailed (5セッション)

| #   | Session UUID                         | TIME      | CALLS  | IN(New)    | CACHE   | OUT | 備考                         |
| --- | ------------------------------------ | --------- | ------ | ---------- | ------- | --- | ---------------------------- |
| 1   | c2546e19-ce25-43f2-a238-e04b3e6b6809 | 23.0s     | 5      | 6,503      | 107,381 | 5   |                              |
| 2   | 123907c0-4a81-4648-9000-0f9eb98a96c4 | 22.4s     | 5      | 2,143      | 111,939 | 5   |                              |
| 3   | 3f721547-48ec-422d-88ae-e54f13228d20 | **57.4s** | **15** | **10,312** | 361,708 | 36  | **外れ値**: Edit複数リトライ |
| 4   | 55f30613-4382-4fe8-ab4c-3a49cb3662e3 | 24.1s     | 5      | 2,155      | 111,951 | 5   |                              |
| 5   | d7d0d434-83bd-4d28-a2db-8f07bf9eca31 | 23.9s     | 5      | 2,146      | 111,972 | 6   |                              |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<project名> -c ./sessions_config.json -A jsdoc_inline,jsdoc_simple,jsdoc_detailed`

### 典型パターン（全グループ共通）

| #   | TOOL | TARGET              |
| --- | ---- | ------------------- |
| 1   | Read | sample_functions.ts |
| 2   | Edit | (JSDoc追加)         |

Total Calls: 2

> [!note]
> `jsdoc_inline` の一部セッションで `Skill(jsdoc-simple)` が混入しているため、「全グループ共通」は厳密には成り立ちません（Read→Skill→Edit のパターンも存在）。

### 外れ値の特徴

各グループに1セッションずつ、Edit複数リトライが発生した外れ値あり。

---

## 4. 外れ値を除いた比較

| グループ                  | 外れ値除外後の平均 IN(New) |
| ------------------------- | -------------------------- |
| jsdoc_inline (#1,2,4,5)   | ~4,449                     |
| jsdoc_simple (#1-4)       | ~4,606                     |
| jsdoc_detailed (#1,2,4,5) | ~3,237                     |

**要点**:

- 外れ値を除くとjsdoc_detailedが最も効率的（27%改善）
- キャッシュ効果により、繰り返し実行で効率向上
