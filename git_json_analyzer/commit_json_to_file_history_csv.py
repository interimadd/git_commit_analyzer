#!/usr/bin/env python3
"""
ファイル履歴分析を行うスクリプト
test_commits.jsonを読み込んで、ファイルごとのコミット履歴をCSVファイルに出力する
"""

import json
import csv
import argparse
from pathlib import Path
from commit_description_to_csv import extract_commit_type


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
    
    fieldnames = ['filename', 'timestamp', 'author_name', 'message', 'additions', 'deletions', 'commit_type']
    
    try:
        with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(csv_data)
        
        print(f"CSVファイルを出力しました: {output_file_path}")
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
        description='JSONファイルからコミット情報を読み込み、ファイルごとの履歴をCSVファイルに出力します',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用例:
  python3 commit_json_to_file_history_csv.py                           # デフォルトのtest_commits.jsonを使用
  python3 commit_json_to_file_history_csv.py input.json               # 指定したJSONファイルを使用
  python3 commit_json_to_file_history_csv.py input.json -o output.csv # 出力ファイル名も指定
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
        default='file_history.csv',
        help='出力CSVファイルのパス（デフォルト: file_history.csv）'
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
    
    # ファイル履歴データを抽出
    csv_data = extract_file_history_data(commits_data)
    
    # CSVファイルに出力
    write_csv(csv_data, output_file)


if __name__ == '__main__':
    main()
