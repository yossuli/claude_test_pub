# Git検証（キャッシュなし）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a_no_cache,git_commit_flow_no_cache,manual_short_no_cache,manual_short_with_use_skill_no_cache,manual_detailed_no_cache,manual_detailed_with_use_skill_no_cache,inline_no_cache -d 0`

```
GROUP                                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
manual_short_with_use_skill_no_cache               |    28.2s |   2    |   107,990 |    152,996 |      64
manual_detailed_with_use_skill_no_cache            |    34.0s |   3    |   118,648 |    208,851 |      66
git_a_no_cache                                     |    53.7s |   6    |   181,840 |    288,992 |      61
git_commit_flow_no_cache                           |    39.2s |   7    |   118,615 |    185,260 |      86
manual_short_no_cache                              |    35.9s |   7    |   112,567 |    203,994 |      53
manual_detailed_no_cache                           |    35.8s |   7    |   124,564 |    222,728 |      41
inline_no_cache                                    |    50.9s |   7    |   158,149 |    235,218 |      77
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a_no_cache,git_commit_flow_no_cache,manual_short_no_cache,manual_short_with_use_skill_no_cache,manual_detailed_no_cache,manual_detailed_with_use_skill_no_cache,inline_no_cache -d 1`

### manual_short_with_use_skill_no_cache (2セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 1f4f38c9-76e1-46ef-b997-cfe0744d3717 | 28.1s | 9     | 102,042 | 101,997 | 100 |
| 2   | c9f40f7c-16f9-4a95-8171-af65634aa250 | 28.3s | 14    | 113,937 | 203,994 | 29  |

### manual_detailed_with_use_skill_no_cache (3セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 03768ffe-8cf0-4a00-924f-7121bbf3321f | 34.3s | 15    | 123,936 | 218,565 | 58  |
| 2   | 5583126d-ccb3-4005-b67a-cf19a75b791f | 28.2s | 11    | 89,456  | 160,281 | 47  |
| 3   | d0331438-7d36-4685-a783-fdfbd398db20 | 39.5s | 17    | 142,551 | 247,707 | 94  |

### git_a_no_cache (6セッション) - ネスト形式

| #   | Session UUID                         | TIME      | CALLS  | IN(New)     | CACHE   | OUT |
| --- | ------------------------------------ | --------- | ------ | ----------- | ------- | --- |
| 1   | 8bd50987-2e92-479a-a14b-d9c0ac0eac54 | 57.5s     | 18     | 165,801     | 262,278 | 54  |
| 2   | d1f890f6-4639-4dd9-ba6c-af836c65f837 | **65.7s** | **26** | **245,126** | 378,846 | 81  |
| 3   | 4c621f45-6930-4dbb-a301-8a5cae4bb3fd | 52.8s     | 19     | 172,477     | 276,849 | 105 |
| 4   | c820f86a-8a34-4532-ba97-3282e3a2d2e0 | 50.1s     | 20     | 182,489     | 291,420 | 34  |
| 5   | a96276c8-fc01-4674-9288-4021ef365597 | 49.6s     | 18     | 163,898     | 262,278 | 46  |
| 6   | a94fa6ea-70c5-4396-9095-3f99666b9c8c | 46.4s     | 18     | 161,250     | 262,278 | 47  |

### git_commit_flow_no_cache (7セッション) - 展開形式

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | b9299628-29c1-444a-ae1b-928a2d4325b6 | 42.2s | 14    | 132,036 | 203,994 | 87  |
| 2   | f44dda44-f2a2-4a21-b042-bd65451241a4 | 36.1s | 13    | 120,757 | 189,423 | 99  |
| 3   | d8841b2a-5c76-4967-961e-7e2e58c8721f | 35.0s | 12    | 111,799 | 174,852 | 67  |
| 4   | 37893688-3336-474d-8f56-29ffccba357a | 40.3s | 12    | 111,416 | 174,852 | 87  |
| 5   | b9bee18e-b733-4ba6-b967-f8b154e5a29c | 42.5s | 13    | 121,839 | 189,423 | 89  |
| 6   | d3357837-8e98-4266-945d-1b84a0c03945 | 41.8s | 13    | 121,120 | 189,423 | 85  |
| 7   | f1a81e91-6817-43f9-b011-c534f59cdd02 | 36.5s | 12    | 111,336 | 174,852 | 89  |

