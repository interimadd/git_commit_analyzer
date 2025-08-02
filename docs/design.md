# Git Commit Log Analyzer 設計書

## 1. 要件定義書

### 1.1 目的
Gitのcommitログから必要な情報を抽出し、JSON形式で出力するPythonスクリプトを作成する。

### 1.2 機能要件

#### 1.2.1 抽出対象情報
- **基本情報**
  - コミットハッシュ（SHA）
  - タイムスタンプ（ISO 8601形式）
  - Author名
  - Authorメールアドレス
  - コミットメッセージ

- **変更ファイル情報**
  - ファイル名（パス含む）
  - 削除行数
  - 追加行数
  - 変更タイプ（追加/削除/修正/リネーム）

- **統計情報**
  - 総変更ファイル数
  - 総追加行数
  - 総削除行数

#### 1.2.2 出力形式
- JSON形式での出力
- 複数のcommitを配列として出力
- 構造化されたデータ形式

### 1.3 非機能要件
- Python 3.8以上での動作
- 大量のcommitログに対する効率的な処理
- エラーハンドリングの実装
- ログ出力機能

## 2. 設計書

### 2.1 概略設計

#### 2.1.1 アーキテクチャ
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Git Repository │───▶│  Commit Analyzer │───▶│   JSON Output   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

#### 2.1.2 処理フロー
```mermaid
flowchart TD
    A[開始] --> B[引数解析]
    B --> C[Gitリポジトリ存在確認]
    C --> D{リポジトリ有効?}
    D -->|No| E[エラー終了]
    D -->|Yes| F[Gitログ取得]
    F --> G[コミット情報解析]
    G --> H[ファイル変更情報取得]
    H --> I[JSON形式変換]
    I --> J[出力]
    J --> K[終了]
```

### 2.2 機能設計

#### 2.2.1 実装方式の比較

| 方式 | メリット | デメリット | 採用判定 |
|------|----------|------------|----------|
| git logコマンド実行 | 軽量、依存関係なし | パース処理が複雑 | ○ |
| GitPythonライブラリ | 高機能、使いやすい | 外部依存関係 | △ |
| pygit2ライブラリ | 高性能 | インストールが複雑 | × |

**採用方式**: `git log`コマンドを`subprocess`で実行する方式

#### 2.2.2 gitコマンド仕様

```bash
# 基本情報取得
git log --pretty=format:'%H|%ai|%an|%ae|%s' --numstat

# 詳細情報取得（ファイル変更情報含む）
git log --pretty=format:'COMMIT:%H|%ai|%an|%ae|%s' --numstat --name-status
```

### 2.3 クラス構成

#### 2.3.1 クラス図
```mermaid
classDiagram
    class GitCommitAnalyzer {
        -repo_path: str
        -logger: Logger
        +__init__(repo_path: str)
        +analyze_commits(limit: int, since: str, until: str) List[CommitInfo]
        +export_to_json(commits: List[CommitInfo], output_path: str) bool
        -_execute_git_command(command: List[str]) str
        -_parse_commit_log(log_output: str) List[CommitInfo]
    }
    
    class CommitInfo {
        +commit_hash: str
        +timestamp: str
        +author_name: str
        +author_email: str
        +message: str
        +files: List[FileChange]
        +total_files: int
        +total_additions: int
        +total_deletions: int
        +to_dict() dict
    }
    
    class FileChange {
        +filename: str
        +additions: int
        +deletions: int
        +change_type: str
        +to_dict() dict
    }
    
    GitCommitAnalyzer --> CommitInfo
    CommitInfo --> FileChange
```

#### 2.3.2 主要クラス詳細

**GitCommitAnalyzer**
- Gitリポジトリからcommit情報を抽出するメインクラス
- subprocessを使用してgitコマンドを実行
- 取得したログをパースしてCommitInfoオブジェクトに変換

**CommitInfo**
- 1つのcommitの情報を格納するデータクラス
- JSON出力用のto_dict()メソッドを提供

