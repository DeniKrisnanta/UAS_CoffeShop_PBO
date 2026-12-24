"""Fungsi validasi yang dipakai bersama oleh class model."""


def wajib_int(nilai, nama):
    # bool adalah turunan int di Python, jadi harus ditolak secara khusus
    if isinstance(nilai, bool) or not isinstance(nilai, int):
        raise TypeError(f"{nama} harus berupa bilangan bulat, bukan {type(nilai).__name__}")
    return nilai


def wajib_teks(nilai, nama):
    if not isinstance(nilai, str):
        raise TypeError(f"{nama} harus berupa teks, bukan {type(nilai).__name__}")
    if not nilai.strip():
        raise ValueError(f"{nama} tidak boleh kosong")
    return nilai.strip()
