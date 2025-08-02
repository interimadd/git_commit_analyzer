# Git Commit Analyzer

Gitのcommitログから必要な情報を抽出し、JSON形式で出力するPythonスクリプトです。

## 機能

- Gitリポジトリのcommitログを解析
- 以下の情報を抽出：
  - コミットハッシュ（SHA）
  - タイムスタンプ
  - Author名・メールアドレス
  - コミットメッセージ
  - 変更ファイル情報（ファイル名、追加行数、削除行数、変更タイプ）
  - 統計情報（総変更ファイル数、総追加/削除行数）
- JSON形式での構造化された出力
- 日時範囲指定、commit数制限などの柔軟なフィルタリング

## 必要環境

- Python 3.8以上
- Git（システムにインストール済み）

## インストール

### uvを使用した環境構築（推奨）

```bash
# リポジトリをクローン
git clone <repository-url>
cd git_commit_analyzer

# uvで仮想環境を作成・依存関係をインストール
uv venv
source .venv/bin/activate  # Linux/macOS
# または
.venv\Scripts\activate     # Windows

uv pip install -e ".[dev]"
```

### pipを使用した環境構築

```bash
# リポジトリをクローン
git clone <repository-url>
cd git_commit_analyzer

# 仮想環境を作成
python -m venv venv
source venv/bin/activate   # Linux/macOS
# または
venv\Scripts\activate      # Windows

# 依存関係をインストール
pip install -e ".[dev]"
```

## 使用方法

### 基本的な使用法

```bash
# 現在のディレクトリのGitリポジトリを解析
python git_log_to_json/main.py .

# 指定したリポジトリを解析
python git_log_to_json/main.py /path/to/repository

# 出力ファイルを指定
python git_log_to_json/main.py /path/to/repository --output analysis_result.json
```

### オプション

```bash
# ヘルプを表示
python git_log_to_json/main.py --help

# 最新100件のcommitのみを解析
python git_log_to_json/main.py /path/to/repo --limit 100

# 日時範囲を指定
python git_log_to_json/main.py /path/to/repo --since "2024-01-01" --until "2024-12-31"

# 詳細ログを出力
python git_log_to_json/main.py /path/to/repo --verbose

# リポジトリ統計のみを表示（JSON出力なし）
python git_log_to_json/main.py /path/to/repo --stats-only
```

### コマンドライン引数

| 引数 | 説明 | デフォルト |
|------|------|-----------|
| `repo_path` | 解析対象のGitリポジトリパス（必須） | - |
| `-o, --output` | 出力JSONファイルパス | `commits.json` |
| `-l, --limit` | 取得するcommit数の上限 | 無制限 |
| `--since` | 開始日時（ISO 8601形式） | - |
| `--until` | 終了日時（ISO 8601形式） | - |
| `-v, --verbose` | 詳細ログ出力 | False |
| `--stats-only` | 統計情報のみ表示 | False |
| `--version` | バージョン情報表示 | - |

## 出力形式

出力されるJSONファイルの構造：

```json
{
  "repository_info": {
    "path": "/path/to/repository",
    "analyzed_at": "2024-01-01T12:00:00.000000",
    "total_commits": 100
  },
  "commits": [
    {
      "commit_hash": "abc123def456...",
      "timestamp": "2024-01-01T10:00:00+00:00",
      "author": {
        "name": "John Doe",
        "email": "john@example.com"
      },
      "message": "Fix bug in user authentication",
      "statistics": {
        "total_files": 3,
        "total_additions": 25,
        "total_deletions": 10
      },
      "files": [
        {
          "filename": "src/auth.py",
          "additions": 15,
          "deletions": 5,
          "change_type": "modified"
        },
        {
          "filename": "tests/test_auth.py",
          "additions": 10,
          "deletions": 0,
          "change_type": "added"
        },
        {
          "filename": "docs/auth.md",
          "additions": 0,
          "deletions": 5,
          "change_type": "deleted"
        }
      ]
    }
  ]
}
```

### 変更タイプ

- `added`: 新規追加されたファイル
- `deleted`: 削除されたファイル
- `modified`: 修正されたファイル
- `unchanged`: 変更なし（バイナリファイルなど）

## 開発

### テストの実行

```bash
# 全テストを実行
pytest

# カバレッジ付きでテスト実行
pytest --cov=src

# 詳細出力でテスト実行
pytest -v
```

### コードフォーマット

```bash
# ruffでフォーマット
ruff format .

# ruffでリント
ruff check .
```

### プロジェクト構造

```
git_commit_analyzer/
├── git_log_to_json/        # メインアプリケーション
│   ├── src/                # メインソースコード
│   │   ├── __init__.py
│   │   ├── analyzer.py     # GitCommitAnalyzerクラス
│   │   ├── models.py       # データモデル
│   │   └── utils.py        # ユーティリティ関数
│   ├── tests/              # テストコード
│   │   ├── __init__.py
│   │   ├── test_analyzer.py
│   │   ├── test_models.py
│   │   └── test_utils.py
│   └── main.py             # エントリーポイント
├── docs/                   # ドキュメント
│   └── design.md           # 設計書
├── pyproject.toml          # プロジェクト設定
└── README.md               # このファイル
```

## 使用例

### 基本的な解析

```bash
# 現在のプロジェクトを解析
python git_log_to_json/main.py . --output my_commits.json

# 結果の確認
cat my_commits.json | jq '.repository_info'
```

### 期間を指定した解析

```bash
# 2024年のcommitのみを解析
python git_log_to_json/main.py /path/to/repo \
  --since "2024-01-01" \
  --until "2024-12-31" \
  --output commits_2024.json
```

### 最新のcommitのみを解析

```bash
# 最新10件のcommitを解析
python git_log_to_json/main.py /path/to/repo --limit 10 --verbose
```

## トラブルシューティング

### よくある問題

1. **"Invalid Git repository" エラー**
   - 指定したパスがGitリポジトリでない場合に発生
   - `git status`でリポジトリの状態を確認してください

2. **"Permission denied" エラー**
   - ファイルの書き込み権限がない場合に発生
   - 出力ディレクトリの権限を確認してください

3. **日時形式エラー**
   - `--since`や`--until`の日時形式が正しくない場合に発生
   - ISO 8601形式（例：`2024-01-01`、`2024-01-01T10:00:00`）を使用してください

### ログの確認

詳細なログを確認するには`--verbose`オプションを使用してください：

```bash
python git_log_to_json/main.py /path/to/repo --verbose
```

## ライセンス

MIT License

## 貢献

プルリクエストやイシューの報告を歓迎します。

## 更新履歴

### v1.0.0
- 初回リリース
- 基本的なcommit解析機能
- JSON出力機能
- コマンドライン引数サポート