### manual_short_no_cache (7セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | a243c559-5da8-4f97-9110-82b925029a62 | 39.8s | 15    | 120,696 | 218,565 | 42  |
| 2   | 4cef88e1-1401-48f2-89fc-c863d712531b | 31.5s | 12    | 94,940  | 174,852 | 24  |
| 3   | 01a7d09d-f51d-4596-a8c5-fce45e7dba51 | 34.9s | 15    | 120,030 | 218,565 | 54  |
| 4   | c2365c24-9808-4ad4-92cb-c7615596e17f | 35.9s | 13    | 107,711 | 189,423 | 63  |
| 5   | 94166247-4509-4831-b5eb-f7f833224bb8 | 39.1s | 16    | 129,197 | 233,136 | 68  |
| 6   | 9acb2193-00d2-43de-98dd-64549125bf1d | 37.2s | 14    | 112,091 | 203,994 | 98  |
| 7   | dd6e51e6-f14f-4882-94c7-157f1d1c56fc | 32.5s | 13    | 103,304 | 189,423 | 25  |

### manual_detailed_no_cache (7セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 81d71446-2f73-4320-8190-7fb6ee5ee8f1 | 35.8s | 16    | 129,927 | 233,136 | 19  |
| 2   | bfb3909d-0545-4c70-9f27-0a94794653a8 | 35.9s | 14    | 112,059 | 203,994 | 65  |
| 3   | f56f0c8a-11de-469a-966b-bb7b66b23782 | 36.9s | 15    | 120,664 | 218,565 | 15  |
| 4   | d6361be4-2e1a-4020-8c27-076ed49495a2 | 39.5s | 14    | 112,658 | 203,994 | 84  |
| 5   | bb2fb12c-b182-4fe3-a169-ad6f4133c938 | 33.5s | 15    | 120,409 | 218,565 | 39  |
| 6   | b996437b-afa1-42ab-8622-1403c000555e | 36.6s | 17    | 139,399 | 247,707 | 46  |
| 7   | 99a303a2-5fd9-47f6-a9fa-70cce8f6d6c6 | 32.3s | 16    | 136,830 | 233,136 | 16  |

### inline_no_cache (7セッション)

| #   | Session UUID                         | TIME      | CALLS  | IN(New)     | CACHE   | OUT |
| --- | ------------------------------------ | --------- | ------ | ----------- | ------- | --- |
| 1   | 48790aaa-9881-4b78-86b3-b0142704a1ef | 55.9s     | 19     | 184,289     | 276,849 | 144 |
| 2   | 6d6545a2-b469-43d2-bb60-dcd25886728f | 40.4s     | 14     | 130,438     | 203,994 | 76  |
| 3   | 144d323f-9ead-49c8-b95c-6d0fd18978f9 | **66.7s** | **22** | **227,359** | 320,562 | 77  |
| 4   | 7f59385e-4c69-42cd-a2c7-1c3f2ce424c1 | 40.9s     | 12     | 112,076     | 174,852 | 67  |
| 5   | 13bbcc0b-01cd-4df4-9c06-837f41900e1d | 37.9s     | 12     | 111,120     | 174,852 | 39  |
| 6   | 07f00674-25e4-4db8-b1af-0a11b84c9871 | 44.0s     | 13     | 122,461     | 189,423 | 89  |
| 7   | 37fa4169-3198-4bf0-ad07-051db7e84cc0 | 70.4s     | 21     | 219,299     | 305,991 | 49  |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a_no_cache,git_commit_flow_no_cache`

### git_a_no_cache（ネスト形式）

キャッシュなしでも同様にSkillコールが発生

### git_commit_flow_no_cache（展開形式）

キャッシュなしでもSkillコールなし

---

## 4. ターン詳細（-d 2）

### 4.1 典型パターン

#### git_commit_flow_no_cache: d8841b2a-5c76-4967-961e-7e2e58c8721f

選定理由: 平均的なIN(New)値（111,799）

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
d8841b2a-5c76-4967-961e-7e2e58c8721f       |    35.0s |   12   |   111,799 |    174,852 |      67
```

### 4.2 外れ値

#### git_a_no_cache: d1f890f6-4639-4dd9-ba6c-af836c65f837

異常内容: IN(New) = 245,126、CALLS = 26

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
d1f890f6-4639-4dd9-ba6c-af836c65f837       |    65.7s |   26   |   245,126 |    378,846 |      81
```
