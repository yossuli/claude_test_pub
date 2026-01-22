# Claude Code Internal Behavior Research Repository

このリポジトリは、Claude Codeの内部的な挙動を理解し、`.claude/`ディレクトリの設定がClaude Codeにどのような影響を与えるかを調査するためのものです。

## 目的

1. `.claude/`ディレクトリの構造がClaude Codeの挙動に与える影響を調査
2. 各種設定ファイル（settings.json, CLAUDE.md等）の効果を検証
3. Claude Codeの内部プロンプトメカニズムを理解
4. ベストプラクティスを文書化

## リポジトリ構成

```
claude_test/
├── .claude/                  # Claude Code設定ディレクトリ（完全な雛形）
│   ├── settings.json         # プロジェクト共有設定
│   ├── settings.local.json   # 個人設定（gitignore）
│   ├── CLAUDE.md            # プロジェクトコンテキスト
│   ├── CLAUDE.local.md      # 個人的な指示（gitignore）
│   ├── .gitignore           # .claude専用gitignore
│   ├── README.md            # .claude/ディレクトリ詳細ドキュメント
│   ├── agents/              # カスタムサブエージェント
│   │   └── example-agent.md
│   ├── commands/            # スラッシュコマンド
│   │   └── example.md
│   └── skills/              # カスタムスキル
│       └── example-skill/
│           ├── SKILL.md
│           ├── reference.md
│           ├── examples.md
│           └── scripts/
│               ├── helper.py
│               └── validator.sh
└── README.md                # このファイル
```

## .claude/ディレクトリについて

`.claude/`ディレクトリには、Claude Codeの動作を制御する完全な設定テンプレートが含まれています。

### 主要ファイル

| ファイル              | 目的                     | バージョン管理 |
| --------------------- | ------------------------ | -------------- |
| `settings.json`       | プロジェクト共有設定     | ✅ コミット    |
| `settings.local.json` | 個人設定                 | ❌ gitignore   |
| `CLAUDE.md`           | プロジェクトコンテキスト | ✅ コミット    |
| `CLAUDE.local.md`     | 個人的な指示             | ❌ gitignore   |

### カスタムコンポーネント

- **agents/**: 特定タスク用のサブエージェント
- **commands/**: `/command`で呼び出すスラッシュコマンド
- **skills/**: Claudeが自動で使用する再利用可能な機能

詳細は [.claude/README.md](.claude/README.md) を参照してください。

## 使用方法

### 1. 設定の確認

```bash
# .claude/ディレクトリの構造を確認
tree -a -L 3 .claude/

# 設定ファイルの内容を確認
cat .claude/settings.json
cat .claude/CLAUDE.md
```

### 2. 設定の変更

各ファイルを編集して、Claude Codeの挙動がどう変わるかを観察：

```bash
# 設定を編集
vim .claude/settings.json
vim .claude/CLAUDE.md

# Claude Codeで効果を確認
claude
```

### 3. カスタムコンポーネントの追加

```bash
# 新しいスキルを作成
mkdir -p .claude/skills/my-skill
vim .claude/skills/my-skill/SKILL.md

# 新しいコマンドを作成
vim .claude/commands/my-command.md

# 新しいエージェントを作成
vim .claude/agents/my-agent.md
```

## 調査項目

### 完了した項目

- [x] `.claude/`ディレクトリの完全な雛形作成
- [x] 全設定ファイルのテンプレート作成
- [x] サンプルコンポーネント（agents, commands, skills）の作成
- [x] ドキュメント作成

### 今後の調査項目

- [ ] settings.jsonの各設定項目の効果検証
- [ ] CLAUDE.mdの記述内容がプロンプトに与える影響
- [ ] permissionsルールの動作確認
- [ ] sandbox設定の効果検証
- [ ] カスタムスキルの自動起動メカニズム
- [ ] サブエージェントの呼び出し条件
- [ ] スラッシュコマンドの引数処理
- [ ] hookの動作確認
- [ ] MCP統合の検証

## 参考リソース

### 公式ドキュメント

- [Claude Code Documentation](https://code.claude.com/docs)
- [Settings Reference](https://code.claude.com/docs/en/settings)
- [CLAUDE.md Guide](https://claude.com/blog/using-claude-md-files)
- [Skills Documentation](https://code.claude.com/docs/en/skills)
- [Subagents Documentation](https://code.claude.com/docs/en/sub-agents)
- [Slash Commands](https://code.claude.com/docs/en/slash-commands)

### コミュニティリソース

- [Claude Code Showcase](https://github.com/ChrisWiles/claude-code-showcase)
- [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code)
- [Claude Code Settings](https://github.com/feiskyer/claude-code-settings)

## 環境情報

- **OS**: macOS (Darwin 24.6.0)
- **Claude Code Version**: Latest (2026)
- **Model**: Claude Sonnet 4.5 (claude-sonnet-4-5-20250929)

## ライセンス

このリポジトリは学習・研究目的で作成されています。
設定テンプレートは自由に使用・改変してください。

## 貢献

このリポジトリは個人的な調査目的ですが、改善提案や新しい発見があればissueやPRを歓迎します。

---

**更新日**: 2026-01-20
**作成者**: <実際のディレクトリのパス>.589
