#!/usr/bin/env python3
"""
commit単位での分析を行うスクリプト
test_commits.jsonを読み込んでCSVファイルを出力する
"""

import json
import csv
import os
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


def extract_commit_data(commits_data):
    """
    コミットデータから必要な情報を抽出してCSV用のリストを作成
    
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
            'total_additions': commit.get('statistics', {}).get('total_additions', 0)
        }
        csv_data.append(row)
    
    return csv_data


def write_csv(csv_data, output_file_path):
    """
    CSV形式でファイルに出力
    
    Args:
        csv_data (list): CSV出力用のデータリスト
        output_file_path (str): 出力ファイルのパス
    """
    if not csv_data:
        print("出力するデータがありません")
        return
    
    fieldnames = ['commit_hash', 'timestamp', 'author_name', 'commit_type', 'message', 'total_files', 'total_additions']
    
    try:
        with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        
        print(f"CSVファイルを出力しました: {output_file_path}")
        print(f"出力したコミット数: {len(csv_data)}")
        
    except Exception as e:
        print(f"エラー: CSVファイルの書き込みに失敗しました: {e}")


def main():
    """
    メイン処理
    """
    # コマンドライン引数の解析
    parser = argparse.ArgumentParser(
        description='JSONファイルからコミット情報を読み込み、CSVファイルに出力します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用例:
  python3 commit_analyzer.py                           # デフォルトのtest_commits.jsonを使用
  python3 commit_analyzer.py input.json               # 指定したJSONファイルを使用
  python3 commit_analyzer.py input.json -o output.csv # 出力ファイル名も指定
        '''
    )
    
    parser.add_argument(
        'input_file',
        nargs='?',
        default='test_commits.json',
        help='入力JSONファイルのパス（デフォルト: test_commits.json）'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='commits_analysis.csv',
        help='出力CSVファイルのパス（デフォルト: commits_analysis.csv）'
    )
    
    args = parser.parse_args()
    
    # スクリプトのディレクトリを取得
    script_dir = Path(__file__).parent
    
    # 入力ファイルのパス（相対パスの場合はスクリプトディレクトリを基準とする）
    input_file = Path(args.input_file)
    if not input_file.is_absolute():
        input_file = script_dir / input_file
    
    # 出力ファイルのパス（相対パスの場合はスクリプトディレクトリを基準とする）
    output_file = Path(args.output)
    if not output_file.is_absolute():
        output_file = script_dir / output_file
    
    print(f"入力ファイル: {input_file}")
    print(f"出力ファイル: {output_file}")
    
    # JSONファイルを読み込み
    commits_data = load_commits_json(input_file)
    if commits_data is None:
        return
    
    # コミットデータを抽出
    csv_data = extract_commit_data(commits_data)
    
    # CSVファイルに出力
    write_csv(csv_data, output_file)


if __name__ == '__main__':
    main()
