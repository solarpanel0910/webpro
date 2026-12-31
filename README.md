# 表紙を活かした本管理アプリ

表紙を並べた本棚から本を探し、読書状況や読了日、感想、心に残った表現を記録する個人向けのWebアプリです。Webプログラミング及び演習の最終課題として作成しました。

## Dockerで起動する（推奨）

Docker Composeが使える環境で、`compose.yaml` があるディレクトリから実行します。WindowsではDocker Desktopを起動し、Ubuntu（WSL）のターミナルで操作します。初回はイメージとライブラリの取得にインターネット接続が必要です。

```bash
docker compose up -d --build --wait
```

起動が完了したら、ブラウザで **[本棚を開く](http://127.0.0.1:5001/books)**。PythonやMariaDBの手動インストール、`db_config.py` の作成は不要です。

**Docker版は初回は空の本棚で起動します。** 通常版のデータベースや表紙画像とは別に保存するため、既存の本は自動で移行されません。動作確認には「本を登録」から1冊登録してください。

| 操作 | コマンド |
| --- | --- |
| 起動状態を確認 | `docker compose ps -a` |
| 停止 | `docker compose stop` |
| 再び起動 | `docker compose up -d --wait` |
| Python、HTML、CSSの変更を反映 | `docker compose up -d --build --wait` |
| コンテナを削除してデータを残す | `docker compose down` |

### 起動の仕組みとデータの保存

1. `init` が初回にアプリ用のパスワードを生成し、以後は同じ値を使います。`Exited (0)` は正常終了です。
2. `db` がMariaDBを起動します。データベースの初期化時だけ `schema.sql` を実行し、`webprog` に `books` テーブルを作成します。
3. `web` はMariaDBの準備が整ってからFlaskを起動し、内部ネットワークの `db:3306` に接続します。ブラウザ向けのポートだけを `127.0.0.1:5001` に公開します。

登録データは `book_db`、表紙画像は `book_covers`、接続用パスワードは `book_secret` の名前付きボリュームに保存します。同じComposeプロジェクトで再起動すると引き継がれます。**`docker compose down -v` はこれらのデータも削除するため、通常の終了には使わないでください。**

### 起動できない場合

- Dockerに接続できない場合は、Docker Desktopの起動状態とUbuntuのWSL連携を確認してください。
- 5001番が使用中の場合は、Ubuntuで `BOOK_PORT=5002 docker compose up -d --build --wait` を実行し、[5002番の本棚](http://127.0.0.1:5002/books)を開きます。
- 起動に失敗した場合は `docker compose ps -a` と `docker compose logs --tail 30 web` で状態を確認してください。データベースの初期化ログにはパスワードが含まれることがあるため、ログをそのまま公開しないでください。

## 主な機能

- 本の登録、詳細表示、編集、確認ダイアログ付きの削除
- タイトル・著者名の部分一致検索と読書状況による絞り込み
- 表紙画像の登録と差し替え（JPEG、PNG、GIF）
- ジャンル別・読書状況別の冊数集計と、集計画面から該当する本の一覧への移動

## 使用技術と動作確認環境

| 項目 | 使用技術 |
| --- | --- |
| 実行環境 | Ubuntu（WSL）、Python 3.12.3 |
| サーバー側 | Flask 3.1.3、Werkzeug 3.1.9 |
| データベース | MariaDB 10.11.14、PyMySQL 1.2.3 |
| 画面 | HTML、Jinja、CSS、JavaScript |

## Dockerを使わずに起動する場合（Ubuntu）

以下はUbuntuでの手順です。ターミナルでこのREADMEと `app.py` があるディレクトリに移動してから実行してください。既に授業用の仮想環境とデータベースを設定している場合は、既存の環境を有効にして手順4に進めます。

### 1. Python環境を準備する

Python 3、venv、MariaDBのサーバーとクライアントを用意してください。Ubuntuで未導入の場合は次のコマンドでインストールできます。

```bash
sudo apt update
sudo apt install python3 python3-venv mariadb-server mariadb-client
```

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. MariaDBを準備する

MariaDBが停止している場合は `sudo service mariadb start` で起動します。既に `webprog` と `books` がある場合は、この手順を省略してください。

新規環境では `sudo mariadb` で管理画面を開き、次のSQLを実行します。`任意のパスワード` は自分で決めた値に置き換えてください。既にユーザーが存在する場合、パスワードは変更されません。

```sql
CREATE DATABASE IF NOT EXISTS webprog
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'webapp'@'localhost' IDENTIFIED BY '任意のパスワード';
GRANT SELECT, INSERT, UPDATE, DELETE ON webprog.* TO 'webapp'@'localhost';
EXIT;
```

ターミナルに戻り、テーブルを作成します。

```bash
sudo mariadb webprog < schema.sql
```

`schema.sql` は空の `books` テーブルを作成します。既存テーブルの変更やデータの削除は行いません。別のデータベースを使う場合は、作成先、権限の付与先、接続設定を同じ名前にそろえてください。

### 3. 接続情報を設定する

```bash
cp -n db_config_example.py db_config.py
```

`db_config.py` を開き、MariaDBの設定に合わせて編集してください。既存の設定ファイルは上書きされません。

| 設定名 | 設定する値 |
| --- | --- |
| HOST | localhost |
| USER | webapp |
| PASSWORD | 手順2で設定したパスワード |
| DATABASE | webprog |

**実際のパスワードを含む `db_config.py` はGitに登録せず、提出物にも含めないでください。** 提出用には `db_config_example.py` を使用します。

### 4. アプリを起動する

```bash
python -m flask --app app run
```

ブラウザで [本棚を開く](http://127.0.0.1:5000/books)。終了するときはターミナルで Ctrl+C を押します。ログイン機能のないローカル利用向けのアプリです。

## 動作確認

1. 初回は本棚が空なので、「本を登録」からタイトルと読書状況を入力して保存します。表紙画像は任意です。
2. 本棚で登録した本を開き、感想を編集して詳細画面に反映されることを確認します。
3. タイトルの一部で検索し、読書状況で絞り込みます。
4. 「集計」で冊数を確認し、読書状況を選んで該当する本の一覧を開きます。

## ファイル構成

| ファイル・フォルダ | 役割 |
| --- | --- |
| app.py | Flaskのルート、入力確認、検索・登録・更新・削除・集計 |
| compose.yaml | 起動順序、ポート、データ保存先の設定 |
| Dockerfile | Flask実行用イメージの構築 |
| .dockerignore | ローカルの接続設定や表紙画像などをビルド対象から除外 |
| docker/settings.py | Docker版の接続設定。イメージ内では db_config.py として使用 |
| db.py | MariaDBとの接続とSQLの実行 |
| db_config_example.py | 接続設定のひな形 |
| schema.sql | booksテーブルの作成 |
| requirements.txt | Pythonの直接依存パッケージ |
| templates/ | 各画面のJinjaテンプレート |
| static/style.css | 画面のデザイン |
| static/covers/ | 登録した表紙画像。最初の画像保存時に自動作成 |

## データの扱い

読書状況は「読みたい」を `want_to_read`、「読書中」を `reading`、「読了」を `finished` として保存します。表紙画像はファイルとして保存し、データベースには `static` からの相対パスを記録します。登録済みの本や表紙画像は配布物に含みません。

本を削除すると登録内容も削除され、アプリから元に戻すことはできません。表紙画像を変更したり本を削除したりしても、以前の画像ファイルは保存先に残ります。
