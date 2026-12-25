from coffeeshop.model import Makanan, Minuman


class MenuService:
    """Alur bisnis untuk mengelola menu."""

    def __init__(self, menu_repo):
        self.__repo = menu_repo

    def tambah(self, jenis, kode, nama, harga):
        kelas = Minuman if jenis == Minuman.JENIS else Makanan
        menu = kelas(kode, nama, harga)
        self.__repo.tambah(menu)
        return menu

    def semua(self):
        return self.__repo.semua()

    def cari(self, kode):
        return self.__repo.cari(kode)

    def ubah(self, kode, nama, harga):
        menu = self.__repo.cari(kode)
        menu.nama = nama                              # validasi di setter model
        menu.harga = harga
        self.__repo.ubah(menu)
        return menu

    def ganti_ketersediaan(self, kode):
        """Tersedia menjadi habis, habis menjadi tersedia."""
        menu = self.__repo.cari(kode)
        if menu.tersedia:
            menu.tandai_habis()
        else:
            menu.tandai_tersedia()
        self.__repo.ubah(menu)
        return menu

    def hapus(self, kode):
        self.__repo.hapus(self.__repo.cari(kode))
