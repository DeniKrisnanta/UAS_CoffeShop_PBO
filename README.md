# Kasir Coffee Shop

Aplikasi kasir coffee shop berbasis terminal (TUI) untuk tugas UAS Pemrograman Berorientasi Objek. Dibuat dengan Python, database SQLite, dan library Rich untuk tampilan tabel dan panel di terminal.

Proyek ini adalah pengembangan dari proyek UTS kelompok kami, [Tugas-P9-PBO](https://github.com/GANTI-USERNAME/Tugas-P9-PBO). Class domain dan aturan harga diambil dari proyek tersebut, sedangkan struktur kodenya kami bangun ulang dengan pemisahan layer dan penyimpanan di database.

## Anggota Kelompok

| No | Nama | NIM |
|---|---|---|
| 1 | I Gede Eka Parjana Putra | 2501010004 |
| 2 | I Gde Bintang Askha Abimanyu | 2501010005 |
| 3 | Dewa Ade Deni Krisnanta | 2501010031 |

## Daftar Isi

1. [Deskripsi dan Studi Kasus](#deskripsi-dan-studi-kasus)
2. [Proses Bisnis](#proses-bisnis)
3. [Rancangan Class](#rancangan-class)
4. [Struktur Basis Data](#struktur-basis-data)
5. [Fitur dan Tangkapan Layar](#fitur-dan-tangkapan-layar)
6. [Pembagian Tugas](#pembagian-tugas)
7. [Instalasi dan Cara Menjalankan](#instalasi-dan-cara-menjalankan)

## Deskripsi dan Studi Kasus

Sebuah coffee shop menjual dua jenis menu, yaitu minuman dan makanan. Kasir mencatat pesanan pelanggan, menghitung total, lalu menerima pembayaran.

Masalahnya, harga akhir setiap menu bisa berbeda dari harga dasarnya. Minuman bertambah mahal menurut ukuran dan suhu, sedangkan makanan bertambah mahal jika level pedasnya tinggi. Pelanggan yang terdaftar sebagai member juga mengumpulkan poin dari setiap belanja. Kalau dihitung manual, total mudah salah, poin sulit dilacak, dan riwayat penjualan tidak tercatat rapi.

Aplikasi ini membantu kasir untuk:

- mengelola daftar menu beserta harga dan status tersedia atau habis,
- mendaftarkan pelanggan biasa maupun member,
- mencatat pesanan dengan harga yang dihitung otomatis sesuai pilihan pelanggan,
- memproses pembayaran, menghitung kembalian, dan menambah poin member,
- melanjutkan pesanan yang belum dibayar atau membatalkannya,
- melihat riwayat pesanan dan laporan penjualan per menu.

## Proses Bisnis

```mermaid
flowchart LR
    A[Pelanggan<br>datang] --> B[Kasir membuat<br>pesanan]
    B --> C[Kasir memasukkan<br>menu dan pilihannya]
    C --> D{Menu<br>tersedia?}
    D -- Tidak --> X[Item ditolak]
    D -- Ya --> E[Aplikasi menghitung<br>harga dan total]
    E --> F[Pelanggan<br>membayar]
    F --> G{Uang<br>cukup?}
    G -- Tidak --> H[Pembayaran ditolak]
    G -- Ya --> I[Pesanan lunas,<br>kembalian dihitung]
    I --> J[Member mendapat poin]
```

1. **Buat pesanan.** Kasir memilih pelanggan dari daftar. Pelanggan baru didaftarkan dulu lewat menu Kelola pelanggan.
2. **Tambah item.** Kasir memasukkan kode menu, pilihan (ukuran dan suhu untuk minuman, level pedas untuk makanan), dan jumlah. Menu yang sedang habis langsung ditolak.
3. **Bayar.** Jika uang kurang dari total, pembayaran ditolak dan pesanan tetap bisa dilanjutkan. Jika cukup, pesanan berstatus lunas dan member mendapat 1 poin untuk setiap belanja Rp10.000.
4. **Batalkan.** Pesanan yang belum dibayar boleh dibatalkan. Pesanan yang sudah lunas tidak bisa diubah, dibayar lagi, atau dibatalkan.
5. **Laporan.** Hanya pesanan yang sudah lunas yang dihitung dalam laporan penjualan.

Status lunas dan penambahan poin selalu disimpan bersamaan dalam satu transaksi database. Jika salah satunya gagal, keduanya dibatalkan (rollback), sehingga poin member tidak pernah berbeda dengan riwayat pesanannya.

Harga setiap item dikunci saat dipesan. Jika harga menu diubah kemudian, total pesanan lama tidak ikut berubah.

### Aturan harga

| Jenis | Aturan | Contoh |
|---|---|---|
| Minuman | Harga dasar + ukuran (S +Rp0, M +Rp3.000, L +Rp6.000) + Rp2.000 jika dingin | Latte L dingin: Rp22.000 + Rp6.000 + Rp2.000 = Rp30.000 |
| Makanan | Harga dasar + Rp2.000 jika level pedas 4 atau 5 | Mie Pedas level 4: Rp18.000 + Rp2.000 = Rp20.000 |
| Poin member | 1 poin untuk setiap belanja Rp10.000 | Belanja Rp80.000 = 8 poin |

### Aturan bisnis

| Kode | Aturan | Dicek di |
|---|---|---|
| AB-01 | Harga menu harus bilangan bulat lebih dari 0 | `MenuItem.harga` |
| AB-02 | Ukuran hanya S, M, L dan suhu hanya panas atau dingin | `Minuman.ukuran`, `Minuman.suhu` |
| AB-03 | Level pedas 0 sampai 5 | `Makanan.level_pedas` |
| AB-04 | Nama pelanggan tidak boleh kosong | `Pelanggan.nama` |
| AB-05 | Jumlah tiap item 1 sampai 20 | `ItemPesanan.jumlah` |
| AB-06 | Menu harus ada di daftar dan sedang tersedia | `MenuRepository.cari()`, `Pesanan.tambah_item()` |
| AB-07 | Pesanan lunas tidak boleh diubah, dibayar lagi, atau dibatalkan | `Pesanan.pastikan_belum_selesai()` |
| AB-08 | Pesanan kosong tidak boleh dibayar | `Pesanan.selesaikan()` |
| AB-09 | Uang bayar minimal sebesar total | `Pesanan.selesaikan()` |
| AB-10 | Poin tidak boleh ditambah dengan nilai negatif | `PoinMixin.tambah_poin()` |
| AB-11 | Kode menu harus unik | `MenuRepository.tambah()` |
| AB-12 | Menu dan pelanggan yang tercatat di pesanan tidak boleh dihapus | `hapus()` di repository |

## Rancangan Class

### Arsitektur

Kode dibagi menjadi empat layer. Setiap layer hanya memanggil layer di bawahnya.

```mermaid
flowchart LR
    L["Layar<br>(layar/)"] --> S["Service<br>(service/)"]
    S --> R["Repository<br>(repository/)"]
    S --> M["Model<br>(model/)"]
    R --> M
    R --> DB[("SQLite<br>coffeeshop.db")]
```

| Layer | Tugas |
|---|---|
| **Layar** | Menampilkan menu dan tabel, membaca input kasir. Tidak berisi aturan bisnis maupun SQL. |
| **Service** | Menjalankan alur kerja, misalnya membayar: mengambil pesanan, meminta model mengecek aturan, lalu menyimpan hasilnya. |
| **Repository** | Satu-satunya tempat yang berisi query SQL. Semua query memakai parameter `?`. Mengubah baris tabel menjadi objek, dan sebaliknya. |
| **Model** | Objek data beserta validasi dan perhitungannya, misalnya `hitung_harga()` dan `selesaikan()`. Tidak mengenal database maupun tampilan. |

### Diagram class model

```mermaid
classDiagram
    class MenuItem {
        <<abstract>>
        #_kode
        #_nama
        -__harga
        -__tersedia
        +dari_string(teks)$
        +validasi_harga(nilai)$
        +hitung_harga()*
        +pilihan()*
        +tandai_habis()
        +tandai_tersedia()
    }
    class Minuman {
        -__ukuran
        -__suhu
        +hitung_harga()
        +pilihan()
    }
    class Makanan {
        -__level_pedas
        +hitung_harga()
        +pilihan()
    }
    class Pelanggan {
        -__id
        -__nama
        +poin
        +proses_pembelian(total)
    }
    class PoinMixin {
        <<mixin>>
        -__poin
        +tambah_poin(jumlah)
    }
    class Member {
        +proses_pembelian(total)
    }
    class ItemPesanan {
        -__menu
        -__jumlah
        -__harga_satuan
        +hitung_subtotal()
    }
    class Pesanan {
        -__nomor
        -__pelanggan
        -__tanggal
        -__daftar_item
        -__selesai
        +tambah_item(menu, jumlah)
        +hitung_total()
        +selesaikan(uang_dibayar)
        +pastikan_belum_selesai(aksi)
    }
    MenuItem <|-- Minuman
    MenuItem <|-- Makanan
    Pelanggan <|-- Member
    PoinMixin <|-- Member
    Pesanan "0..*" o-- "1" Pelanggan : untuk
    Pesanan "1" *-- "0..*" ItemPesanan : berisi
    ItemPesanan "0..*" --> "1" MenuItem : menu
```

Keterangan: `+` publik, `#` protected (`_nama`), `-` private (`__nama`), `*` method abstrak, `$` static atau class method.

### Diagram class layar, service, repository, dan exception

```mermaid
classDiagram
    class Layar {
        <<abstract>>
        +JUDUL
        +LABEL_KELUAR
        +daftar_aksi()*
        +sebelum_menu()
        +jalankan()
    }
    Layar <|-- LayarUtama
    Layar <|-- LayarMenu
    Layar <|-- LayarPelanggan
    Layar <|-- LayarPesanan
    Layar <|-- LayarDetailPesanan
    LayarMenu --> MenuService
    LayarPelanggan --> PelangganService
    LayarPesanan --> PesananService
    LayarPesanan ..> LayarDetailPesanan : membuka
    MenuService --> MenuRepository
    PelangganService --> PelangganRepository
    PesananService --> PesananRepository
    PesananService --> MenuRepository
    PesananService --> PelangganRepository
    PesananRepository --> PelangganRepository
```

```mermaid
classDiagram
    direction LR
    Exception <|-- CoffeeShopError
    CoffeeShopError <|-- MenuTidakTersediaError
    CoffeeShopError <|-- PembayaranKurangError
    CoffeeShopError <|-- PesananError
    PesananError <|-- PesananKosongError
    PesananError <|-- PesananSudahSelesaiError
    CoffeeShopError <|-- KodeDuplikatError
    CoffeeShopError <|-- DataMasihDipakaiError
    CoffeeShopError <|-- DataTidakDitemukanError
    CoffeeShopError <|-- DatabaseError
```

### Daftar class

| Class | File | Tanggung jawab |
|---|---|---|
| `MenuItem` (abstrak) | `model/menu_item.py` | Data menu: kode, nama, harga dasar, dan status tersedia. Mewajibkan subclass membuat `hitung_harga()` dan `pilihan()`. |
| `Minuman`, `Makanan` | `model/minuman.py`, `model/makanan.py` | Aturan harga masing-masing jenis (override `hitung_harga()`). |
| `Pelanggan` | `model/pelanggan.py` | Data pelanggan biasa. Nama divalidasi tidak boleh kosong. |
| `PoinMixin` | `model/poin_mixin.py` | Menyimpan poin. Poin hanya bisa bertambah lewat `tambah_poin()`. |
| `Member` | `model/member.py` | Gabungan `Pelanggan` dan `PoinMixin`. Mendapat poin dari setiap belanja. |
| `ItemPesanan` | `model/item_pesanan.py` | Satu baris pesanan: menu, jumlah, dan harga saat dipesan. |
| `Pesanan` | `model/pesanan.py` | Kumpulan item, total, dan aturan pembayaran. |
| `MenuRepository`, `PelangganRepository`, `PesananRepository` | `repository/` | Query SQL untuk masing-masing tabel. `PesananRepository` juga berisi query laporan dengan `JOIN` dan `GROUP BY`. |
| `MenuService`, `PelangganService`, `PesananService` | `service/` | Alur kerja dan aturan yang melibatkan database. `PesananService` menggantikan class `Kasir` dari UTS. |
| `Layar` (abstrak) | `layar/layar.py` | Pola menu berulang: tampil, pilih, proses, sampai memilih 0. Menangkap semua `CoffeeShopError`, `ValueError`, dan `TypeError`. |
| `LayarUtama`, `LayarMenu`, `LayarPelanggan`, `LayarPesanan`, `LayarDetailPesanan` | `layar/` | Isi masing-masing menu. |
| `InputTeks`, `InputAngka`, `InputYakin` | `tampilan.py` | Turunan `Prompt` dari Rich dengan pesan kesalahan berbahasa Indonesia. |

### Penerapan konsep OOP

| Konsep | Penerapan |
|---|---|
| **Class dan objek** | 33 class (termasuk 10 class exception) yang dipisah per layer. |
| **Encapsulation** | Atribut protected (`_kode`, `_nama`) dan private (`__harga`, `__poin`, `__selesai`) diakses lewat `@property`. Setter melakukan validasi, misalnya harga harus lebih dari 0. `kode` dan `poin` tidak punya setter, sehingga poin hanya bisa berubah lewat `tambah_poin()`. |
| **Inheritance** | `Minuman` dan `Makanan` mewarisi `MenuItem`; `Member` mewarisi `PoinMixin` dan `Pelanggan` (multiple inheritance); semua layar mewarisi `Layar`; semua exception mewarisi `CoffeeShopError`. |
| **Polymorphism** | `hitung_harga()` dan `pilihan()` di-override `Minuman` dan `Makanan`. `proses_pembelian()` di-override `Member`. `Pesanan` dan repository cukup memanggil method tersebut tanpa memeriksa jenis objeknya. `LayarDetailPesanan` meng-override `sebelum_menu()`, dan `LayarUtama` meng-override label pilihan 0 menjadi "Keluar". |
| **Abstraction** | `MenuItem` dan `Layar` mewarisi `ABC` dan memakai `@abstractmethod`, sehingga tidak bisa dibuat objeknya secara langsung. |

## Struktur Basis Data

Database SQLite tersimpan di `coffeeshop.db` pada folder proyek. Foreign key diaktifkan dengan `PRAGMA foreign_keys = ON`.

```mermaid
erDiagram
    PELANGGAN ||--o{ PESANAN : membuat
    PESANAN ||--o{ ITEM_PESANAN : berisi
    MENU ||--o{ ITEM_PESANAN : dipesan
    MENU {
        TEXT kode PK
        TEXT nama
        TEXT jenis
        INTEGER harga
        INTEGER tersedia
    }
    PELANGGAN {
        INTEGER id PK
        TEXT nama
        TEXT jenis
        INTEGER poin
    }
    PESANAN {
        INTEGER id PK
        INTEGER pelanggan_id FK
        TEXT tanggal
        INTEGER selesai
    }
    ITEM_PESANAN {
        INTEGER id PK
        INTEGER pesanan_id FK
        TEXT kode_menu FK
        INTEGER jumlah
        INTEGER harga_satuan
        TEXT ukuran
        TEXT suhu
        INTEGER level_pedas
    }
```

### Tabel `menu`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `kode` | TEXT | Primary key, misalnya `MN01` |
| `nama` | TEXT | Wajib |
| `jenis` | TEXT | `minuman` atau `makanan` |
| `harga` | INTEGER | Harga dasar dalam rupiah, harus lebih dari 0 |
| `tersedia` | INTEGER | 1 tersedia, 0 habis |

### Tabel `pelanggan`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment |
| `nama` | TEXT | Wajib |
| `jenis` | TEXT | `biasa` atau `member` |
| `poin` | INTEGER | Default 0, tidak boleh negatif |

### Tabel `pesanan`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment. Dipakai sebagai nomor pesanan |
| `pelanggan_id` | INTEGER | Foreign key ke `pelanggan(id)` |
| `tanggal` | TEXT | Waktu pesanan dibuat |
| `selesai` | INTEGER | 0 belum bayar, 1 lunas |

### Tabel `item_pesanan`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment |
| `pesanan_id` | INTEGER | Foreign key ke `pesanan(id)`, `ON DELETE CASCADE` |
| `kode_menu` | TEXT | Foreign key ke `menu(kode)` |
| `jumlah` | INTEGER | 1 sampai 20 |
| `harga_satuan` | INTEGER | Harga akhir per item saat dipesan |
| `ukuran` | TEXT | Khusus minuman: S, M, atau L |
| `suhu` | TEXT | Khusus minuman: panas atau dingin |
| `level_pedas` | INTEGER | Khusus makanan: 0 sampai 5 |

Relasi:

- Satu pelanggan bisa membuat banyak pesanan (1 : N).
- Satu pesanan berisi banyak item (1 : N). Jika pesanan dibatalkan, item-itemnya ikut terhapus (`ON DELETE CASCADE`).
- Satu menu bisa muncul di banyak item pesanan (1 : N).
- Menu atau pelanggan yang sudah tercatat di pesanan tidak bisa dihapus. Aplikasi menampilkan pesan `DataMasihDipakaiError`.

Rupiah disimpan sebagai `INTEGER` agar tidak ada selisih pembulatan desimal.

### Operasi CRUD

| Operasi | Menu | Pelanggan | Pesanan |
|---|---|---|---|
| Create | Tambah menu | Tambah pelanggan | Buat pesanan, tambah item |
| Read | Lihat menu | Lihat pelanggan | Riwayat, detail, laporan |
| Update | Ubah nama dan harga, tandai habis atau tersedia | Ubah nama, jadikan member atau pelanggan biasa | Bayar |
| Delete | Hapus menu | Hapus pelanggan | Batalkan pesanan |

## Fitur dan Tangkapan Layar

### Menu utama

Aplikasi berjalan dalam perulangan menu. Pilihan `0` di submenu kembali ke menu sebelumnya, dan `0` di menu utama menutup aplikasi.

![Menu utama](docs/menu-utama.png)

### 1. Pesanan

Buat pesanan baru, buka pesanan yang belum dibayar, dan lihat riwayat pesanan. Di dalam pesanan, kasir bisa menambah item, membayar, atau membatalkan pesanan.

Harga setiap item dihitung otomatis sesuai pilihan pelanggan.

![Pesanan](docs/pesanan.png)

Pembayaran yang kurang langsung ditolak dengan `PembayaranKurangError`. Jika cukup, aplikasi menampilkan kembalian dan poin yang didapat member.

![Pembayaran](docs/pembayaran.png)

### 2. Kelola Menu

Tambah, lihat, ubah nama dan harga, tandai habis atau tersedia, dan hapus menu. Kode menu tidak boleh sama.

![Kelola menu](docs/kelola-menu.png)

### 3. Kelola Pelanggan

Tambah, lihat, ubah nama, jadikan member atau pelanggan biasa, dan hapus pelanggan. Nomor di tabel adalah nomor urut, sehingga tetap berurutan setelah ada pelanggan yang dihapus. Saat member dijadikan pelanggan biasa, poinnya hangus setelah kasir mengonfirmasi.

![Kelola pelanggan](docs/kelola-pelanggan.png)

### 4. Laporan Penjualan

Jumlah terjual dan pendapatan setiap menu dari pesanan yang sudah lunas, beserta totalnya.

![Laporan penjualan](docs/laporan.png)

### Penanganan kesalahan

Semua kesalahan yang bisa diperkirakan memakai custom exception turunan `CoffeeShopError`. Exception ini ditangkap di `Layar.jalankan()`, ditampilkan sebagai panel "Gagal" beserta kode aturannya, lalu menu muncul kembali tanpa aplikasi berhenti. Error teknis dari `sqlite3` diubah menjadi custom exception dengan `raise ... from e`.

| Exception | Kapan muncul |
|---|---|
| `MenuTidakTersediaError` | Kode menu tidak ada, atau menu sedang habis |
| `PembayaranKurangError` | Uang yang dibayarkan kurang dari total |
| `PesananKosongError` | Membayar pesanan yang belum berisi item |
| `PesananSudahSelesaiError` | Mengubah, membayar lagi, atau membatalkan pesanan yang sudah lunas |
| `KodeDuplikatError` | Kode menu sudah dipakai |
| `DataMasihDipakaiError` | Menghapus menu atau pelanggan yang sudah tercatat di pesanan |
| `DataTidakDitemukanError` | Nomor pelanggan atau pesanan tidak ada |
| `DatabaseError` | Database gagal dibuka atau ditulis |

Input yang tidak sesuai aturan, misalnya harga 0 atau jumlah 25, memakai `ValueError` dan `TypeError` bawaan Python dan ditangani dengan cara yang sama.

## Pembagian Tugas


| Anggota | Tugas | Branch |
|---|---|---|
| **Eka** | membuat service (menu, pelanggan, pesanan), membuat model (makanan, minuman, menu_item), membuat testing| membuat-testing-dan-dokumentasi, membuat-service, up-model, nambahin-model-validasi-&-poin-mixin |
| **Bintang** | membuat model (pelanggan, member, item_pesanan, init) & membuat database dan data contoh | membuat-repository,membuat-database-&-data-contoh, membuat-model-pelanggan,member,item-pesanan-&-init,  |
| **Deni** | membuat 4 exception baru (KodeDuplikatError, DataMasihDipakaiError, DataTidakDitemukanError, DatabaseError), membuat tampilan UI | benerin-posisi-file-service, buat-tampilan, exception, projek-setup |

Setiap branch digabung ke `main` lewat pull request.

## Instalasi dan Cara Menjalankan

Kebutuhan: Python 3.10 atau lebih baru.

```bash
git clone https://github.com/DeniKrisnanta/UAS_CoffeShop_PBO
cd UAS_CoffeShop_PBO

python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass 
.venv\Scripts\activate    #opsional, jika keamanan powershell memblokir file script

pip install -r requirements.txt
```

Mengisi data contoh (opsional, cukup sekali):

```bash
python -m coffeeshop.data_contoh
```

Menjalankan aplikasi:

```bash
python -m coffeeshop
```

Menjalankan unit test (19 test):

```bash
python -m unittest -v
```

Database dibuat otomatis di `coffeeshop.db` saat aplikasi pertama kali dijalankan. Untuk mengulang dari database kosong, tutup aplikasi lalu hapus file tersebut. Tekan `Ctrl+C` saat mengisi data untuk membatalkan isian.

### Struktur folder

```
coffee-shop/
├── coffeeshop/
│   ├── __main__.py          # titik masuk aplikasi, menyusun semua layer
│   ├── database.py          # koneksi, skema SQLite, dan transaksi
│   ├── exceptions.py        # custom exception
│   ├── data_contoh.py       # data contoh
│   ├── tampilan.py          # tabel, panel, dan input (Rich)
│   ├── format_uang.py       # format rupiah
│   ├── model/               # MenuItem, Minuman, Makanan, Pelanggan, Member, Pesanan
│   ├── repository/          # query SQL
│   ├── service/             # alur kerja
│   └── layar/               # menu yang dilihat pengguna
├── tests/                   # unit test
├── docs/                    # tangkapan layar untuk README
├── coffeeshop.db            # file database (dibuat otomatis, tidak di-commit)
└── requirements.txt
```
