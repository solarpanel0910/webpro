from flask import Flask, render_template, request, redirect, url_for
from db import select, select_one, execute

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

@app.route("/books/new")
def book_new():
    book = {
        "title": "",
        "author": "",
        "genre": "",
        "status": "want_to_read",
        "cover_image": "",
        "finished_date": "",
        "review": "",
        "quote": "",
    }

    return render_template(
        "book_form.html",
        book=book,
        error=None,
    )

@app.route("/books/create", methods=["POST"])
def book_create():
    book = {
        "title": request.form.get("title", "").strip(),
        "author": request.form.get("author", "").strip(),
        "genre": request.form.get("genre", "").strip(),
        "status": request.form.get("status", "").strip(),
        "cover_image": request.form.get("cover_image", "").strip(),
        "finished_date": request.form.get("finished_date", "").strip(),
        "review": request.form.get("review", "").strip(),
        "quote": request.form.get("quote", "").strip(),
    }

    if book["title"] == "":
        return render_template(
            "book_form.html",
            book=book,
            error="タイトルを入力してください。",
        ), 400

    if book["status"] not in ["want_to_read", "reading", "finished"]:
        return render_template(
            "book_form.html",
            book=book,
            error="読書状況を選んでください。",
        ), 400

    execute(
    "INSERT INTO books "
    "(title, author, genre, status, cover_image, finished_date, review, quote) "
    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
    (
        book["title"],
        book["author"],
        book["genre"],
        book["status"],
        book["cover_image"],
        book["finished_date"] or None,
        book["review"],
        book["quote"],
    ),
)

    return redirect(url_for("books"))

@app.route("/books/<int:book_id>")
def book_detail(book_id):
    book = select_one(
        "SELECT id, title, author, genre, status, cover_image, "
        "finished_date, review, quote, created_at "
        "FROM books WHERE id = %s",
        (book_id,),
    )

    if book is None:
        return "指定された本はありません。", 404

    return render_template(
        "book_detail.html",
        book=book,
    )