from flask import Flask, render_template, redirect, url_for

app = Flask(__name__)

# 新規登録formを最初に表示するときに使う空のdata
EMPTY_BOOK = {
    "id": "",
    "title": "",
    "author": "",
    "genre": "",
    "state": "",
    "cover_image": "",
    "finished_at": "",
    "review": "",
    "quote": "",
    "created_at": "",
}

@app.route("/")
def home():
  return redirect(url_for("books"))