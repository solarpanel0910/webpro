"""MariaDB に接続するための共通関数。

このファイルは starter では完成済みです。
app.py から select(), select_one(), execute() を呼び出して使います。
授業では、それぞれが何をしているか確認します。
"""

import pymysql
import db_config


def connect():
    """MariaDB への connection を作って返す。"""
    return pymysql.connect(
        host=db_config.HOST,
        user=db_config.USER,
        password=db_config.PASSWORD,
        database=db_config.DATABASE,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def select(sql, params=()):
    """SELECT を実行し、すべての row を list of dict で返す。"""
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
        return rows
    finally:
        conn.close()


def select_one(sql, params=()):
    """SELECT の最初の1 row を返す。0件なら None。"""
    rows = select(sql, params)
    return None if len(rows) == 0 else rows[0]


def execute(sql, params=()):
    """INSERT / UPDATE など DB を変更する SQL を実行する。"""
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
