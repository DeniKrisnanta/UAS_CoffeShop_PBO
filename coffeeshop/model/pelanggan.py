from coffeeshop.model.validasi import wajib_teks


class Pelanggan:
    JENIS = "biasa"

    def __init__(self, nama, id_pelanggan=None):
        self.nama = nama
        self.__id = id_pelanggan                      # diberikan oleh database

    @property
    def id(self):
        return self.__id

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):                            # AB-04
        self.__nama = wajib_teks(nilai, "Nama pelanggan")

    @property
    def poin(self):
        return 0                                      # pelanggan biasa: tanpa poin

    def proses_pembelian(self, total):
        return 0

    def __str__(self):
        return f"Pelanggan {self.__nama}"