**FileChange**
- ファイル変更情報を格納するデータクラス
- 追加/削除行数、変更タイプを管理

### 2.4 データ構造設計

#### 2.4.1 JSON出力形式
```json
{
  "repository_info": {
    "path": "/path/to/repo",
    "analyzed_at": "2024-01-01T12:00:00Z",
    "total_commits": 100
  },
  "commits": [
    {
      "commit_hash": "abc123...",
      "timestamp": "2024-01-01T10:00:00Z",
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
        }
      ]
    }
  ]
}
```

## 3. 実装計画

### 3.1 ディレクトリ構成
```
git_commit_analyzer/
├── git_log_to_json/         # メインアプリケーション
│   ├── src/
│   │   ├── __init__.py
│   │   ├── analyzer.py      # GitCommitAnalyzer
│   │   ├── models.py        # CommitInfo, FileChange
│   │   └── utils.py         # ユーティリティ関数
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_analyzer.py
│   │   ├── test_models.py
│   │   └── test_utils.py
│   └── main.py              # エントリーポイント
├── docs/
│   └── design.md
├── pyproject.toml          # 依存関係管理
└── README.md
```

### 3.2 実装順序
1. データモデル（CommitInfo, FileChange）の実装
2. GitCommitAnalyzerクラスの基本機能実装
3. gitコマンド実行とパース機能の実装
4. JSON出力機能の実装
5. コマンドライン引数処理の実装
6. エラーハンドリングとログ機能の追加
7. テストコードの作成

### 3.3 使用技術・ライブラリ
- **標準ライブラリ**
  - subprocess: gitコマンド実行
  - json: JSON出力
  - argparse: コマンドライン引数解析
  - logging: ログ出力
  - datetime: 日時処理
  - pathlib: パス操作

- **外部ライブラリ（最小限）**
  - pytest: テスト実行
  - ruff: コードフォーマット・リント

### 3.4 コマンドライン仕様
```bash
# 基本使用法
python git_log_to_json/main.py /path/to/repo

# オプション指定
python git_log_to_json/main.py /path/to/repo --output commits.json --limit 100 --since "2024-01-01" --until "2024-12-31"

# ヘルプ表示
python git_log_to_json/main.py --help
```

#### 3.4.1 引数仕様
- `repo_path`: 分析対象のGitリポジトリパス（必須）
- `--output, -o`: 出力ファイルパス（デフォルト: commits.json）
- `--limit, -l`: 取得するcommit数の上限（デフォルト: 無制限）
- `--since`: 開始日時（ISO 8601形式）
- `--until`: 終了日時（ISO 8601形式）
- `--verbose, -v`: 詳細ログ出力
- `--help, -h`: ヘルプ表示

## 4. テスト計画

### 4.1 テスト方針
- 単体テスト: 各クラス・メソッドの動作確認
- 統合テスト: gitコマンド実行からJSON出力までの一連の流れ
- エラーケーステスト: 不正な入力やgitコマンドエラーの処理

### 4.2 テストケース
1. **GitCommitAnalyzer**
   - 正常なリポジトリでのcommit情報取得
   - 存在しないリポジトリでのエラーハンドリング
   - 空のリポジトリでの処理

2. **CommitInfo/FileChange**
   - データの正常な格納・取得
   - JSON変換の正確性

3. **統合テスト**
   - 実際のGitリポジトリを使用した全体動作確認
   - 大量データでの性能確認

## 5. 運用・保守

### 5.1 ログ出力
- INFO: 処理開始・終了、進捗情報
- WARNING: 軽微な問題（一部ファイルの解析失敗など）
- ERROR: 重大な問題（gitコマンドエラー、出力失敗など）

### 5.2 エラーハンドリング
- Gitリポジトリの存在確認
- gitコマンドの実行エラー処理
- ファイル出力エラーの処理
- 不正なcommitデータの処理

### 5.3 拡張性
- 新しい抽出項目の追加が容易な設計
- 出力形式の変更（CSV、XMLなど）への対応
- フィルタリング機能の追加