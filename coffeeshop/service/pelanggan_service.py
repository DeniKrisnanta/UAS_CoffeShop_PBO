from coffeeshop.exceptions import DataTidakDitemukanError
from coffeeshop.model import Member, Pelanggan


class PelangganService:
    """Alur bisnis untuk mengelola pelanggan dan member."""

    def __init__(self, pelanggan_repo):
        self.__repo = pelanggan_repo

    def tambah(self, nama, member=False):
        pelanggan = Member(nama) if member else Pelanggan(nama)
        return self.__repo.cari(self.__repo.tambah(pelanggan))

    def semua(self):
        return self.__repo.semua()

    def cari(self, id_pelanggan):
        return self.__repo.cari(id_pelanggan)

    def cari_nomor(self, nomor):
        """Mencari menurut nomor urut di tabel (1, 2, 3, ...), bukan id database."""
        daftar = self.__repo.semua()
        if not 1 <= nomor <= len(daftar):
            raise DataTidakDitemukanError(f"Pelanggan nomor {nomor}")
        return daftar[nomor - 1]

    def ubah_nama(self, id_pelanggan, nama):
        pelanggan = self.__repo.cari(id_pelanggan)
        pelanggan.nama = nama
        self.__repo.ubah(pelanggan)
        return pelanggan

    def jadikan_member(self, id_pelanggan):
        pelanggan = self.__repo.cari(id_pelanggan)
        if isinstance(pelanggan, Member):
            raise ValueError(f"{pelanggan.nama} sudah menjadi member")
        member = Member(pelanggan.nama, pelanggan.id)
        self.__repo.ubah(member)
        return member

    def jadikan_biasa(self, id_pelanggan):
        """Kebalikan jadikan_member. Poin hangus karena pelanggan biasa tidak punya poin."""
        pelanggan = self.__repo.cari(id_pelanggan)
        if not isinstance(pelanggan, Member):
            raise ValueError(f"{pelanggan.nama} sudah menjadi pelanggan biasa")
        biasa = Pelanggan(pelanggan.nama, pelanggan.id)
        self.__repo.ubah(biasa)
        return biasa

    def hapus(self, id_pelanggan):
        self.__repo.hapus(self.__repo.cari(id_pelanggan))
