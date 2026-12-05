"""Koneksi & skema SQLite (stdlib, tanpa dependensi eksternal)."""
import sqlite3

SKEMA = """
CREATE TABLE IF NOT EXISTS kategori (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS pengadu (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    nama   TEXT NOT NULL,
    kontak TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS petugas (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nama          TEXT NOT NULL,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pengaduan (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    kode           TEXT NOT NULL UNIQUE,
    lokasi         TEXT NOT NULL,
    deskripsi      TEXT NOT NULL,
    foto           TEXT NOT NULL DEFAULT '',
    status         TEXT NOT NULL CHECK (status IN
                   ('MENUNGGU_VERIFIKASI','DIPROSES','SELESAI','DITOLAK')),
    tanggal_dibuat TEXT NOT NULL,
    pengadu_id     INTEGER NOT NULL REFERENCES pengadu(id),
    kategori_id    INTEGER NOT NULL REFERENCES kategori(id),
    petugas_id     INTEGER REFERENCES petugas(id)
);
CREATE TABLE IF NOT EXISTS tanggapan (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    pengaduan_id   INTEGER NOT NULL REFERENCES pengaduan(id) ON DELETE CASCADE,
    petugas_id     INTEGER NOT NULL REFERENCES petugas(id),
    isi            TEXT NOT NULL,
    tanggal_dibuat TEXT NOT NULL
);
"""


def buatKoneksi(path: str = "lapor_pack.db") -> sqlite3.Connection:
    """Buka koneksi, aktifkan foreign key, dan buat skema bila belum ada."""
    conn = sqlite3.connect(path, check_same_thread=False)  # aman dipakai thread GUI
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SKEMA)
    conn.commit()
    return conn
