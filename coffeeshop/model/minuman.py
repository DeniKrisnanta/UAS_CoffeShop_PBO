from coffeeshop.model.menu_item import MenuItem


class Minuman(MenuItem):
    JENIS = "minuman"
    TAMBAHAN_UKURAN = {"S": 0, "M": 3000, "L": 6000}  # class attribute
    TAMBAHAN_DINGIN = 2000
    SUHU_VALID = ("panas", "dingin")

    def __init__(self, kode, nama, harga, ukuran="S", suhu="panas"):
        super().__init__(kode, nama, harga)
        self.ukuran = ukuran
        self.suhu = suhu

    @property
    def ukuran(self):
        return self.__ukuran

    @ukuran.setter
    def ukuran(self, nilai):                          # AB-02
        if nilai not in Minuman.TAMBAHAN_UKURAN:
            raise ValueError(f"Ukuran harus S, M, atau L, diterima: {nilai!r}")
        self.__ukuran = nilai

    @property
    def suhu(self):
        return self.__suhu

    @suhu.setter
    def suhu(self, nilai):                            # AB-02
        if nilai not in Minuman.SUHU_VALID:
            raise ValueError(f"Suhu harus 'panas' atau 'dingin', diterima: {nilai!r}")
        self.__suhu = nilai

    def hitung_harga(self):                           # override
        total = super().hitung_harga() + Minuman.TAMBAHAN_UKURAN[self.__ukuran]
        if self.__suhu == "dingin":
            total += Minuman.TAMBAHAN_DINGIN
        return total

    def pilihan(self):                                # override
        return {"ukuran": self.__ukuran, "suhu": self.__suhu}

    def __str__(self):
        return f"{super().__str__()} [{self.__ukuran}, {self.__suhu}]"
