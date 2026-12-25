from coffeeshop import tampilan
from coffeeshop.layar.layar import Layar


class LayarUtama(Layar):
    JUDUL = "Kasir Coffee Shop"
    LABEL_KELUAR = "Keluar"

    def __init__(self, layar_pesanan, layar_menu, layar_pelanggan, pesanan_service):
        super().__init__()
        self.__layar_pesanan = layar_pesanan
        self.__layar_menu = layar_menu
        self.__layar_pelanggan = layar_pelanggan
        self.__pesanan = pesanan_service

    def daftar_aksi(self):
        return [
            ("Pesanan", self.__layar_pesanan.jalankan),
            ("Kelola menu", self.__layar_menu.jalankan),
            ("Kelola pelanggan", self.__layar_pelanggan.jalankan),
            ("Laporan penjualan", self.laporan),
        ]

    def laporan(self):
        tampilan.tampilkan_rekap(self.__pesanan.rekap_per_menu())
