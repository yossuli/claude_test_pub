# 基本スキル検証（キャッシュなし）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills_no_cache,inline_skills_no_cache,nested_skill_incorrect_no_cache,nested_skill_correct_no_cache -d 0`

```
GROUP                                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
nested_skill_incorrect_no_cache                    |    40.0s |   10   |   124,878 |    193,806 |     190
nested_skill_correct_no_cache                      |    36.9s |   9    |   115,392 |    179,722 |     161
expanded_in_skills_no_cache                        |    24.0s |   13   |    55,795 |     94,158 |     121
inline_skills_no_cache                             |    21.3s |   13   |    51,597 |     88,553 |     132
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills_no_cache,inline_skills_no_cache,nested_skill_incorrect_no_cache,nested_skill_correct_no_cache -d 1`

### nested_skill_incorrect_no_cache (10セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 73600724-b66b-4721-a23e-f39372c98775 | 36.2s | 14    | 125,064 | 203,994 | 116 |
| 2   | e4b94e4c-c7dd-4216-a87f-2c9a1b1092cd | 51.0s | 14    | 147,706 | 174,876 | 370 |
| 3   | 370c682d-e79a-4b22-8a20-5712e29bae91 | 43.7s | 15    | 147,300 | 218,565 | 68  |
| 4   | 29801759-769d-4f9c-9bc8-138ca773c209 | 34.0s | 12    | 100,258 | 174,876 | 44  |
| 5   | 792e2bbb-0abc-4cc2-8bcb-18f07653b699 | 36.9s | 14    | 133,413 | 203,994 | 94  |
| 6   | 4872c8f5-d2bc-40cf-915d-1162c9ed8579 | 49.6s | 9     | 78,905  | 131,157 | 666 |
| 7   | a2d24288-14c2-4e75-b909-922e0e733ead | 39.2s | 16    | 151,880 | 233,136 | 56  |
| 8   | 187001a1-d527-4203-8134-7c20a65fd3a8 | 38.3s | 15    | 130,432 | 218,595 | 46  |
| 9   | ffa8779b-8e20-4c65-83a8-76d77b3a6cb9 | 30.3s | 13    | 120,527 | 189,423 | 17  |
| 10  | 73a88bc9-1f4c-4ff2-911f-b5695355af23 | 40.9s | 13    | 113,300 | 189,449 | 420 |

### nested_skill_correct_no_cache (9セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | e6b0674a-c836-480b-8c6f-b40a088231a4 | 25.8s | 10    | 83,808  | 145,710 | 65  |
| 2   | 8d054937-a1d9-4f42-b187-2182085ae7b6 | 45.0s | 14    | 120,855 | 204,022 | 214 |
| 3   | 0e6204af-fcba-4de4-9650-1664e223c9d4 | 37.8s | 17    | 159,100 | 247,707 | 59  |
| 4   | 33fe6906-1f41-4cc6-8cd9-bd0db83485b6 | 39.8s | 12    | 132,407 | 145,730 | 241 |
| 5   | e521f14c-04fd-46d5-b160-fa42172dba23 | 25.9s | 11    | 98,753  | 160,281 | 32  |
| 6   | 33b40c6a-e538-43da-9c38-76b36ef3828d | 49.1s | 14    | 125,219 | 204,022 | 220 |
| 7   | b542ae68-8bea-40c8-979d-dd7698e452d4 | 37.6s | 15    | 144,875 | 218,565 | 73  |
| 8   | 69d4eeaf-ae00-4a02-baf0-d52bf9742116 | 44.7s | 12    | 107,250 | 174,876 | 535 |
| 9   | 9e9fb047-3c50-47fe-bab8-c51343966e17 | 26.3s | 8     | 66,258  | 116,584 | 8   |

