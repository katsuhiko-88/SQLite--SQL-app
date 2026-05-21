import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


# =========================
# ① 設定ゾーン
# =========================

DB_PATH = Path("sample_factory.db")


# =========================
# ② SQLite接続
# =========================

def get_connection():
    """
    SQLiteデータベースに接続する関数
    DBファイルがなければ自動作成される
    """
    conn = sqlite3.connect(DB_PATH)
    return conn


# =========================
# ③ サンプルDB作成
# =========================

def init_database():
    """
    初回起動時にサンプルテーブルを作成する
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        material TEXT NOT NULL,
        shape TEXT NOT NULL,
        size1 REAL,
        size2 REAL,
        length REAL,
        weight REAL,
        stock_qty INTEGER
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]

    if count == 0:
        sample_data = [
            ("SUS304", "丸棒", 10, None, 3000, 12.5, 5),
            ("SUS304", "板", 100, 5, 2000, 25.0, 2),
            ("SS400", "丸棒", 20, None, 4000, 30.0, 10),
            ("SS400", "角材", 50, 50, 1500, 18.5, 1),
            ("A5052", "板", 200, 10, 2500, 15.0, 8),
            ("S45C", "丸棒", 30, None, 3500, 40.0, 3),
        ]

        cursor.executemany("""
        INSERT INTO products
        (material, shape, size1, size2, length, weight, stock_qty)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_data)

    conn.commit()
    conn.close()


# =========================
# ④ テーブル一覧取得
# =========================

def get_table_list():
    conn = get_connection()

    query = """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


# =========================
# ⑤ テーブル構造取得
# =========================

def get_table_schema(table_name):
    conn = get_connection()

    query = f"PRAGMA table_info({table_name})"
    df = pd.read_sql_query(query, conn)

    conn.close()
    return df


# =========================
# ⑥ SQL実行
# =========================

def execute_sql(sql):
    """
    入力されたSQLを実行する関数

    SELECT系 → DataFrameで結果を返す
    INSERT / UPDATE / DELETE / CREATE系 → 実行結果メッセージを返す
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(sql)

        # SELECTのように結果が返るSQL
        if cursor.description is not None:
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame(rows, columns=columns)
            conn.close()
            return "select", df

        # INSERT / UPDATE / DELETE / CREATEなど
        else:
            conn.commit()
            affected_rows = cursor.rowcount
            conn.close()
            return "message", f"SQLを実行しました。影響行数: {affected_rows}"

    except Exception as e:
        conn.close()
        return "error", str(e)


# =========================
# ⑦ Streamlit画面
# =========================

st.set_page_config(
    page_title="SQLite SQL練習アプリ",
    layout="wide"
)

init_database()

st.title("SQLite SQL練習アプリ")
st.write("Python・SQLite・Streamlitを使って、SQLコードを画面から実行できます。")


# =========================
# サイドバー：DB情報
# =========================

st.sidebar.header("データベース情報")

st.sidebar.write(f"DBファイル：`{DB_PATH}`")

table_df = get_table_list()

st.sidebar.subheader("テーブル一覧")
st.sidebar.dataframe(table_df, use_container_width=True)

selected_table = st.sidebar.selectbox(
    "テーブル構造を見る",
    table_df["name"].tolist()
)

if selected_table:
    schema_df = get_table_schema(selected_table)
    st.sidebar.subheader(f"{selected_table} の構造")
    st.sidebar.dataframe(schema_df, use_container_width=True)


# =========================
# メイン画面：SQL入力
# =========================

st.header("SQLを実行する")

default_sql = "SELECT * FROM products;"

sql = st.text_area(
    "ここにSQLを書いてください",
    value=default_sql,
    height=200
)

if st.button("SQLを実行"):
    result_type, result = execute_sql(sql)

    if result_type == "select":
        st.success("SELECT結果を表示します")
        st.dataframe(result, use_container_width=True)

    elif result_type == "message":
        st.success(result)

    elif result_type == "error":
        st.error("SQLエラーが発生しました")
        st.code(result)


# =========================
# 基本SQLの書き方
# =========================

st.divider()

st.header("基本的なSQLの書き方")

st.subheader("① 全件表示")

st.code("""
SELECT *
FROM products;
""", language="sql")

st.write("productsテーブルの全データを表示します。")


st.subheader("② 必要な列だけ表示")

st.code("""
SELECT material, shape, length, stock_qty
FROM products;
""", language="sql")

st.write("材質、形状、長さ、在庫数だけを表示します。")


st.subheader("③ 条件を指定する WHERE")

st.code("""
SELECT *
FROM products
WHERE material = 'SUS304';
""", language="sql")

st.write("材質がSUS304のデータだけを表示します。")


st.subheader("④ 数値条件で抽出")

st.code("""
SELECT *
FROM products
WHERE length <= 3000;
""", language="sql")

st.write("長さが3000以下のデータだけを表示します。")


st.subheader("⑤ 複数条件 AND")

st.code("""
SELECT *
FROM products
WHERE material = 'SUS304'
AND length <= 3000;
""", language="sql")

st.write("材質がSUS304、かつ長さが3000以下のデータを表示します。")


st.subheader("⑥ 複数条件 OR")

st.code("""
SELECT *
FROM products
WHERE material = 'SUS304'
OR material = 'SS400';
""", language="sql")

st.write("材質がSUS304またはSS400のデータを表示します。")


st.subheader("⑦ 並び替え ORDER BY")

st.code("""
SELECT *
FROM products
ORDER BY length DESC;
""", language="sql")

st.write("長さが大きい順に並び替えます。")


st.subheader("⑧ 件数制限 LIMIT")

st.code("""
SELECT *
FROM products
LIMIT 3;
""", language="sql")

st.write("先頭から3件だけ表示します。")


st.subheader("⑨ 集計 COUNT")

st.code("""
SELECT COUNT(*) AS 件数
FROM products;
""", language="sql")

st.write("productsテーブルの件数を数えます。")


st.subheader("⑩ グループ集計 GROUP BY")

st.code("""
SELECT material, SUM(length) AS 合計長さ
FROM products
GROUP BY material;
""", language="sql")

st.write("材質ごとに長さを合計します。")


st.subheader("⑪ データ追加 INSERT")

st.code("""
INSERT INTO products
(material, shape, size1, size2, length, weight, stock_qty)
VALUES
('SUS316', '丸棒', 25, NULL, 3000, 22.5, 4);
""", language="sql")

st.write("新しいデータを1件追加します。")


st.subheader("⑫ データ更新 UPDATE")

st.code("""
UPDATE products
SET stock_qty = 10
WHERE id = 1;
""", language="sql")

st.write("idが1のデータの在庫数を10に更新します。")


st.subheader("⑬ データ削除 DELETE")

st.code("""
DELETE FROM products
WHERE id = 1;
""", language="sql")

st.warning("DELETEはデータを削除するので注意してください。")


# =========================
# 学習メモ
# =========================

st.divider()

st.header("SQLの基本構造")

st.markdown("""
SQLは基本的に、以下の順番で考えると分かりやすいです。

```sql
SELECT どの列を見るか
FROM どのテーブルから
WHERE どんな条件で
GROUP BY 何ごとに集計するか
ORDER BY どの順番で並べるか
LIMIT 何件だけ表示するか""")