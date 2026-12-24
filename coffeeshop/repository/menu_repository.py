import sqlite3

from coffeeshop.database import transaksi
from coffeeshop.exceptions import (
    DataMasihDipakaiError, KodeDuplikatError, MenuTidakTersediaError,
)
from coffeeshop.model import Makanan, Minuman

KELAS_MENU = {Minuman.JENIS: Minuman, Makanan.JENIS: Makanan}


class MenuRepository:
    """Semua SQL untuk tabel menu. Menerjemahkan baris tabel <-> objek MenuItem."""

    def __init__(self, conn):
        self.__conn = conn

    def tambah(self, menu):
        try:
            with transaksi(self.__conn):
                self.__conn.execute(
                    "INSERT INTO menu (kode, nama, jenis, harga, tersedia) VALUES (?, ?, ?, ?, ?)",
                    (menu.kode, menu.nama, menu.JENIS, menu.harga, int(menu.tersedia)))
        except sqlite3.IntegrityError as e:
            raise KodeDuplikatError(menu.kode) from e

    def semua(self):
        baris = self.__conn.execute("SELECT * FROM menu ORDER BY jenis DESC, kode").fetchall()
        return [self.__ke_objek(b) for b in baris]

    def cari(self, kode):
        baris = self.__conn.execute(
            "SELECT * FROM menu WHERE kode = ?", (kode.strip().upper(),)).fetchone()
        if baris is None:
            raise MenuTidakTersediaError(kode)
        return self.__ke_objek(baris)

    def ubah(self, menu):
        with transaksi(self.__conn):
            self.__conn.execute(
                "UPDATE menu SET nama = ?, harga = ?, tersedia = ? WHERE kode = ?",
                (menu.nama, menu.harga, int(menu.tersedia), menu.kode))

    def hapus(self, menu):
        try:
            with transaksi(self.__conn):
                self.__conn.execute("DELETE FROM menu WHERE kode = ?", (menu.kode,))
        except sqlite3.IntegrityError as e:           # ditolak oleh foreign key
            raise DataMasihDipakaiError(f"Menu '{menu.nama}'") from e

    @staticmethod
    def __ke_objek(baris):
        menu = KELAS_MENU[baris["jenis"]](baris["kode"], baris["nama"], baris["harga"])
        if not baris["tersedia"]:
            menu.tandai_habis()
        return menu
