def rupiah(nilai):
    """80000 -> 'Rp80.000'"""
    return f"Rp{nilai:,}".replace(",", ".")
