-- Skema Database SQLite untuk Aplikasi EyeGuard

CREATE TABLE IF NOT EXISTS tbl_threshold (
    nama  TEXT PRIMARY KEY,
    nilai REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS tbl_pengguna (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nama           TEXT NOT NULL,
    email          TEXT NOT NULL UNIQUE,
    password_hash  TEXT NOT NULL,
    dibuat_pada    TEXT,
    sesi_terpakai  INTEGER NOT NULL DEFAULT 0,
    premium_aktif  INTEGER NOT NULL DEFAULT 0,
    premium_sampai TEXT,
    lebar_patokan  REAL
);

CREATE TABLE IF NOT EXISTS tbl_monitoring (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    pengguna_id        INTEGER REFERENCES tbl_pengguna(id),
    waktu_mulai        TEXT,
    waktu_selesai      TEXT,
    durasi_detik       INTEGER,
    total_kedip        INTEGER,
    kedip_per_menit    REAL,
    kali_terlalu_dekat INTEGER,
    kali_dikunci       INTEGER,
    status_fatigue     TEXT
);

CREATE TABLE IF NOT EXISTS tbl_peringatan (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    id_monitoring INTEGER REFERENCES tbl_monitoring(id),
    waktu         TEXT,
    pesan         TEXT
);

CREATE TABLE IF NOT EXISTS tbl_pembayaran (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    pengguna_id   INTEGER NOT NULL REFERENCES tbl_pengguna(id),
    paket         TEXT NOT NULL,
    harga         INTEGER NOT NULL,
    metode        TEXT NOT NULL,
    status        TEXT NOT NULL,
    waktu         TEXT,
    order_id      TEXT
);
