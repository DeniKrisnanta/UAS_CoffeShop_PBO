from abc import ABC, abstractmethod

from coffeeshop.format_uang import rupiah
from coffeeshop.model.validasi import wajib_int, wajib_teks


class MenuItem(ABC):
    """Class abstrak: tidak bisa dibuat objeknya, hanya lewat Minuman atau Makanan."""

    JENIS = ""                                        # diisi oleh class turunan

    def __init__(self, kode, nama, harga):
        self._kode = wajib_teks(kode, "Kode menu").upper()   # protected
        self.nama = nama                              # lewat setter (validasi)
        self.harga = harga                            # lewat setter (validasi)
        self.__tersedia = True                        # private

    @property
    def kode(self):                                   # tanpa setter: hanya bisa dibaca
        return self._kode

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        self._nama = wajib_teks(nilai, "Nama menu")

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):                           # AB-01
        self.__harga = MenuItem.validasi_harga(nilai)

    @property
    def tersedia(self):
        return self.__tersedia

    def tandai_habis(self):
        self.__tersedia = False

    def tandai_tersedia(self):
        self.__tersedia = True

    @staticmethod
    def validasi_harga(nilai):
        wajib_int(nilai, "Harga")
        if nilai <= 0:
            raise ValueError(f"Harga harus lebih dari 0, diterima: {nilai}")
        return nilai

    @classmethod
    def dari_string(cls, teks):                       # alternative constructor
        try:
            kode, nama, harga = teks.split("|")
            return cls(kode, nama, int(harga))
        except ValueError as e:
            raise ValueError(f"Format menu harus 'kode|nama|harga': {teks!r}") from e

    @abstractmethod
    def hitung_harga(self):
        """Harga dasar. Class turunan wajib override untuk menambah biaya pilihan."""
        return self.__harga

    @abstractmethod
    def pilihan(self):
        """Pilihan pelanggan untuk menu ini dalam bentuk dict."""

    def __str__(self):
        return f"{self._kode} - {self._nama} ({rupiah(self.hitung_harga())})"

    def __repr__(self):
        return f"{type(self).__name__}({self._kode!r}, {self._nama!r}, {self.__harga})"

    def __eq__(self, other):
        return isinstance(other, MenuItem) and self._kode == other._kode

    def __hash__(self):
        return hash(self._kode)
