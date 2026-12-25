"""Titik masuk program: python -m coffeeshop"""
from coffeeshop.database import buka_koneksi
from coffeeshop.exceptions import DatabaseError
from coffeeshop.layar import LayarMenu, LayarPelanggan, LayarPesanan, LayarUtama
from coffeeshop.repository import MenuRepository, PelangganRepository, PesananRepository
from coffeeshop.service import MenuService, PelangganService, PesananService
from coffeeshop.tampilan import console, pesan_error


def rakit_aplikasi(conn):
    """Menyusun objek dari layer bawah ke atas: repository -> service -> layar."""
    menu_repo = MenuRepository(conn)
    pelanggan_repo = PelangganRepository(conn)
    pesanan_repo = PesananRepository(conn, pelanggan_repo)

    menu_service = MenuService(menu_repo)
    pelanggan_service = PelangganService(pelanggan_repo)
    pesanan_service = PesananService(pesanan_repo, menu_repo, pelanggan_repo)

    return LayarUtama(
        LayarPesanan(pesanan_service, menu_service, pelanggan_service),
        LayarMenu(menu_service),
        LayarPelanggan(pelanggan_service),
        pesanan_service)


def main():
    try:
        conn = buka_koneksi()
    except DatabaseError as e:
        pesan_error(e)
        return
    try:
        rakit_aplikasi(conn).jalankan()
    except (KeyboardInterrupt, EOFError):
        console.print()
    finally:                                          # selalu dijalankan
        conn.close()
        console.print("Sampai jumpa!")


if __name__ == "__main__":
    main()
