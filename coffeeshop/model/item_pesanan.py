from coffeeshop.format_uang import rupiah
from coffeeshop.model.validasi import wajib_int


class ItemPesanan:
    def __init__(self, menu, jumlah, harga_satuan=None):
        self.__menu = menu                            # association ke MenuItem
        self.jumlah = jumlah
        # Harga dikunci saat dipesan, jadi riwayat tidak berubah jika harga menu naik
        self.__harga_satuan = menu.hitung_harga() if harga_satuan is None else harga_satuan

    @property
    def menu(self):
        return self.__menu

    @property
    def harga_satuan(self):
        return self.__harga_satuan

    @property
    def jumlah(self):
        return self.__jumlah

    @jumlah.setter
    def jumlah(self, nilai):                          # AB-05
        wajib_int(nilai, "Jumlah")
        if not 1 <= nilai <= 20:
            raise ValueError(f"Jumlah per item harus 1 sampai 20, diterima: {nilai}")
        self.__jumlah = nilai

    def hitung_subtotal(self):
        return self.__harga_satuan * self.__jumlah

    def __str__(self):
        return f"{self.__jumlah} x {self.__menu.nama} = {rupiah(self.hitung_subtotal())}"
