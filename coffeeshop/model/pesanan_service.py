from datetime import datetime


class PesananService:
    """Alur bisnis transaksi. Menggantikan class Kasir dari kode UTS."""

    def __init__(self, pesanan_repo, menu_repo, pelanggan_repo):
        self.__pesanan_repo = pesanan_repo
        self.__menu_repo = menu_repo
        self.__pelanggan_repo = pelanggan_repo

    def buat(self, id_pelanggan):
        pelanggan = self.__pelanggan_repo.cari(id_pelanggan)
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.cari(self.__pesanan_repo.tambah(pelanggan, tanggal))

    def semua(self):
        return self.__pesanan_repo.semua()

    def cari(self, nomor):
        return self.__pesanan_repo.cari(nomor)

    def tambah_item(self, nomor, kode_menu, jumlah, **pilihan):
        """pilihan: ukuran dan suhu untuk minuman, level_pedas untuk makanan."""
        pesanan = self.cari(nomor)
        menu = self.__menu_repo.cari(kode_menu)
        for nama, nilai in pilihan.items():
            setattr(menu, nama, nilai)                # lewat setter, jadi tetap divalidasi
        item = pesanan.tambah_item(menu, jumlah)      # aturan bisnis dicek di model
        self.__pesanan_repo.tambah_item(pesanan, item)
        return item

    def bayar(self, nomor, uang_dibayar):
        """Mengembalikan (pesanan, kembalian, poin_didapat)."""
        pesanan = self.cari(nomor)
        kembalian, poin = pesanan.selesaikan(uang_dibayar)
        self.__pesanan_repo.simpan_pembayaran(pesanan)
        return pesanan, kembalian, poin

    def batalkan(self, nomor):
        pesanan = self.cari(nomor)
        pesanan.pastikan_belum_selesai("dibatalkan")
        self.__pesanan_repo.hapus(pesanan)

    def rekap_per_menu(self):
        return self.__pesanan_repo.rekap_per_menu()
