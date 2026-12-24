from coffeeshop.model.pelanggan import Pelanggan
from coffeeshop.model.poin_mixin import PoinMixin


class Member(PoinMixin, Pelanggan):                   # multiple inheritance + mixin
    JENIS = "member"
    BELANJA_PER_POIN = 10000

    def __init__(self, nama, id_pelanggan=None, poin=0):
        super().__init__(nama, id_pelanggan)          # PoinMixin, lalu Pelanggan
        self.tambah_poin(poin)

    def proses_pembelian(self, total):                # override
        poin_baru = total // Member.BELANJA_PER_POIN
        self.tambah_poin(poin_baru)
        return poin_baru

    def __str__(self):
        return f"Member {self.nama} (poin: {self.poin})"
