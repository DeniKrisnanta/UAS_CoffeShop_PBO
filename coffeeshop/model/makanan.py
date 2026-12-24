from coffeeshop.model.menu_item import MenuItem
from coffeeshop.model.validasi import wajib_int


class Makanan(MenuItem):
    JENIS = "makanan"
    TAMBAHAN_PEDAS = 2000                             # berlaku mulai level 4

    def __init__(self, kode, nama, harga, level_pedas=0):
        super().__init__(kode, nama, harga)
        self.level_pedas = level_pedas

    @property
    def level_pedas(self):
        return self.__level_pedas

    @level_pedas.setter
    def level_pedas(self, nilai):                     # AB-03
        wajib_int(nilai, "Level pedas")
        if not 0 <= nilai <= 5:
            raise ValueError(f"Level pedas harus 0 sampai 5, diterima: {nilai}")
        self.__level_pedas = nilai

    def hitung_harga(self):                           # override
        total = super().hitung_harga()
        if self.__level_pedas >= 4:
            total += Makanan.TAMBAHAN_PEDAS
        return total

    def pilihan(self):                                # override
        return {"level_pedas": self.__level_pedas}

    def __str__(self):
        return f"{super().__str__()} [pedas {self.__level_pedas}]"
