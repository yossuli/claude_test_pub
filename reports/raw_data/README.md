# 生データ資料

このディレクトリには、Claude Codeスキル効率検証の生データを格納しています。

## ディレクトリ構成

```
raw_data/
├── README.md                    # 本ファイル
│
├── skill_definitions/           # スキル定義ファイル
│   ├── basic_skills.md         # 基本スキル（a,b,c,d,e,f,ab,cd,ef）
│   ├── jsdoc_skills.md         # JSDocスキル（jsdoc-simple, jsdoc-detailed）
│   └── git_skills.md           # Gitスキル（git-analyze, git-add, git-commit, git-a, git-commit-flow）
│
└── benchmark_data/              # 検証結果
    ├── basic_cached.md          # 基本スキル（キャッシュあり）
    ├── basic_no_cache.md        # 基本スキル（キャッシュなし）
    ├── jsdoc_cached.md          # JSDoc（キャッシュあり）
    ├── jsdoc_no_cache.md        # JSDoc（キャッシュなし）
    ├── git_cached.md            # Git（キャッシュあり）
    └── git_no_cache.md          # Git（キャッシュなし）
```

---

## データ取得コマンド

### count_tokens.py

トークン消費量を集計するスクリプト。

```bash
# 基本的な使い方
python3 count_tokens.py <ログディレクトリ> -c <設定ファイル>

# オプション
-A <グループ名>     # 特定のグループのみ表示（カンマ区切り）
-I <グループ名>     # 特定のグループを除外
-d 0               # サマリーのみ（デフォルト）
-d 1               # セッション単位の詳細
-d 2               # ターン単位の詳細
```

例:

```bash
# 基本スキル（キャッシュあり）のセッション詳細
python3 count_tokens.py ~/.claude/projects/<実際のディレクトリのパス> \
  -c ./sessions_config.json \
  -A expanded_in_skills,inline_skills,nested_skill_incorrect,nested_skill_correct \
  -d 1
```

### show_skill_history.py

ツール呼び出し履歴を表示するスクリプト。

```bash
# 基本的な使い方
python3 show_skill_history.py <ログディレクトリ> -c <設定ファイル>

# オプション
-A <グループ名>     # 特定のグループのみ表示（カンマ区切り）
```

例:

```bash
# 基本スキル（キャッシュあり）のツール呼び出し履歴
python3 show_skill_history.py ~/.claude/projects/<実際のディレクトリのパス> \
  -c ./sessions_config.json \
  -A expanded_in_skills,inline_skills,nested_skill_incorrect,nested_skill_correct
```

---

## sessions_config.json の構造

セッションUUIDをグループ別に管理するJSON設定ファイル。

```json
{
  "グループ名": [
    "セッションUUID1",
    "セッションUUID2",
    ...
  ],
  ...
}
```

### グループの分類

| 検証       | キャッシュあり                                                                                                             | キャッシュなし |
| ---------- | -------------------------------------------------------------------------------------------------------------------------- | -------------- |
| 基本スキル | expanded_in_skills, inline_skills, nested_skill_incorrect, nested_skill_correct                                            | 同名\_no_cache |
| JSDoc      | jsdoc_inline, jsdoc_simple, jsdoc_detailed                                                                                 | 同名\_no_cache |
| Git        | git_a, git_commit_flow, manual_short, manual_short_with_use_skill, manual_detailed, manual_detailed_with_use_skill, inline | 同名\_no_cache |

---

## -d 2 の選定基準

各benchmark_dataファイルの「4. ターン詳細」セクションでは、以下の基準で-d 2出力を選定しています。

### 典型パターン

- 各グループから1セッションを選定
- **選定基準**: 平均的なIN(New)値を持つセッション
- **目的**: 正常な実行フローを示す

### 外れ値

- -d 1で異常値と判断されたセッション
- **選定基準**:
  - IN(New)が平均の2倍以上
  - CALLSが平均の1.5倍以上
  - TIMEが平均の1.5倍以上
- **目的**: 異常の原因を示す

---

## 関連ファイル

- 分析レポート: `../00_summary.md`, `../01_skill_division_efficiency.md`, `../02_skill_nesting_overhead.md`
- 設定ファイル: `../../sessions_config.json`
- 分析スクリプト: `../../count_tokens.py`, `../../show_skill_history.py`
