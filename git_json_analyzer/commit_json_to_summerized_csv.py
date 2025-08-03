#!/usr/bin/env python3
"""
コミット分析統合スクリプト
JSONファイルからコミット情報を読み込み、コミット単位またはファイル履歴単位でCSVファイルに出力する
"""

import json
import csv
import argparse
import re
from pathlib import Path


def load_commits_json(json_file_path):
    """
    JSONファイルからコミット情報を読み込む
    
    Args:
        json_file_path (str): JSONファイルのパス
        
    Returns:
        dict: コミット情報を含む辞書
    """
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"エラー: ファイル '{json_file_path}' が見つかりません")
        return None
    except json.JSONDecodeError as e:
        print(f"エラー: JSONの解析に失敗しました: {e}")
        return None


def extract_commit_type(commit_message):
    """
    コミットメッセージからコミットタイプを抽出する
    
    Args:
        commit_message (str): コミットメッセージ
        
    Returns:
        str: 抽出されたコミットタイプ（見つからない場合は'other'）
    """
    if not commit_message:
        return 'other'
    
    # 一般的なコミットタイプのパターン（Conventional Commitsに基づく）
    commit_types = [
        'feat', 'feature',
        'fix', 'bugfix',
        'docs', 'doc', 'documentation',
        'style', 'format',
        'refactor', 'refactoring',
        'test', 'tests',
        'chore', 'build', 'ci',
        'perf', 'performance',
        'revert',
        'merge',
        'initial', 'init'
    ]
    
    # メッセージの最初の部分からコミットタイプを抽出
    # パターン1: "type:" または "type(" の形式
    pattern = r'^([a-zA-Z]+)[:(\s]'
    match = re.match(pattern, commit_message.strip())
    
    if match:
        extracted_type = match.group(1).lower()
        if extracted_type in commit_types:
            return extracted_type
    
    # パターン2: メッセージに含まれるキーワードから判定
    message_lower = commit_message.lower()
    for commit_type in commit_types:
        if commit_type in message_lower:
            return commit_type
    
    return 'other'


def extract_commit_summary_data(commits_data):
    """
    コミットデータから要約情報を抽出してCSV用のリストを作成（コミット単位）
    
    Args:
        commits_data (dict): JSONから読み込んだコミット情報
        
    Returns:
        list: CSV出力用のデータリスト
    """
    csv_data = []
    
    if not commits_data or 'commits' not in commits_data:
        return csv_data
    
    for commit in commits_data['commits']:
        message = commit.get('message', '')
        row = {
            'commit_hash': commit.get('commit_hash', ''),
            'timestamp': commit.get('timestamp', ''),
            'author_name': commit.get('author', {}).get('name', ''),
            'commit_type': extract_commit_type(message),
            'message': message,
            'total_files': commit.get('statistics', {}).get('total_files', 0),
            'total_additions': commit.get('statistics', {}).get('total_additions', 0),
            'total_deletions': commit.get('statistics', {}).get('total_deletions', 0)
        }
        csv_data.append(row)
    
    return csv_data


def extract_file_history_data(commits_data):
    """
    コミットデータからファイルごとの履歴情報を抽出してCSV用のリストを作成
    
    Args:
        commits_data (dict): JSONから読み込んだコミット情報
        
    Returns:
        list: CSV出力用のデータリスト（filename, timestampでソート済み）
    """
    file_history_data = []
    
    if not commits_data or 'commits' not in commits_data:
        return file_history_data
    
    for commit in commits_data['commits']:
        commit_hash = commit.get('commit_hash', '')
        timestamp = commit.get('timestamp', '')
        author_name = commit.get('author', {}).get('name', '')
        message = commit.get('message', '')
        commit_type = extract_commit_type(message)
        
        # 各ファイルの変更情報を処理
        files = commit.get('files', [])
        for file_info in files:
            filename = file_info.get('filename', '')
            additions = file_info.get('additions', 0)
            deletions = file_info.get('deletions', 0)
            
            row = {
                'filename': filename,
                'commit_hash': commit_hash,
                'timestamp': timestamp,
                'author_name': author_name,
                'message': message,
                'additions': additions,
                'deletions': deletions,
                'commit_type': commit_type
            }
            file_history_data.append(row)
    
    # filename, timestampでソート
    file_history_data.sort(key=lambda x: (x['filename'], x['timestamp']))
    
    return file_history_data


