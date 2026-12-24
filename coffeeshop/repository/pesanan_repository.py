from coffeeshop.database import transaksi
from coffeeshop.exceptions import DataTidakDitemukanError
from coffeeshop.model import ItemPesanan, Makanan, Minuman, Pesanan


class PesananRepository:
    """Semua SQL untuk tabel pesanan dan item_pesanan."""

    def __init__(self, conn, pelanggan_repo):
        self.__conn = conn
        self.__pelanggan_repo = pelanggan_repo

    def tambah(self, pelanggan, tanggal):
        """Membuat pesanan kosong dan mengembalikan nomornya."""
        with transaksi(self.__conn):
            cur = self.__conn.execute(
                "INSERT INTO pesanan (pelanggan_id, tanggal) VALUES (?, ?)",
                (pelanggan.id, tanggal))
        return cur.lastrowid

    def semua(self):
        baris = self.__conn.execute("SELECT * FROM pesanan ORDER BY id DESC").fetchall()
        return [self.__ke_objek(b) for b in baris]

    def cari(self, nomor):
        baris = self.__conn.execute(
            "SELECT * FROM pesanan WHERE id = ?", (nomor,)).fetchone()
        if baris is None:
            raise DataTidakDitemukanError(f"Pesanan #{nomor}")
        return self.__ke_objek(baris)

    def tambah_item(self, pesanan, item):
        pilihan = item.menu.pilihan()                 # polymorphism: isi dict tergantung class
        with transaksi(self.__conn):
            self.__conn.execute(
                """INSERT INTO item_pesanan
                   (pesanan_id, kode_menu, jumlah, harga_satuan, ukuran, suhu, level_pedas)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (pesanan.nomor, item.menu.kode, item.jumlah, item.harga_satuan,
                 pilihan.get("ukuran"), pilihan.get("suhu"), pilihan.get("level_pedas")))

    def simpan_pembayaran(self, pesanan):
        """Status lunas dan poin disimpan dalam SATU transaksi: berhasil atau batal bersama."""
        with transaksi(self.__conn):
            self.__conn.execute(
                "UPDATE pesanan SET selesai = 1 WHERE id = ?", (pesanan.nomor,))
            self.__conn.execute(
                "UPDATE pelanggan SET poin = ? WHERE id = ?",
                (pesanan.pelanggan.poin, pesanan.pelanggan.id))

    def hapus(self, pesanan):
        with transaksi(self.__conn):                  # item ikut terhapus (ON DELETE CASCADE)
            self.__conn.execute("DELETE FROM pesanan WHERE id = ?", (pesanan.nomor,))

    def rekap_per_menu(self):
        """Jumlah terjual dan pendapatan tiap menu dari pesanan yang sudah lunas."""
        return self.__conn.execute(
            """SELECT m.nama, SUM(i.jumlah) AS terjual,
                      SUM(i.jumlah * i.harga_satuan) AS pendapatan
               FROM item_pesanan i
               JOIN pesanan p ON p.id = i.pesanan_id
               JOIN menu m ON m.kode = i.kode_menu
               WHERE p.selesai = 1
               GROUP BY m.kode
               ORDER BY pendapatan DESC""").fetchall()

    def __ke_objek(self, baris):
        return Pesanan(baris["id"], self.__pelanggan_repo.cari(baris["pelanggan_id"]),
                       baris["tanggal"], self.__ambil_item(baris["id"]), bool(baris["selesai"]))

    def __ambil_item(self, nomor):
        daftar = self.__conn.execute(
            """SELECT i.*, m.nama, m.jenis, m.harga
               FROM item_pesanan i JOIN menu m ON m.kode = i.kode_menu
               WHERE i.pesanan_id = ? ORDER BY i.id""", (nomor,)).fetchall()
        hasil = []
        for b in daftar:
            if b["jenis"] == Minuman.JENIS:
                menu = Minuman(b["kode_menu"], b["nama"], b["harga"], b["ukuran"], b["suhu"])
            else:
                menu = Makanan(b["kode_menu"], b["nama"], b["harga"], b["level_pedas"])
            hasil.append(ItemPesanan(menu, b["jumlah"], b["harga_satuan"]))
        return hasil
