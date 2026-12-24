"""Mengisi database dengan data contoh: python -m coffeeshop.data_contoh"""
from coffeeshop.database import buka_koneksi
from coffeeshop.model import Makanan, Member, Minuman, Pelanggan
from coffeeshop.repository import MenuRepository, PelangganRepository


def isi_data(conn):
    """Mengembalikan False jika database sudah berisi data."""
    menu_repo = MenuRepository(conn)
    pelanggan_repo = PelangganRepository(conn)
    if menu_repo.semua() or pelanggan_repo.semua():
        return False
    for teks in ("MN01|Latte|22000", "MN02|Americano|18000", "MN03|Matcha|24000"):
        menu_repo.tambah(Minuman.dari_string(teks))
    for teks in ("MK01|Mie Pedas|18000", "MK02|Nasi Goreng|25000", "MK03|Roti Bakar|15000"):
        menu_repo.tambah(Makanan.dari_string(teks))
    pelanggan_repo.tambah(Member("Budi"))
    pelanggan_repo.tambah(Pelanggan("Ani"))
    return True


if __name__ == "__main__":
    koneksi = buka_koneksi()
    try:
        berhasil = isi_data(koneksi)
    finally:
        koneksi.close()
    print("Data contoh tersimpan." if berhasil else "Database sudah berisi data, tidak ada yang diubah.")