def write_commit_summary_csv(csv_data, output_file_path):
    """
    コミット要約データをCSV形式でファイルに出力
    
    Args:
        csv_data (list): CSV出力用のデータリスト
        output_file_path (str): 出力ファイルのパス
    """
    if not csv_data:
        print("出力するデータがありません")
        return
    
    fieldnames = ['commit_hash', 'timestamp', 'author_name', 'commit_type', 'message', 
                  'total_files', 'total_additions', 'total_deletions']
    
    try:
        with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        
        print(f"コミット要約CSVファイルを出力しました: {output_file_path}")
        print(f"出力したコミット数: {len(csv_data)}")
        
        # コミットタイプの統計も表示
        commit_types = {}
        for row in csv_data:
            commit_type = row['commit_type']
            commit_types[commit_type] = commit_types.get(commit_type, 0) + 1
        
        print("コミットタイプ別統計:")
        for commit_type, count in sorted(commit_types.items()):
            print(f"  {commit_type}: {count}")
        
    except Exception as e:
        print(f"エラー: CSVファイルの書き込みに失敗しました: {e}")


def write_file_history_csv(csv_data, output_file_path):
    """
    ファイル履歴データをCSV形式でファイルに出力
    
    Args:
        csv_data (list): CSV出力用のデータリスト
        output_file_path (str): 出力ファイルのパス
    """
    if not csv_data:
        print("出力するデータがありません")
        return
    
    fieldnames = ['filename', 'commit_hash', 'timestamp', 'author_name', 'message', 
                  'additions', 'deletions', 'commit_type']
    
    try:
        with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        
        print(f"ファイル履歴CSVファイルを出力しました: {output_file_path}")
        print(f"出力したファイル変更履歴数: {len(csv_data)}")
        
        # ファイル数の統計も表示
        unique_files = set(row['filename'] for row in csv_data)
        print(f"対象ファイル数: {len(unique_files)}")
        
    except Exception as e:
        print(f"エラー: CSVファイルの書き込みに失敗しました: {e}")


def main():
    """
    メイン処理
    """
    # コマンドライン引数の解析
    parser = argparse.ArgumentParser(
        description='JSONファイルからコミット情報を読み込み、コミット要約とファイル履歴の両方のCSVファイルを出力します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
出力ファイル:
  commits_analysis.csv : コミット単位の要約分析
  file_history.csv     : ファイルごとの履歴分析

使用例:
  python3 commit_json_to_summerized_csv.py                        # デフォルトのsample_commits.jsonを使用
  python3 commit_json_to_summerized_csv.py input.json            # 指定したJSONファイルを使用
  python3 commit_json_to_summerized_csv.py input.json --output-dir results/  # 出力ディレクトリを指定
        '''
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        default='sample_commits.json',
        help='入力JSONファイルのパス（デフォルト: sample_commits.json）'
    )
    
    parser.add_argument(
        '--output-dir',
        help='出力ディレクトリのパス（未指定時はスクリプトのディレクトリ）'
    )
    
    args = parser.parse_args()
    
    # スクリプトのディレクトリを取得
    script_dir = Path(__file__).parent
    
    # 入力ファイルのパス（相対パスの場合はスクリプトディレクトリを基準とする）
    input_file = Path(args.input_file)
    if not input_file.is_absolute():
        input_file = script_dir / input_file
    
    # 出力ディレクトリのパス決定
    if args.output_dir:
        output_dir = Path(args.output_dir)
        if not output_dir.is_absolute():
            output_dir = script_dir / output_dir
        # ディレクトリが存在しない場合は作成
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = script_dir
    
    # 出力ファイルのパス
    commits_analysis_file = output_dir / 'commits_analysis.csv'
    file_history_file = output_dir / 'file_history.csv'
    
    print(f"入力ファイル: {input_file}")
    print(f"出力ディレクトリ: {output_dir}")
    print(f"コミット要約出力ファイル: {commits_analysis_file}")
    print(f"ファイル履歴出力ファイル: {file_history_file}")
    
    # JSONファイルを読み込み
    commits_data = load_commits_json(input_file)
    if commits_data is None:
        return
    
    print("\n=== コミット要約分析を実行中 ===")
    # コミット要約分析
    summary_csv_data = extract_commit_summary_data(commits_data)
    write_commit_summary_csv(summary_csv_data, commits_analysis_file)
    
    print("\n=== ファイル履歴分析を実行中 ===")
    # ファイル履歴分析
    history_csv_data = extract_file_history_data(commits_data)
    write_file_history_csv(history_csv_data, file_history_file)
    
    print(f"\n=== 分析完了 ===")
    print(f"両方のCSVファイルが正常に出力されました。")
    print(f"- コミット要約: {commits_analysis_file}")
    print(f"- ファイル履歴: {file_history_file}")


if __name__ == '__main__':
    main()
