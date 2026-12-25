"""Semua urusan rich: tabel, panel, pesan, dan input."""
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from coffeeshop.format_uang import rupiah

console = Console()


# ---------- input (pesan salah diubah ke bahasa Indonesia) ----------

class InputTeks(Prompt):
    illegal_choice_message = "[red]Pilihan tidak tersedia, coba lagi"


class InputAngka(IntPrompt):
    validate_error_message = "[red]Masukkan bilangan bulat, tanpa titik atau koma"


class InputYakin(Confirm):
    validate_error_message = "[red]Jawab dengan y (ya) atau n (tidak)"


# ---------- pesan ----------

def pesan_sukses(teks):
    console.print(f"[green]{escape(teks)}[/]", highlight=False)


def pesan_info(teks):
    console.print(f"[yellow]{escape(teks)}[/]")


def pesan_error(error):
    kode = getattr(error, "kode_aturan", None)
    judul = f"Gagal ({kode})" if kode else "Gagal"
    console.print(Panel(escape(str(error)), title=judul, border_style="red", expand=False))


# ---------- tabel ----------

def _teks_pilihan(menu):
    return ", ".join(f"{nama.replace('_', ' ')} {nilai}" for nama, nilai in menu.pilihan().items())


def tampilkan_menu(daftar):
    if not daftar:
        pesan_info("Belum ada menu.")
        return
    tabel = Table(title="Daftar Menu", header_style="bold cyan")
    tabel.add_column("Kode", style="bold")
    tabel.add_column("Nama")
    tabel.add_column("Jenis")
    tabel.add_column("Harga dasar", justify="right")
    tabel.add_column("Status")
    for m in daftar:
        status = "[green]tersedia[/]" if m.tersedia else "[red]habis[/]"
        tabel.add_row(escape(m.kode), escape(m.nama), m.JENIS, rupiah(m.harga), status)
    console.print(tabel)


def tampilkan_pelanggan(daftar):
    if not daftar:
        pesan_info("Belum ada pelanggan.")
        return
    tabel = Table(title="Daftar Pelanggan", header_style="bold cyan")
    tabel.add_column("No", style="bold", justify="right")
    tabel.add_column("Nama")
    tabel.add_column("Jenis")
    tabel.add_column("Poin", justify="right")
    for nomor, p in enumerate(daftar, start=1):       # nomor urut, bukan id database
        tabel.add_row(str(nomor), escape(p.nama), p.JENIS, str(p.poin))
    console.print(tabel)


def tampilkan_daftar_pesanan(daftar):
    if not daftar:
        pesan_info("Belum ada pesanan.")
        return
    tabel = Table(title="Riwayat Pesanan", header_style="bold cyan")
    tabel.add_column("No", style="bold", justify="right")
    tabel.add_column("Tanggal")
    tabel.add_column("Pelanggan")
    tabel.add_column("Total", justify="right")
    tabel.add_column("Status")
    for p in daftar:
        status = "[green]lunas[/]" if p.selesai else "[yellow]belum bayar[/]"
        tabel.add_row(str(p.nomor), p.tanggal, escape(p.pelanggan.nama),
                      rupiah(p.hitung_total()), status)
    console.print(tabel)


def tampilkan_pesanan(pesanan):
    status = "LUNAS" if pesanan.selesai else "BELUM BAYAR"
    tabel = Table(title=f"Pesanan #{pesanan.nomor} - {escape(pesanan.pelanggan.nama)} ({status})",
                  header_style="bold cyan", show_footer=True)
    tabel.add_column("Menu", footer="TOTAL")
    tabel.add_column("Pilihan")
    tabel.add_column("Jumlah", justify="right")
    tabel.add_column("Harga", justify="right")
    tabel.add_column("Subtotal", justify="right", footer=rupiah(pesanan.hitung_total()))
    for item in pesanan.daftar_item:
        tabel.add_row(escape(item.menu.nama), _teks_pilihan(item.menu), str(item.jumlah),
                      rupiah(item.harga_satuan), rupiah(item.hitung_subtotal()))
    console.print(tabel)


def tampilkan_pembayaran(pesanan, uang, kembalian, poin):
    isi = (f"Total      {rupiah(pesanan.hitung_total())}\n"
           f"Dibayar    {rupiah(uang)}\n"
           f"Kembalian  [bold]{rupiah(kembalian)}[/]")
    if poin:
        isi += f"\nPoin       +{poin} (sekarang {pesanan.pelanggan.poin})"
    console.print(Panel(isi, title="Pembayaran berhasil", border_style="green", expand=False))


def tampilkan_rekap(rekap):
    if not rekap:
        pesan_info("Belum ada pesanan yang lunas.")
        return
    total = sum(b["pendapatan"] for b in rekap)
    tabel = Table(title="Laporan Penjualan per Menu", header_style="bold magenta", show_footer=True)
    tabel.add_column("Menu", footer="TOTAL")
    tabel.add_column("Terjual", justify="right", footer=str(sum(b["terjual"] for b in rekap)))
    tabel.add_column("Pendapatan", justify="right", footer=rupiah(total))
    for b in rekap:
        tabel.add_row(escape(b["nama"]), str(b["terjual"]), rupiah(b["pendapatan"]))
    console.print(tabel)
