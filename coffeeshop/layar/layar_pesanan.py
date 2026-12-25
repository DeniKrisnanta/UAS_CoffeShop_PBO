from coffeeshop import tampilan
from coffeeshop.layar.layar import Layar
from coffeeshop.model import Minuman
from coffeeshop.tampilan import InputAngka, InputTeks, InputYakin


class LayarPesanan(Layar):
    JUDUL = "Pesanan"

    def __init__(self, pesanan_service, menu_service, pelanggan_service):
        super().__init__()
        self.__pesanan = pesanan_service
        self.__menu = menu_service
        self.__pelanggan = pelanggan_service

    def daftar_aksi(self):
        return [
            ("Buat pesanan baru", self.buat),
            ("Buka pesanan", self.buka),
            ("Riwayat pesanan", self.riwayat),
        ]

    def buat(self):
        tampilan.tampilkan_pelanggan(self.__pelanggan.semua())
        pelanggan = self.__pelanggan.cari_nomor(InputAngka.ask("Nomor pelanggan"))
        pesanan = self.__pesanan.buat(pelanggan.id)
        LayarDetailPesanan(pesanan.nomor, self.__pesanan, self.__menu).jalankan()

    def buka(self):
        self.riwayat()
        pesanan = self.__pesanan.cari(InputAngka.ask("Nomor pesanan"))
        LayarDetailPesanan(pesanan.nomor, self.__pesanan, self.__menu).jalankan()

    def riwayat(self):
        tampilan.tampilkan_daftar_pesanan(self.__pesanan.semua())


class LayarDetailPesanan(Layar):
    """Layar untuk satu pesanan: tambah item, bayar, atau batalkan."""

    JUDUL = "Detail Pesanan"

    def __init__(self, nomor, pesanan_service, menu_service):
        super().__init__()
        self.__nomor = nomor
        self.__pesanan = pesanan_service
        self.__menu = menu_service

    def daftar_aksi(self):
        return [
            ("Tambah item", self.tambah_item),
            ("Bayar", self.bayar),
            ("Batalkan pesanan", self.batalkan),
        ]

    def sebelum_menu(self):                           # override
        tampilan.tampilkan_pesanan(self.__pesanan.cari(self.__nomor))

    def tambah_item(self):
        tampilan.tampilkan_menu(self.__menu.semua())
        menu = self.__menu.cari(InputTeks.ask("Kode menu"))
        if isinstance(menu, Minuman):
            pilihan = {
                "ukuran": InputTeks.ask("Ukuran", choices=list(Minuman.TAMBAHAN_UKURAN), default="S"),
                "suhu": InputTeks.ask("Suhu", choices=list(Minuman.SUHU_VALID), default="panas"),
            }
        else:
            pilihan = {"level_pedas": InputAngka.ask("Level pedas (0-5)", default=0)}
        item = self.__pesanan.tambah_item(
            self.__nomor, menu.kode, InputAngka.ask("Jumlah", default=1), **pilihan)
        tampilan.pesan_sukses(f"Ditambahkan: {item}")

    def bayar(self):
        uang = InputAngka.ask("Uang yang dibayarkan")
        pesanan, kembalian, poin = self.__pesanan.bayar(self.__nomor, uang)
        tampilan.tampilkan_pembayaran(pesanan, uang, kembalian, poin)
        self._aktif = False                           # selesai, kembali ke layar Pesanan

    def batalkan(self):
        if InputYakin.ask("Yakin batalkan pesanan ini?"):
            self.__pesanan.batalkan(self.__nomor)
            tampilan.pesan_sukses("Pesanan dibatalkan.")
            self._aktif = False
