from flask import Flask, render_template, request, redirect, url_for
from db import select, select_one, execute
import os
from uuid import uuid4
from werkzeug.utils import secure_filename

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
    status = request.args.get("status", "").strip()

    conditions = []
    params = []

    # タイトルまたは著者名で検索する
    if q != "":
        conditions.append("(title LIKE %s OR author LIKE %s)")
        keyword = "%" + q + "%"
        params.append(keyword)
        params.append(keyword)

    # 読書状況で絞り込む
    if status != "":
        conditions.append("status = %s")
        params.append(status)

    sql = (
        "SELECT id, title, author, genre, status, cover_image "
        "FROM books"
    )

    # 検索条件があればWHEREを追加する
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY id"

    rows = select(sql, tuple(params))

    return render_template(
        "books.html",
        books=rows,
        q=q,
        status=status,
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
        "cover_image": "",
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
        
    if (
        len(book["title"]) > 200
        or len(book["author"]) > 200
        or len(book["genre"]) > 100
    ):
        return render_template(
            "book_form.html",
            book=book,
            error="タイトル・著者は200文字以内、ジャンルは100文字以内で入力してください。",
        ), 400

    if book["status"] not in ["want_to_read", "reading", "finished"]:
        return render_template(
            "book_form.html",
            book=book,
            error="読書状況を選んでください。",
        ), 400
    
    cover_file = request.files.get("cover_file")

    if cover_file and cover_file.filename:
        filename = secure_filename(cover_file.filename)
        extension = os.path.splitext(filename)[1].lower()

        if extension not in [".jpg", ".jpeg", ".png", ".gif"]:
            return render_template(
                "book_form.html",
                book=book,
                error="表紙画像は JPG、PNG、GIF を選んでください。",
            ), 400

        # 元の名前に関係なく、一意のファイル名を付ける
        # .hex()を付けないと結合ができない
        saved_name = uuid4().hex + extension

        # static/covers がなければ作る
        covers_dir = os.path.join(app.root_path, "static", "covers")
        os.makedirs(covers_dir, exist_ok=True)

        cover_file.save(os.path.join(covers_dir, saved_name))

        # データベースにはstaticからの相対パスを保存する
        book["cover_image"] = "covers/" + saved_name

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

@app.route("/books/summary")
def book_summary():
    # ジャンル別の冊数
    rows = select(
        "SELECT genre, COUNT(*) AS book_count "
        "FROM books "
        "GROUP BY genre "
        "ORDER BY genre"
    )

    # 読書状況別の冊数
    status_rows = select(
        "SELECT status, COUNT(*) AS book_count "
        "FROM books "
        "GROUP BY status"
    )

    # 本がない状態でも0を表示できるようにする
    counts = {
        "want_to_read": 0,
        "reading": 0,
        "finished": 0,
    }

    total = 0

    for row in status_rows:
        total += row["book_count"]

        if row["status"] in counts:
            counts[row["status"]] = row["book_count"]

    return render_template(
        "summary.html",
        rows=rows,
        counts=counts,
        total=total,
    )

@app.route("/books/<int:book_id>/edit")
def book_edit(book_id):
    book = select_one(
        "SELECT id, title, author, genre, status, finished_date, review, quote "
        "FROM books WHERE id = %s",
        (book_id,),
    )

    if book is None:
        return "指定された本はありません。", 404

    return render_template(
        "book_edit.html",
        book=book,
    )

@app.route("/books/<int:book_id>/update", methods=["POST"])
def book_update(book_id):
    # 更新する本が存在するか確認する
    old_book = select_one(
        "SELECT id, status, cover_image FROM books WHERE id = %s",
        (book_id,),
    )

    if old_book is None:
        return "指定された本はありません。", 404

    # 編集画面から入力内容を受け取る
    book = {
        "id": book_id,
        "title": request.form.get("title", "").strip(),
        "author": request.form.get("author", "").strip(),
        "genre": request.form.get("genre", "").strip(),
        "status": request.form.get("status", "").strip(),
        "finished_date": request.form.get("finished_date", "").strip(),
        "review": request.form.get("review", "").strip(),
        "quote": request.form.get("quote", "").strip(),
    }

    if book["title"] == "":
        return render_template(
            "book_edit.html",
            book=book,
            error="タイトルを入力してください。",
        ), 400
    
    if (
        len(book["title"]) > 200
        or len(book["author"]) > 200
        or len(book["genre"]) > 100
    ):
        return render_template(
            "book_edit.html",
            book=book,
            error="タイトル・著者は200文字以内、ジャンルは100文字以内で入力してください。",
        ), 400

    # 既存の状態が選択肢以外でも、そのまま保存できるようにする
    allowed_statuses = [
        "want_to_read",
        "reading",
        "finished",
        old_book["status"],
    ]

    if book["status"] not in allowed_statuses:
        return render_template(
            "book_edit.html",
            book=book,
            error="読書状況を選んでください。",
        ), 400
    
    # 新しい画像を選ばなければ、今の保存先を使う
    cover_image = old_book["cover_image"]
    cover_file = request.files.get("cover_file")

    if cover_file and cover_file.filename:
        filename = secure_filename(cover_file.filename)
        extension = os.path.splitext(filename)[1].lower()

        if extension not in [".jpg", ".jpeg", ".png", ".gif"]:
            return render_template(
                "book_edit.html",
                book=book,
                error="表紙画像は JPG、PNG、GIF を選んでください。",
            ), 400

        saved_name = uuid4().hex + extension
        covers_dir = os.path.join(app.root_path, "static", "covers")
        os.makedirs(covers_dir, exist_ok=True)

        cover_file.save(os.path.join(covers_dir, saved_name))
        cover_image = "covers/" + saved_name

    execute(
        "UPDATE books SET "
        "title = %s, author = %s, genre = %s, status = %s, "
        "finished_date = %s, review = %s, quote = %s, cover_image = %s "
        "WHERE id = %s",
        (
            book["title"],
            book["author"],
            book["genre"],
            book["status"],
            book["finished_date"] or None,
            book["review"],
            book["quote"],
            cover_image,
            book_id,
            
        ),
    )

    return redirect(url_for("book_detail", book_id=book_id))

@app.route("/books/<int:book_id>/delete", methods=["POST"])
def book_delete(book_id):
    book = select_one(
        "SELECT * FROM books WHERE id = %s",
        (book_id,)
    )

    if book is None:
        return "指定された本はありません。", 404

    execute(
        "DELETE FROM books WHERE id = %s",
        (book_id,)
    )

    return redirect(url_for("books"))

