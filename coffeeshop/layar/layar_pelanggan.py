from coffeeshop import tampilan
from coffeeshop.layar.layar import Layar
from coffeeshop.tampilan import InputAngka, InputTeks, InputYakin


class LayarPelanggan(Layar):
    JUDUL = "Kelola Pelanggan"

    def __init__(self, pelanggan_service):
        super().__init__()
        self.__service = pelanggan_service

    def daftar_aksi(self):
        return [
            ("Lihat pelanggan", self.lihat),
            ("Tambah pelanggan", self.tambah),
            ("Ubah nama", self.ubah_nama),
            ("Jadikan member", self.jadikan_member),
            ("Jadikan pelanggan biasa", self.jadikan_biasa),
            ("Hapus pelanggan", self.hapus),
        ]

    def lihat(self):
        tampilan.tampilkan_pelanggan(self.__service.semua())

    def tambah(self):
        pelanggan = self.__service.tambah(
            InputTeks.ask("Nama"), InputYakin.ask("Daftar sebagai member?"))
        tampilan.pesan_sukses(f"{pelanggan} tersimpan.")

    def ubah_nama(self):
        self.lihat()
        pelanggan = self.__service.cari_nomor(InputAngka.ask("Nomor pelanggan"))
        self.__service.ubah_nama(pelanggan.id, InputTeks.ask("Nama baru", default=pelanggan.nama))
        tampilan.pesan_sukses("Nama pelanggan diperbarui.")

    def jadikan_member(self):
        self.lihat()
        pelanggan = self.__service.cari_nomor(InputAngka.ask("Nomor pelanggan"))
        self.__service.jadikan_member(pelanggan.id)
        tampilan.pesan_sukses(f"{pelanggan.nama} sekarang menjadi member.")

    def jadikan_biasa(self):
        self.lihat()
        pelanggan = self.__service.cari_nomor(InputAngka.ask("Nomor pelanggan"))
        if pelanggan.poin:
            tampilan.pesan_info(f"{pelanggan.poin} poin milik {pelanggan.nama} akan hangus.")
            if not InputYakin.ask("Lanjutkan?"):
                return
        self.__service.jadikan_biasa(pelanggan.id)
        tampilan.pesan_sukses(f"{pelanggan.nama} sekarang menjadi pelanggan biasa.")

    def hapus(self):
        self.lihat()
        pelanggan = self.__service.cari_nomor(InputAngka.ask("Nomor pelanggan"))
        if InputYakin.ask("Yakin hapus pelanggan ini?"):
            self.__service.hapus(pelanggan.id)
            tampilan.pesan_sukses(f"{pelanggan.nama} dihapus.")
