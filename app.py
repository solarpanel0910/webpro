from flask import Flask, render_template, request, redirect, url_for
from db import select

app = Flask(__name__)

# 新規登録formを最初に表示するときに使う空のdata
EMPTY_BOOK = {
    "id": "",
    "title": "",
    "author": "",
    "genre": "",
    "status": "",
    "cover_image": "",
    "finished_date": "",
    "review": "",
    "quote": "",
    "created_at": "",
}

@app.route("/")
def home():
  return redirect(url_for("books"))

@app.route("/books")
def books():
    rows = select(
        "SELECT id, title, author, genre, status "
        "FROM books ORDER BY id"
    )
    
    return render_template(
        "books.html",
        books=rows,
    )

@app.route("/books")
def books():
    q = request.args.get("q", "").strip()

    if q == "":
        rows = select(
            "SELECT id, title, author, genre, status "
            "FROM books ORDER BY id"
        )
    else:
        keyword = "%" + q + "%"

        rows = select(
            "SELECT id, title, author, genre, status "
            "FROM books "
            "WHERE title LIKE %s OR author LIKE %s "
            "ORDER BY id",
            (keyword, keyword),
        )

    return render_template(
        "books.html",
        books=rows,
        q=q,
    )