from abc import ABC, abstractmethod

from rich.panel import Panel

from coffeeshop.exceptions import CoffeeShopError
from coffeeshop.tampilan import InputTeks, console, pesan_error, pesan_info


class Layar(ABC):
    """Class abstrak untuk semua layar bermenu.

    Perulangan menu dan penanganan error cukup ditulis sekali di sini.
    Class turunan hanya mengisi JUDUL dan daftar_aksi().
    """

    JUDUL = ""
    LABEL_KELUAR = "Kembali"

    def __init__(self):
        self._aktif = True

    @abstractmethod
    def daftar_aksi(self):
        """Mengembalikan list berisi pasangan (label, method)."""

    def sebelum_menu(self):
        """Boleh di-override untuk menampilkan data di atas menu."""

    def jalankan(self):
        self._aktif = True
        while self._aktif:
            self.sebelum_menu()
            aksi = self.daftar_aksi()
            baris = [f"[bold]{i}[/] {label}" for i, (label, _) in enumerate(aksi, start=1)]
            baris.append(f"[bold]0[/] {self.LABEL_KELUAR}")
            console.print(Panel("\n".join(baris), title=self.JUDUL,
                                border_style="cyan", expand=False))
            pilihan = InputTeks.ask("Pilih", choices=[str(i) for i in range(len(aksi) + 1)])
            if pilihan == "0":
                break
            try:
                aksi[int(pilihan) - 1][1]()
            except (CoffeeShopError, ValueError, TypeError, OverflowError) as e:
                pesan_error(e)
            except KeyboardInterrupt:                 # Ctrl+C saat mengisi: batal, bukan keluar
                pesan_info("\nDibatalkan.")
