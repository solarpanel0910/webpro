-- 本管理アプリの初期設定。接続時に対象のデータベースを指定する。
-- 既存の books テーブルは変更しない。登録データや接続情報は含まない。
CREATE TABLE IF NOT EXISTS books (
    id INT NOT NULL AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(200) DEFAULT NULL,
    genre VARCHAR(100) DEFAULT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'want_to_read',
    cover_image VARCHAR(255) DEFAULT NULL,
    finished_date DATE DEFAULT NULL,
    review TEXT DEFAULT NULL,
    quote TEXT DEFAULT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
