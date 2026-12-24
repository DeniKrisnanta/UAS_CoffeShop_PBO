import sqlite3

from coffeeshop.database import transaksi
from coffeeshop.exceptions import DataMasihDipakaiError, DataTidakDitemukanError
from coffeeshop.model import Member, Pelanggan


class PelangganRepository:
    """Semua SQL untuk tabel pelanggan."""

    def __init__(self, conn):
        self.__conn = conn

    def tambah(self, pelanggan):
        """Menyimpan pelanggan baru dan mengembalikan id-nya."""
        with transaksi(self.__conn):
            cur = self.__conn.execute(
                "INSERT INTO pelanggan (nama, jenis, poin) VALUES (?, ?, ?)",
                (pelanggan.nama, pelanggan.JENIS, pelanggan.poin))
        return cur.lastrowid

    def semua(self):
        baris = self.__conn.execute("SELECT * FROM pelanggan ORDER BY id").fetchall()
        return [self.__ke_objek(b) for b in baris]

    def cari(self, id_pelanggan):
        baris = self.__conn.execute(
            "SELECT * FROM pelanggan WHERE id = ?", (id_pelanggan,)).fetchone()
        if baris is None:
            raise DataTidakDitemukanError(f"Pelanggan nomor {id_pelanggan}")
        return self.__ke_objek(baris)

    def ubah(self, pelanggan):
        with transaksi(self.__conn):
            self.__conn.execute(
                "UPDATE pelanggan SET nama = ?, jenis = ?, poin = ? WHERE id = ?",
                (pelanggan.nama, pelanggan.JENIS, pelanggan.poin, pelanggan.id))

    def hapus(self, pelanggan):
        try:
            with transaksi(self.__conn):
                self.__conn.execute("DELETE FROM pelanggan WHERE id = ?", (pelanggan.id,))
        except sqlite3.IntegrityError as e:
            raise DataMasihDipakaiError(f"Pelanggan '{pelanggan.nama}'") from e

    @staticmethod
    def __ke_objek(baris):
        if baris["jenis"] == Member.JENIS:
            return Member(baris["nama"], baris["id"], baris["poin"])
        return Pelanggan(baris["nama"], baris["id"])
