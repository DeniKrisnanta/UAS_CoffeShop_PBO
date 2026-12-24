"""Koneksi SQLite, skema tabel, dan transaksi."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from coffeeshop.exceptions import DatabaseError

# coffeeshop.db selalu berada di folder proyek, dari mana pun program dijalankan
DB_PATH = Path(__file__).resolve().parent.parent / "coffeeshop.db"

SKEMA = """
CREATE TABLE IF NOT EXISTS menu (
    kode     TEXT PRIMARY KEY,
    nama     TEXT NOT NULL,
    jenis    TEXT NOT NULL CHECK (jenis IN ('minuman', 'makanan')),
    harga    INTEGER NOT NULL CHECK (harga > 0),
    tersedia INTEGER NOT NULL DEFAULT 1 CHECK (tersedia IN (0, 1))
);

CREATE TABLE IF NOT EXISTS pelanggan (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nama  TEXT NOT NULL,
    jenis TEXT NOT NULL CHECK (jenis IN ('biasa', 'member')),
    poin  INTEGER NOT NULL DEFAULT 0 CHECK (poin >= 0)
);

CREATE TABLE IF NOT EXISTS pesanan (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    pelanggan_id INTEGER NOT NULL REFERENCES pelanggan(id),
    tanggal      TEXT NOT NULL,
    selesai      INTEGER NOT NULL DEFAULT 0 CHECK (selesai IN (0, 1))
);

CREATE TABLE IF NOT EXISTS item_pesanan (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    pesanan_id   INTEGER NOT NULL REFERENCES pesanan(id) ON DELETE CASCADE,
    kode_menu    TEXT NOT NULL REFERENCES menu(kode),
    jumlah       INTEGER NOT NULL CHECK (jumlah BETWEEN 1 AND 20),
    harga_satuan INTEGER NOT NULL,
    ukuran       TEXT,
    suhu         TEXT,
    level_pedas  INTEGER
);
"""


def buka_koneksi(path=DB_PATH):
    """Membuka database dan membuat tabel jika belum ada."""
    try:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row            # kolom bisa diakses dengan nama
        conn.execute("PRAGMA foreign_keys = ON")  # SQLite tidak mengaktifkannya otomatis
        conn.executescript(SKEMA)
    except sqlite3.Error as e:
        raise DatabaseError(f"Database tidak bisa dibuka: {e}") from e
    return conn


@contextmanager
def transaksi(conn):
    """Commit jika semua perintah berhasil, rollback jika ada yang gagal.

    IntegrityError diteruskan supaya repository bisa menerjemahkannya
    menjadi exception yang lebih spesifik.
    """
    try:
        with conn:
            yield
    except sqlite3.IntegrityError:
        raise
    except sqlite3.Error as e:
        raise DatabaseError(f"Data gagal disimpan: {e}") from e
