# Git検証（キャッシュあり）

## 1. トークン集計サマリー

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a,git_commit_flow,manual_short,manual_short_with_use_skill,manual_detailed,manual_detailed_with_use_skill,inline -d 0`

```
GROUP                                              | TIME     | CALLS  | IN(New)   | CACHE      | OUT
git_a                                              |    45.9s |   5    |    12,931 |    414,609 |      33
git_commit_flow                                    |    37.8s |   5    |     7,411 |    306,332 |      56
manual_short                                       |    32.4s |   5    |     7,125 |    295,604 |      41
manual_short_with_use_skill                        |    38.4s |   5    |     9,362 |    354,224 |      52
manual_detailed                                    |    36.8s |   5    |     7,706 |    327,018 |      75
manual_detailed_with_use_skill                     |    36.4s |   5    |     7,173 |    305,642 |      63
inline                                             |    68.2s |   5    |    10,981 |    458,145 |     112
```

---

## 2. セッション詳細

**コマンド**: `python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a,git_commit_flow,manual_short,manual_short_with_use_skill,manual_detailed,manual_detailed_with_use_skill,inline -d 1`

### git_a (5セッション) - ネスト形式

| #   | Session UUID                         | TIME  | CALLS | IN(New)    | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ---------- | ------- | --- |
| 1   | 2aa5c74b-5332-4b08-9155-6673f984d829 | 29.1s | 14    | **24,404** | 296,149 | 18  |
| 2   | 868e8757-445e-49fa-beef-cbc153516356 | 52.7s | 20    | 10,630     | 469,789 | 22  |
| 3   | aaecbcbd-ed03-41be-95cb-91d34e92c279 | 55.6s | 18    | 8,079      | 422,407 | 64  |
| 4   | 167ceb72-188a-4a77-aa8c-75f365fab567 | 43.2s | 18    | 9,138      | 418,563 | 25  |
| 5   | 94b8b5c9-22c2-4311-8755-a1cb70edf29b | 48.6s | 20    | 12,405     | 466,135 | 38  |

### git_commit_flow (5セッション) - 展開形式

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 4624e966-d467-4b93-ac7c-295378705696 | 39.8s | 12    | 13,017  | 276,361 | 77  |
| 2   | 6e8f0785-99c6-41cb-b47f-0f43a76b4aeb | 34.6s | 14    | 3,544   | 334,411 | 26  |
| 3   | c6483d13-8611-4450-808d-44267c6bb66a | 40.7s | 14    | 3,411   | 334,813 | 71  |
| 4   | bf8f52be-a31b-4f5b-a147-b6387319a9f9 | 35.9s | 13    | 4,263   | 310,259 | 31  |
| 5   | 9b4440a8-768b-4a8f-aefa-3c4972081687 | 37.7s | 12    | 12,822  | 275,816 | 75  |

### manual_short (5セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 212ab35c-00e5-41a4-8eb8-2108cff2dbab | 31.4s | 13    | 7,356   | 288,204 | 41  |
| 2   | ac6a148b-e846-4ae7-9b59-2e85a9793c77 | 38.7s | 17    | 8,658   | 390,322 | 26  |
| 3   | a729cc28-af75-4e3d-bea8-27e34fd3856d | 33.1s | 13    | 5,358   | 291,645 | 22  |
| 4   | 937b215a-ecbd-44a3-9da2-c1ece839cd96 | 34.4s | 12    | 2,676   | 270,944 | 88  |
| 5   | ddf8d2b9-2dd2-491e-95ba-d86c3b3adda4 | 24.2s | 11    | 11,577  | 236,903 | 26  |

### manual_short_with_use_skill (5セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 5fcc238e-de2e-438d-9160-209b9af63bdb | 34.1s | 14    | 13,655  | 306,456 | 49  |
| 2   | fe2d795f-38fc-4bcb-86d0-2bc84519f77e | 44.7s | 20    | 10,450  | 470,989 | 25  |
| 3   | a48b8c9a-60e0-4f8b-a4c9-e148dcc06729 | 40.5s | 17    | 4,332   | 387,954 | 50  |
| 4   | 482734bf-86ec-4596-aac2-0c6de128f9d3 | 36.1s | 13    | 6,365   | 297,168 | 67  |
| 5   | d8714283-469b-49a6-a808-a4cd0aa0dc17 | 36.5s | 14    | 12,010  | 308,551 | 68  |

### manual_detailed (5セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | 2a120972-e3f7-46a6-b194-2be1523c96c8 | 36.7s | 14    | 12,959  | 308,566 | 53  |
| 2   | 3ddbec21-aa1a-40d6-a8fe-6af08a6e11a8 | 36.3s | 15    | 5,020   | 338,497 | 66  |
| 3   | ca2f321b-ed22-4c86-9114-48d5cf3693d8 | 35.6s | 15    | 4,849   | 338,392 | 49  |
| 4   | baf26e11-a278-44bf-bf37-6238ef88a1ab | 36.7s | 15    | 4,139   | 340,105 | 93  |
| 5   | 6d998dc0-c40c-4e3e-854f-e8431dc5e11b | 38.9s | 14    | 11,564  | 309,532 | 116 |

### manual_detailed_with_use_skill (5セッション)

| #   | Session UUID                         | TIME  | CALLS | IN(New) | CACHE   | OUT |
| --- | ------------------------------------ | ----- | ----- | ------- | ------- | --- |
| 1   | bca80a56-7e76-4364-beff-dba5fcfcea92 | 35.1s | 12    | 13,872  | 267,435 | 44  |
| 2   | 3111b234-cf20-4cbb-9af4-95a098e5cdec | 36.6s | 16    | 6,251   | 360,851 | 51  |
| 3   | c6dcc7b9-5913-4bed-b6c8-0ab74cf9f2bf | 41.1s | 15    | 4,338   | 340,083 | 96  |
| 4   | 6618c2dc-2e7d-474b-9f88-0742cb89c94a | 35.7s | 14    | 4,192   | 315,939 | 44  |
| 5   | 82001d7b-0c46-4bda-a375-87510bed7de6 | 33.4s | 11    | 7,212   | 243,904 | 81  |

### inline (5セッション)

| #   | Session UUID                         | TIME       | CALLS  | IN(New)    | CACHE       | OUT     |
| --- | ------------------------------------ | ---------- | ------ | ---------- | ----------- | ------- |
| 1   | 24570488-d592-406c-bf4a-b0bf88e3df0b | 41.4s      | 16     | 13,906     | 373,822     | 58      |
| 2   | 5175ed83-7b7a-49b0-bc3c-a4711a080888 | 41.1s      | 13     | 4,203      | 310,513     | 67      |
| 3   | efb4f178-4b40-4107-b6e1-77d4524998f9 | 44.8s      | 13     | 3,369      | 312,104     | 89      |
| 4   | e5ccea96-0101-49b8-8c2d-6831e31c58d9 | **120.0s** | **24** | **17,595** | **664,574** | **189** |
| 5   | d6b874a9-afeb-41fd-9b39-4f6729c3f67f | 93.7s      | 24     | 15,830     | 629,714     | 155     |

---

## 3. ツール呼び出し履歴

**コマンド**: `python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> -c ./sessions_config.json -A git_a,git_commit_flow,manual_short,manual_detailed,inline`

### git_a（ネスト形式）

典型: Skill(analyze)→Bash→Bash→Read→Skill(add)→Bash→Bash→Skill(commit)→Bash→Bash (10-11 calls)

| #   | TOOL  | TARGET              |
| --- | ----- | ------------------- |
| 1   | Skill | git-analyze         |
| 2   | Bash  | git diff --stat     |
| 3   | Bash  | git status          |
| 4   | Read  | ~/claude_test/test2 |
| 5   | Skill | git-add             |
| 6   | Bash  | git add test2       |
| 7   | Bash  | git status          |
| 8   | Skill | git-commit          |
| 9   | Bash  | git commit -m "..." |
| 10  | Bash  | git log -1          |

**特徴**: Skillコールが発生（git-analyze, git-add, git-commit）

> [!warning] 査読時の注記（2026-01-22）
>
> セッション1（2aa5c74b）では、Skillコールが発生せず直接Bashコマンドを実行するパターンが確認されました。
> 5セッション中4セッション（80%）でSkillコールが発生し、1セッション（20%）では発生していません。
> AIの挙動にばらつきがあるため、「ネスト形式では必ずSkillコールが発生する」とは限りません。

### git_commit_flow（展開形式）

典型: Bash(diff)→Bash(status)→Read→Bash(add)→Bash(status)→Bash(commit)→Bash(log) (7-8 calls)

| #   | TOOL | TARGET              |
| --- | ---- | ------------------- |
| 1   | Bash | git diff --stat     |
| 2   | Bash | git status          |
| 3   | Read | ~/claude_test/test2 |
| 4   | Bash | git add test2       |
| 5   | Bash | git status          |
| 6   | Bash | git commit -m "..." |
| 7   | Bash | git log -1          |

**特徴**: Skillコールなし、直接Bashコマンドを実行

### manual_short

典型: Bash(status)→Read→Bash(add+commit)→Bash(status) (7-11 calls)

### manual_detailed

典型: Bash(status)→Bash(diff)→Bash(log)→Read→Bash(add+commit)→Bash(status) (9-10 calls)

### inline

典型: Bash→Bash→Read→Bash→Bash→Bash→Bash→Bash (8-15 calls)

---

## 4. ターン詳細（-d 2）

### 4.1 典型パターン

#### git_commit_flow: 6e8f0785-99c6-41cb-b47f-0f43a76b4aeb

選定理由: 平均的なIN(New)値（3,544）

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
6e8f0785-99c6-41cb-b47f-0f43a76b4aeb       |    34.6s |   14   |     3,544 |    334,411 |      26
```

### 4.2 外れ値

#### inline: e5ccea96-0101-49b8-8c2d-6831e31c58d9

異常内容: TIME = 120.0s、CALLS = 24

```
SESSION / TIMESTAMP                        | TIME     | CALLS  | IN(New)   | CACHE      | OUT
e5ccea96-0101-49b8-8c2d-6831e31c58d9       |   120.0s |   24   |    17,595 |    664,574 |     189
```

原因: TodoWriteが大量に挿入されている（ツール呼び出し履歴より）
