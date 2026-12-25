from coffeeshop.exceptions import (
    MenuTidakTersediaError, PembayaranKurangError,
    PesananKosongError, PesananSudahSelesaiError,
)
from coffeeshop.format_uang import rupiah
from coffeeshop.model.item_pesanan import ItemPesanan
from coffeeshop.model.menu_item import MenuItem
from coffeeshop.model.pelanggan import Pelanggan
from coffeeshop.model.validasi import wajib_int


class Pesanan:
    def __init__(self, nomor, pelanggan, tanggal, daftar_item=(), selesai=False):
        if not isinstance(pelanggan, Pelanggan):
            raise TypeError("Pesanan harus dibuat untuk objek Pelanggan")
        self.__nomor = nomor                          # id dari database
        self.__pelanggan = pelanggan                  # aggregation (dari luar)
        self.__tanggal = tanggal
        self.__daftar_item = list(daftar_item)        # composition
        self.__selesai = selesai

    @property
    def nomor(self):
        return self.__nomor

    @property
    def pelanggan(self):
        return self.__pelanggan

    @property
    def tanggal(self):
        return self.__tanggal

    @property
    def daftar_item(self):
        return tuple(self.__daftar_item)              # salinan, tidak bisa diubah dari luar

    @property
    def selesai(self):
        return self.__selesai

    def pastikan_belum_selesai(self, aksi):           # AB-07
        if self.__selesai:
            raise PesananSudahSelesaiError(self.__nomor, aksi)

    def tambah_item(self, menu, jumlah):
        self.pastikan_belum_selesai("ditambah item")
        if not isinstance(menu, MenuItem):
            raise TypeError("Item pesanan harus berupa MenuItem")
        if not menu.tersedia:                         # AB-06
            raise MenuTidakTersediaError(menu.kode, "sedang habis")
        item = ItemPesanan(menu, jumlah)              # AB-05 dicek di ItemPesanan
        self.__daftar_item.append(item)
        return item

    def hitung_total(self):
        return sum(item.hitung_subtotal() for item in self.__daftar_item)

    def selesaikan(self, uang_dibayar):
        """Membayar pesanan. Mengembalikan (kembalian, poin_didapat)."""
        self.pastikan_belum_selesai("dibayar lagi")
        if not self.__daftar_item:                    # AB-08
            raise PesananKosongError(self.__nomor)
        wajib_int(uang_dibayar, "Uang yang dibayarkan")
        total = self.hitung_total()
        if uang_dibayar < total:                      # AB-09
            raise PembayaranKurangError(total, uang_dibayar)
        self.__selesai = True
        poin = self.__pelanggan.proses_pembelian(total)
        return uang_dibayar - total, poin

    def __str__(self):
        status = "LUNAS" if self.__selesai else "BELUM BAYAR"
        baris = [f"Pesanan #{self.__nomor} - {self.__pelanggan.nama} [{status}]"]
        baris += [f"  {item}" for item in self.__daftar_item]
        baris.append(f"  TOTAL = {rupiah(self.hitung_total())}")
        return "\n".join(baris)