### expanded_in_skills_no_cache (13セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New)     | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ----------- | ------- | --- |
| 1   | f373d734-305e-43dc-b7e7-d662183b9de3 | 22.1s | 8     | 68,580      | 116,568 | 31  |
| 2   | 04d34290-abed-482a-a9c2-999500ca5810 | 28.1s | 4     | 31,718      | 58,292  | 313 |
| 3   | 17932ec2-04e1-48a9-a897-00734e852d92 | 19.9s | 7     | 60,578      | 101,997 | 7   |
| 4   | f76ac737-9979-4377-88dc-1a9268f745e3 | 28.3s | 4     | 32,364      | 58,292  | 176 |
| 5   | 2ae646be-ba40-46c2-985f-f736b7eba897 | 18.3s | 6     | 51,708      | 87,426  | 10  |
| 6   | f9400ea2-a2d2-4fc4-8f23-f0342375aa43 | 22.1s | 6     | 48,682      | 87,438  | 38  |
| 7   | 8e58f849-dec7-4e89-9177-d399860e3fbf | 20.8s | 8     | 72,585      | 116,568 | 17  |
| 8   | 12f07a4c-33e3-40cc-bd4f-c19549bd7e9c | 25.3s | 5     | 41,306      | 72,865  | 335 |
| 9   | 7cb8a748-6aff-48e6-8cb7-96f58b7664bb | 27.3s | 11    | **103,526** | 160,281 | 15  |
| 10  | 6e987d0a-d4bf-486f-bf46-281fe755a76b | 19.8s | 6     | 49,875      | 87,438  | 34  |
| 11  | 932d158f-479e-4fce-904a-b2c5e4982c0d | 27.8s | 5     | 43,693      | 72,865  | 572 |
| 12  | 68e31b82-2bd3-497a-b5f3-023e2ae6fb36 | 27.6s | 7     | 59,998      | 102,011 | 9   |
| 13  | bcf56705-2c23-4fd7-92d0-ad4fc3845dc5 | 24.9s | 7     | 60,719      | 102,011 | 11  |

### inline_skills_no_cache (13セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New)    | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ---------- | ------- | --- |
| 1   | 60ebac5d-ca73-46b1-a318-5569247a5bc8 | 22.6s | 7     | 59,554     | 101,997 | 7   |
| 2   | 07c74c7a-921c-47f6-9df6-8b784cc3953b | 18.3s | 5     | 38,957     | 72,865  | 237 |
| 3   | 81f9e59d-76a4-4703-8ad2-a4fe3a9fc814 | 18.5s | 7     | 59,360     | 101,997 | 7   |
| 4   | ef5437c9-73f2-4741-bdfc-34e6abc111c2 | 19.0s | 4     | 31,786     | 58,292  | 378 |
| 5   | a3928e37-a462-45db-949e-5297b3d2f967 | 19.8s | 6     | 51,571     | 87,426  | 30  |
| 6   | 48f634b7-b6a9-4814-9a2d-c5ba245e6228 | 25.9s | 5     | 40,442     | 72,865  | 371 |
| 7   | e3985033-a0a6-4f49-a5b4-e84693ec694b | 25.0s | 9     | **82,063** | 131,139 | 10  |
| 8   | 80ed341c-2598-42c3-a37d-ae300378d0e8 | 23.5s | 7     | 58,058     | 102,011 | 227 |
| 9   | f23c54d5-92be-43b4-8d43-9d6de6f8461c | 22.2s | 9     | **83,152** | 131,139 | 18  |
| 10  | af90e944-a295-49e5-acc3-1f2111302a09 | 25.1s | 6     | 49,992     | 87,438  | 129 |
| 11  | 847fd90a-e410-4b37-b69b-973f5b0bf154 | 19.1s | 5     | 41,381     | 72,865  | 5   |
| 12  | 5362c129-ec43-42f4-8ec7-df8aed7e7052 | 17.5s | 5     | 41,386     | 72,865  | 23  |
| 13  | 0f3c3236-e3b7-48d2-b52b-d6db95afc49c | 20.9s | 4     | 33,055     | 58,292  | 276 |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A expanded_in_skills_no_cache,inline_skills_no_cache,nested_skill_incorrect_no_cache,nested_skill_correct_no_cache`

### 典型パターン

#### expanded_in_skills_no_cache

典型: Read → Bash(date) → Edit (3 calls)

| #   | TOOL | TARGET                    |
| --- | ---- | ------------------------- |
| 1   | Read | ~/claude_test/test        |
| 2   | Bash | date '+%Y-%m-%d %H:%M:%S' |
| 3   | Edit | ...                       |

#### inline_skills_no_cache

典型: Read → Bash(date) → Edit (3 calls)

| #   | TOOL | TARGET                    |
| --- | ---- | ------------------------- |
| 1   | Read | ~/claude_test/test        |
| 2   | Bash | date '+%Y-%m-%d %H:%M:%S' |
| 3   | Edit | ...                       |

---

## 4. ターン詳細（-d 2）

### 4.1 典型パターン

#### expanded_in_skills_no_cache: 17932ec2-04e1-48a9-a897-00734e852d92

選定理由: 平均的なIN(New)値（60,578）

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
17932ec2-04e1-48a9-a897-00734e852d92       |    19.9s |   7    |    60,578 |    101,997 |       7
```

### 4.2 外れ値

#### expanded_in_skills_no_cache: 7cb8a748-6aff-48e6-8cb7-96f58b7664bb

異常内容: IN(New) = 103,526（平均の約2倍）、CALLS = 11

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
7cb8a748-6aff-48e6-8cb7-96f58b7664bb       |    27.3s |   11   |   103,526 |    160,281 |      15
```
