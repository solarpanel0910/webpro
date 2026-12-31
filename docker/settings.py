"""Docker内の接続設定。ローカル用のdb_config.pyは使用しない。"""
from pathlib import Path

HOST = "db"
USER = "webapp"
DATABASE = "webprog"
PASSWORD = Path("/run/book-secret/password").read_text().strip()
