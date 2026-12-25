from coffeeshop import tampilan
from coffeeshop.layar.layar import Layar
from coffeeshop.tampilan import InputAngka, InputTeks, InputYakin


class LayarMenu(Layar):
    JUDUL = "Kelola Menu"

    def __init__(self, menu_service):
        super().__init__()
        self.__service = menu_service

    def daftar_aksi(self):
        return [
            ("Lihat menu", self.lihat),
            ("Tambah menu", self.tambah),
            ("Ubah nama dan harga", self.ubah),
            ("Tandai habis / tersedia", self.ganti_ketersediaan),
            ("Hapus menu", self.hapus),
        ]

    def lihat(self):
        tampilan.tampilkan_menu(self.__service.semua())

    def tambah(self):
        menu = self.__service.tambah(
            InputTeks.ask("Jenis", choices=["minuman", "makanan"]),
            InputTeks.ask("Kode"), InputTeks.ask("Nama"), InputAngka.ask("Harga"))
        tampilan.pesan_sukses(f"Menu {menu.nama} tersimpan.")

    def ubah(self):
        self.lihat()
        menu = self.__service.cari(InputTeks.ask("Kode menu"))
        self.__service.ubah(menu.kode, InputTeks.ask("Nama baru", default=menu.nama),
                            InputAngka.ask("Harga baru", default=menu.harga))
        tampilan.pesan_sukses("Menu diperbarui.")

    def ganti_ketersediaan(self):
        self.lihat()
        menu = self.__service.ganti_ketersediaan(InputTeks.ask("Kode menu"))
        tampilan.pesan_sukses(f"{menu.nama} sekarang {'tersedia' if menu.tersedia else 'habis'}.")

    def hapus(self):
        self.lihat()
        menu = self.__service.cari(InputTeks.ask("Kode menu"))
        if InputYakin.ask("Yakin hapus menu ini?"):
            self.__service.hapus(menu.kode)
            tampilan.pesan_sukses(f"Menu {menu.nama} dihapus.")
