# SQLite SQL練習アプリ

Python、SQLite、Streamlitを使ったSQL学習用アプリです。

## 概要

工場の在庫データを想定したサンプルデータベースを自動作成し、ブラウザ上でSQLを入力・実行できます。

## 使用技術

- Python
- SQLite
- pandas
- Streamlit

## 主な機能

- SQLiteデータベースの自動作成
- productsテーブルの自動作成
- SQLの実行
- SELECT結果を表形式で表示
- INSERT / UPDATE / DELETE の実行
- テーブル一覧の表示
- テーブル構造の確認
- SQL基本文法の学習メモ表示

## 実行方法

必要ライブラリをインストールします。

```bash
pip install -r requirements.txt



アプリを起動します。
streamlit run app.py

Windowsの場合は、以下のファイルをダブルクリックして起動できます。
start_app.bat


注意事項

このアプリはSQL学習用です。
重要なデータベースや本番環境には接続しないでください。