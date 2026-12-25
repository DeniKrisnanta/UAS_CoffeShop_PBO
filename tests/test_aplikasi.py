"""Pengujian otomatis: python -m unittest"""
import unittest

from coffeeshop.data_contoh import isi_data
from coffeeshop.database import buka_koneksi
from coffeeshop.exceptions import (
    DataMasihDipakaiError, DataTidakDitemukanError, KodeDuplikatError, MenuTidakTersediaError,
    PembayaranKurangError, PesananKosongError, PesananSudahSelesaiError,
)
from coffeeshop.model import Makanan, Member, MenuItem, Minuman
from coffeeshop.repository import MenuRepository, PelangganRepository, PesananRepository
from coffeeshop.service import MenuService, PelangganService, PesananService


class TestModel(unittest.TestCase):
    def test_menu_item_abstrak(self):
        with self.assertRaises(TypeError):
            MenuItem("X", "X", 1000)

    def test_polymorphism_harga(self):
        self.assertEqual(Minuman("A", "Latte", 22000, "L", "dingin").hitung_harga(), 30000)
        self.assertEqual(Makanan("B", "Mie", 18000, 4).hitung_harga(), 20000)

    def test_validasi(self):
        for harga in (0, -5):
            with self.assertRaises(ValueError):
                Minuman("A", "Latte", harga)
        with self.assertRaises(TypeError):
            Minuman("A", "Latte", "22000")
        with self.assertRaises(ValueError):
            Makanan("B", "Mie", 18000, 6)
        with self.assertRaises(ValueError):
            Member("   ")


class TestAplikasi(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")          # database sementara di memori
        isi_data(self.conn)
        menu_repo = MenuRepository(self.conn)
        pelanggan_repo = PelangganRepository(self.conn)
        self.menu = MenuService(menu_repo)
        self.pelanggan = PelangganService(pelanggan_repo)
        self.pesanan = PesananService(
            PesananRepository(self.conn, pelanggan_repo), menu_repo, pelanggan_repo)
        self.nomor = self.pesanan.buat(1).nomor       # pesanan milik Budi (member)

    def tearDown(self):
        self.conn.close()

    # ---------- 6 skenario dari README UTS ----------

    def test_pesanan_normal(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 2, ukuran="L", suhu="dingin")
        self.pesanan.tambah_item(self.nomor, "MK01", 1, level_pedas=4)
        pesanan, kembalian, poin = self.pesanan.bayar(self.nomor, 100000)
        self.assertEqual((pesanan.hitung_total(), kembalian, poin), (80000, 20000, 8))
        self.assertEqual(self.pelanggan.cari(1).poin, 8)
        self.assertTrue(self.pesanan.cari(self.nomor).selesai)

    def test_uang_kurang(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        with self.assertRaises(PembayaranKurangError) as konteks:
            self.pesanan.bayar(self.nomor, 20000)
        self.assertEqual(konteks.exception.kekurangan, 2000)
        self.assertFalse(self.pesanan.cari(self.nomor).selesai)

    def test_kode_menu_salah(self):
        with self.assertRaises(MenuTidakTersediaError):
            self.pesanan.tambah_item(self.nomor, "MN99", 1)

    def test_menu_habis(self):
        self.menu.ganti_ketersediaan("MN02")
        with self.assertRaises(MenuTidakTersediaError):
            self.pesanan.tambah_item(self.nomor, "MN02", 1)

    def test_jumlah_melebihi_batas(self):
        with self.assertRaises(ValueError):
            self.pesanan.tambah_item(self.nomor, "MN01", 25)
        self.assertEqual(self.pesanan.cari(self.nomor).daftar_item, ())

    def test_dibayar_dua_kali(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        self.pesanan.bayar(self.nomor, 50000)
        with self.assertRaises(PesananSudahSelesaiError):
            self.pesanan.bayar(self.nomor, 50000)
        with self.assertRaises(PesananSudahSelesaiError):
            self.pesanan.batalkan(self.nomor)

    # ---------- basis data ----------

    def test_pesanan_kosong(self):
        with self.assertRaises(PesananKosongError):
            self.pesanan.bayar(self.nomor, 50000)

    def test_crud_menu(self):
        self.menu.tambah("minuman", "mn10", "Kopi 'Bali'", 15000)
        self.menu.ubah("MN10", "Kopi Bali", 17000)
        self.assertEqual(self.menu.cari("mn10").harga, 17000)
        self.menu.hapus("MN10")
        with self.assertRaises(MenuTidakTersediaError):
            self.menu.cari("MN10")

    def test_kode_duplikat(self):
        with self.assertRaises(KodeDuplikatError):
            self.menu.tambah("makanan", "MN01", "Lain", 1000)

    def test_hapus_data_yang_dipakai(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        with self.assertRaises(DataMasihDipakaiError):
            self.menu.hapus("MN01")
        with self.assertRaises(DataMasihDipakaiError):
            self.pelanggan.hapus(1)

    def test_batalkan_menghapus_item(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        self.pesanan.batalkan(self.nomor)
        sisa = self.conn.execute("SELECT COUNT(*) FROM item_pesanan").fetchone()[0]
        self.assertEqual(sisa, 0)

    def test_riwayat_tidak_ikut_harga_baru(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        self.menu.ubah("MN01", "Latte", 99000)
        self.assertEqual(self.pesanan.cari(self.nomor).hitung_total(), 22000)

    def test_jadikan_member(self):
        self.pelanggan.jadikan_member(2)
        self.assertIsInstance(self.pelanggan.cari(2), Member)

    def test_jadikan_biasa(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 1)
        self.pesanan.bayar(self.nomor, 22000)
        self.pelanggan.jadikan_biasa(1)
        budi = self.pelanggan.cari(1)
        self.assertNotIsInstance(budi, Member)
        self.assertEqual(budi.poin, 0)
        with self.assertRaises(ValueError):
            self.pelanggan.jadikan_biasa(1)

    def test_nomor_urut_setelah_hapus(self):
        self.pelanggan.tambah("Citra")                # Budi, Ani, Citra
        self.pelanggan.hapus(self.pelanggan.cari_nomor(2).id)
        self.assertEqual(self.pelanggan.cari_nomor(2).nama, "Citra")
        for nomor in (0, -1, 3):
            with self.assertRaises(DataTidakDitemukanError):
                self.pelanggan.cari_nomor(nomor)

    def test_rekap(self):
        self.pesanan.tambah_item(self.nomor, "MN01", 2)
        self.assertEqual(self.pesanan.rekap_per_menu(), [])   # belum lunas tidak dihitung
        self.pesanan.bayar(self.nomor, 44000)
        baris = self.pesanan.rekap_per_menu()[0]
        self.assertEqual((baris["nama"], baris["terjual"], baris["pendapatan"]), ("Latte", 2, 44000))


if __name__ == "__main__":
    unittest.main()
