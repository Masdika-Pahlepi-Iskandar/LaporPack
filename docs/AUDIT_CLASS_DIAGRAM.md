# Audit Kesesuaian Class Diagram — LAPOR PACK

**Objek audit:** `CD Lapor Pack.png` dan source code project `lapor_pack_app`  
**Tanggal audit:** 4 Desember 2026  
**Metode:** pembacaan visual class diagram, pembacaan menyeluruh source code, pemeriksaan struktur class dengan `inspect`, serta eksekusi unit test dan kompilasi.  
**Ruang lingkup:** seluruh class inti pada diagram, atribut, method, relasi, penerapan OOP, serta class pendukung yang benar-benar ada di source code.

> Catatan penting: file `CD Lapor Pack.png` **tidak diubah**. Audit ini membedakan secara tegas antara (1) temuan, (2) rekomendasi, dan (3) perubahan yang benar-benar dilakukan.

---

## 1. Hasil Pembacaan Class Diagram

### 1.1 Daftar class pada diagram

Diagram berjudul **CLASS DIAGRAM — LAPOR PACK, Aplikasi Pengaduan Fasilitas Umum Berbasis Desktop GUI** memuat **9 class**:

| No | Class | Stereotype / Jenis | Keterangan |
|---|---|---|---|
| 1 | `User` | `<<abstract>>` | Basis class untuk pengguna |
| 2 | `Pengadu` | Class | Turunan `User`, warga yang membuat pengaduan |
| 3 | `Petugas` | Class | Turunan `User`, petugas yang memverifikasi dan menanggapi |
| 4 | `Kategori` | Class | Kategori pengaduan |
| 5 | `Pengaduan` | Class | Entitas laporan pengaduan |
| 6 | `Tanggapan` | Class | Tanggapan petugas terhadap pengaduan |
| 7 | `StatusPengaduan` | `<<enumeration>>` | Enum status pengaduan |
| 8 | `PengaduanController` | Class | Pengendali alur aplikasi |
| 9 | `PengaduanDAO` | Class | Data Access Object untuk SQLite |

### 1.2 Atribut dan method yang terbaca pada diagram

| Class | Atribut (visibility) | Method (visibility) |
|---|---|---|
| `User` | `- id : int`; `- nama : str` | `+ getNama() : str` |
| `Pengadu` | `- kontak : str` | `+ buatPengaduan(data : dict) : Pengaduan` |
| `Petugas` | `- username : str`; `- passwordHash : str` | `+ login(username : str, password : str) : bool`; `+ verifikasi(p : Pengaduan) : None`; `+ ubahStatus(p : Pengaduan, s : StatusPengaduan) : None` |
| `Kategori` | `- id : int`; `- nama : str` | `+ getNama() : str` |
| `Pengaduan` | `- id : int`; `- kode : str`; `- lokasi : str`; `- deskripsi : str`; `- foto : str`; `- status : StatusPengaduan`; `- tanggalDibuat : datetime`; `- pengadu : Pengadu`; `- kategori : Kategori`; `- petugas : Petugas` | `+ ubahStatus(status : StatusPengaduan) : None`; `+ getDetail() : dict` |
| `Tanggapan` | `- id : int`; `- isi : str`; `- tanggalDibuat : datetime`; `- petugas : Petugas` | `+ getIsi() : str` |
| `StatusPengaduan` | `MENUNGGU_VERIFIKASI`, `DIPROSES`, `SELESAI`, `DITOLAK` | — (enum) |
| `PengaduanController` | `- pengaduanDAO : PengaduanDAO` | `+ buatPengaduan(pengadu : Pengadu, data : dict) : Pengaduan`; `+ cariPengaduan(kode : str) : Pengaduan`; `+ verifikasiPengaduan(kode : str) : None`; `+ ubahStatus(kode : str, status : StatusPengaduan) : None`; `+ tambahTanggapan(kode : str, isi : str, p : Petugas) : None` |
| `PengaduanDAO` | `- connection : Connection` | `+ simpan(p : Pengaduan) : None`; `+ ambilSemua() : list[Pengaduan]`; `+ cariByKode(kode : str) : Pengaduan`; `+ updateStatus(kode : str, status : StatusPengaduan) : None`; `+ simpanTanggapan(kode : str, t : Tanggapan) : None` |

Seluruh atribut pada diagram diberi visibility **private** (`-`). Seluruh method diberi visibility **public** (`+`). Diagram **tidak menampilkan constructor** secara eksplisit.

### 1.3 Relasi pada diagram

| No | Class A | Relasi | Class B | Multiplicity | Label |
|---|---|---|---|---|---|
| 1 | `User` | Inheritance | `Pengadu` | — | — |
| 2 | `User` | Inheritance | `Petugas` | — | — |
| 3 | `Pengadu` | Association | `Pengaduan` | `1` — `0..*` | `mengirim` |
| 4 | `Petugas` | Association | `Pengaduan` | `0..1` — `0..*` | `menangani` |
| 5 | `Petugas` | Association | `Tanggapan` | `1` — `0..*` | `menulis` |
| 6 | `Kategori` | Association | `Pengaduan` | `1` — `0..*` | `mengelompokkan` |
| 7 | `Pengaduan` | Composition | `Tanggapan` | `1` ◆— `0..*` | `memiliki` |
| 8 | `Pengaduan` | Directed association | `StatusPengaduan` | `0..*` — `1` | `status` |
| 9 | `PengaduanController` | Directed association | `PengaduanDAO` | `1` — `1` | `menggunakan` |
| 10 | `PengaduanController` | Dependency | `Pengaduan` | — | — |
| 11 | `PengaduanDAO` | Dependency | `Pengaduan` | — | — |
| 12 | `PengaduanDAO` | Dependency | `Tanggapan` | — | — |

Tidak ditemukan relasi **aggregation** pada diagram. Legend diagram hanya memuat association, association berarah, composition, inheritance, dan dependency.

### 1.4 Bagian yang ambigu atau tidak dapat dibaca

Tidak ada bagian yang benar-benar buram. Namun terdapat beberapa hal yang secara UML tidak dinyatakan eksplisit:

1. **Constructor tidak digambar.** Diagram hanya memuat atribut dan operasi bisnis. Implementasi Python tetap memerlukan `__init__` pada setiap class.
2. **Tipe `Connection` pada `PengaduanDAO` bersifat generik.** Source code memakai `sqlite3.Connection` karena teknologi proyek adalah Python + SQLite. Ini adalah realisasi konkret dari tipe `Connection`, bukan class baru dalam domain.
3. **Nullability tidak dinotasikan.** Diagram menulis `id : int` dan `petugas : Petugas`, sedangkan objek yang belum disimpan memerlukan `id = None` dan relasi petugas memang `0..1`. Implementasi memakai `Optional[int]` dan `Optional[Petugas]`. Penyesuaian ini dijelaskan pada bagian temuan.
4. **Class GUI dan exception tidak ada di diagram.** Diagram tampaknya dibatasi pada layer domain, controller, dan DAO. Source code memiliki layer GUI Flet dan exception hierarchy sebagai pendukung. Komponen tersebut dicatat sebagai **TAMBAHAN**, bukan sebagai class inti yang hilang.
5. **Arah dependency pada area kanan bawah.** Setelah diperbesar, terlihat dua dependency menuju `Pengaduan` dan satu dependency menuju `Tanggapan`; sumbernya adalah `PengaduanController` dan `PengaduanDAO`. Pembacaan ini dipakai pada tabel relasi.

---

## 2. Struktur Project dan Teknologi

**Bahasa:** Python 3.11.9 (kode kompatibel untuk Python 3.10+).  
**GUI:** Flet (`flet>=1.1`).  
**Basis data:** SQLite melalui modul bawaan `sqlite3`.  
**Pengujian:** `unittest`.  
**Arsitektur:** layered architecture sederhana: GUI → Controller → DAO → SQLite, dengan model domain sebagai objek yang dipetakan oleh DAO.

```
lapor_pack_app/
├── main.py                         # entry point Flet, koneksi DB, seeding akun petugas
├── requirements.txt                # dependensi (flet)
├── lapor_pack/
│   ├── __init__.py                 # ekspor buatKoneksi, PengaduanDAO, PengaduanController
│   ├── database.py                 # skema SQLite dan fungsi buatKoneksi()
│   ├── exceptions.py               # hierarchy exception domain
│   ├── models/
│   │   ├── user.py                 # User, Pengadu, Petugas, buatHash()
│   │   ├── kategori.py             # Kategori, DAFTAR_KATEGORI
│   │   ├── pengaduan.py            # Pengaduan dan aturan transisi status
│   │   ├── tanggapan.py            # Tanggapan
│   │   └── status.py               # StatusPengaduan (Enum)
│   ├── dao/
│   │   └── pengaduan_dao.py        # PengaduanDAO
│   ├── controller/
│   │   └── pengaduan_controller.py # PengaduanController
│   └── gui/
│       ├── app.py                  # AplikasiLaporPack
│       ├── halaman_warga.py        # HalamanBuat, HalamanLacak
│       ├── halaman_petugas.py      # HalamanLogin, HalamanDaftar, HalamanDetail
│       └── komponen.py             # fungsi-fungsi komponen UI Flet
├── tests/
│   └── test_lapor_pack.py          # 11 unit test backend
└── docs/
    ├── AUDIT_CLASS_DIAGRAM.md
    └── DOKUMENTASI_OOP.md
```

---

## 3. A. Tabel Kesesuaian Class

### 3.1 Class inti yang tercantum pada diagram

| No | Class Diagram | Implementasi Source Code | Status | Keterangan |
|---|---|---|---|---|
| 1 | `User` (`<<abstract>>`) | `lapor_pack/models/user.py` → `class User` | **SESUAI** | Tidak dapat diinstansiasi langsung melalui guard `__new__`; atribut privat; `getNama()` tersedia. |
| 2 | `Pengadu` | `lapor_pack/models/user.py` → `class Pengadu(User)` | **SESUAI** | Mewarisi `User`; memiliki `kontak` dan `buatPengaduan(data)`. |
| 3 | `Petugas` | `lapor_pack/models/user.py` → `class Petugas(User)` | **SESUAI** | Mewarisi `User`; memiliki `username`, `passwordHash`, `login()`, `verifikasi()`, dan `ubahStatus()`. |
| 4 | `Kategori` | `lapor_pack/models/kategori.py` → `class Kategori` | **SESUAI** | Memiliki `id`, `nama`, dan `getNama()`. |
| 5 | `Pengaduan` | `lapor_pack/models/pengaduan.py` → `class Pengaduan` | **SESUAI** | Seluruh atribut diagram tersedia; ditambah koleksi `_tanggapan` sebagai realisasi composition. |
| 6 | `Tanggapan` | `lapor_pack/models/tanggapan.py` → `class Tanggapan` | **SESUAI** | Memiliki `id`, `isi`, `tanggalDibuat`, `petugas`, dan `getIsi()`. |
| 7 | `StatusPengaduan` | `lapor_pack/models/status.py` → `class StatusPengaduan(Enum)` | **SESUAI** | Empat nilai enum sama persis. |
| 8 | `PengaduanController` | `lapor_pack/controller/pengaduan_controller.py` → `class PengaduanController` | **SESUAI** | Memiliki `_pengaduanDAO` dan lima method sesuai diagram, ditambah `daftarPengaduan()`. |
| 9 | `PengaduanDAO` | `lapor_pack/dao/pengaduan_dao.py` → `class PengaduanDAO` | **SESUAI** | Memiliki `_connection` dan lima method sesuai diagram, ditambah helper privat. |

**Hasil:** seluruh **9/9 class inti** pada diagram ditemukan di source code. Tidak ada class inti yang belum diimplementasikan.

### 3.2 Class tambahan di luar diagram

| No | Class | Lokasi | Status | Alasan keberadaan |
|---|---|---|---|---|
| 1 | `AplikasiLaporPack` | `lapor_pack/gui/app.py` | **TAMBAHAN** | Koordinator jendela utama, navigasi, dan state sesi GUI. |
| 2 | `HalamanBuat` | `lapor_pack/gui/halaman_warga.py` | **TAMBAHAN** | Form pembuatan pengaduan dan pemilihan foto. |
| 3 | `HalamanLacak` | `lapor_pack/gui/halaman_warga.py` | **TAMBAHAN** | Pencarian pengaduan dan timeline tanggapan. |
| 4 | `HalamanLogin` | `lapor_pack/gui/halaman_petugas.py` | **TAMBAHAN** | Form login petugas. |
| 5 | `HalamanDaftar` | `lapor_pack/gui/halaman_petugas.py` | **TAMBAHAN** | Tabel daftar seluruh pengaduan untuk petugas. |
| 6 | `HalamanDetail` | `lapor_pack/gui/halaman_petugas.py` | **TAMBAHAN** | Detail pengaduan, aksi verifikasi/status, dan tambah tanggapan. |
| 7 | `LaporPackError` | `lapor_pack/exceptions.py` | **TAMBAHAN** | Basis exception domain. |
| 8 | `ValidasiError` | `lapor_pack/exceptions.py` | **TAMBAHAN** | Kesalahan validasi input. |
| 9 | `PengaduanTidakDitemukanError` | `lapor_pack/exceptions.py` | **TAMBAHAN** | Kode pengaduan tidak ditemukan. |
| 10 | `StatusTidakValidError` | `lapor_pack/exceptions.py` | **TAMBAHAN** | Perpindahan status tidak diizinkan. |
| 11 | `AutentikasiError` | `lapor_pack/exceptions.py` | **TAMBAHAN** | Login gagal atau aksi tidak berhak. |

**Total class di source code:** 20 class (9 class inti + 11 class pendukung). Class pendukung tidak wajib ada pada diagram domain, tetapi diperlukan agar aplikasi desktop dapat berjalan dan menangani error secara terstruktur.

---

## 4. B. Tabel Kesesuaian Attributes

Keterangan tipe: `Optional[T]` adalah penulisan Python untuk nilai `T` atau `None`. Pada diagram UML, nullability tidak dinotasikan. Atribut `id` harus dapat bernilai `None` sebelum record disimpan; `petugas` memang berelasi `0..1` pada diagram.

| No | Class | Attribute pada Diagram | Attribute pada Code | Status |
|---|---|---|---|---|
| 1 | `User` | `- id : int` | `- _id : Optional[int]` | **SESUAI** — nullable untuk objek baru; getter/setter `id` tersedia. |
| 2 | `User` | `- nama : str` | `- _nama : str` | **SESUAI** |
| 3 | `Pengadu` | `- kontak : str` | `- _kontak : str` | **SESUAI** — string kosong dinormalisasi menjadi `"-"`. |
| 4 | `Petugas` | `- username : str` | `- _username : str` | **SESUAI** |
| 5 | `Petugas` | `- passwordHash : str` | `- _passwordHash : str` | **SESUAI** — hash PBKDF2-SHA256, bukan password mentah. |
| 6 | `Kategori` | `- id : int` | `- _id : Optional[int]` | **SESUAI** — nullable untuk objek baru. |
| 7 | `Kategori` | `- nama : str` | `- _nama : str` | **SESUAI** |
| 8 | `Pengaduan` | `- id : int` | `- _id : Optional[int]` | **SESUAI** — nullable untuk objek baru. |
| 9 | `Pengaduan` | `- kode : str` | `- _kode : str` | **SESUAI** — dibuat otomatis dengan format `LP-YYYYMMDD-XXXXXX`. |
| 10 | `Pengaduan` | `- lokasi : str` | `- _lokasi : str` | **SESUAI** |
| 11 | `Pengaduan` | `- deskripsi : str` | `- _deskripsi : str` | **SESUAI** |
| 12 | `Pengaduan` | `- foto : str` | `- _foto : str` | **SESUAI** — berisi path foto atau string kosong. |
| 13 | `Pengaduan` | `- status : StatusPengaduan` | `- _status : StatusPengaduan` | **SESUAI** — default `MENUNGGU_VERIFIKASI`. |
| 14 | `Pengaduan` | `- tanggalDibuat : datetime` | `- _tanggalDibuat : datetime` | **SESUAI** |
| 15 | `Pengaduan` | `- pengadu : Pengadu` | `- _pengadu : Pengadu` | **SESUAI** — non-null, divalidasi di constructor. |
| 16 | `Pengaduan` | `- kategori : Kategori` | `- _kategori : Kategori` | **SESUAI** — non-null, divalidasi di constructor. |
| 17 | `Pengaduan` | `- petugas : Petugas` | `- _petugas : Optional[Petugas]` | **SESUAI** — diagram memberi multiplicity `0..1` pada relasi Petugas–Pengaduan. |
| 18 | `Tanggapan` | `- id : int` | `- _id : Optional[int]` | **SESUAI** — nullable untuk objek baru. |
| 19 | `Tanggapan` | `- isi : str` | `- _isi : str` | **SESUAI** |
| 20 | `Tanggapan` | `- tanggalDibuat : datetime` | `- _tanggalDibuat : datetime` | **SESUAI** |
| 21 | `Tanggapan` | `- petugas : Petugas` | `- _petugas : Petugas` | **SESUAI** — non-null. |
| 22 | `PengaduanController` | `- pengaduanDAO : PengaduanDAO` | `- _pengaduanDAO : PengaduanDAO` | **SESUAI** — injeksi melalui constructor. |
| 23 | `PengaduanDAO` | `- connection : Connection` | `- _connection : sqlite3.Connection` | **SESUAI** — `sqlite3.Connection` adalah realisasi konkret tipe `Connection` pada teknologi proyek. |
| 24 | `Pengaduan` | — (tidak tercantum eksplisit; implisit dari composition) | `- _tanggapan : List[Tanggapan]` | **TAMBAHAN** — diperlukan untuk merealisasikan composition `Pengaduan ◆— 0..* Tanggapan`. |

**Hasil:** **23/23 atribut diagram** tersedia. Terdapat **1 atribut tambahan** `_tanggapan` yang merupakan konsekuensi langsung dari relasi composition, bukan duplikasi atau atribut liar. Lima atribut memakai varian nullable yang dijustifikasi (`User._id`, `Kategori._id`, `Pengaduan._id`, `Tanggapan._id`, `Pengaduan._petugas`).

---

## 5. C. Tabel Kesesuaian Methods

### 5.1 Method yang tercantum pada diagram

| No | Class | Method pada Diagram | Method pada Code | Status |
|---|---|---|---|---|
| 1 | `User` | `+ getNama() : str` | `+ getNama() -> str` | **SESUAI** |
| 2 | `Pengadu` | `+ buatPengaduan(data : dict) : Pengaduan` | `+ buatPengaduan(data: dict) -> Pengaduan` | **SESUAI** — memvalidasi `lokasi`, `deskripsi`, `kategori`, lalu membuat `Pengaduan`. |
| 3 | `Petugas` | `+ login(username : str, password : str) : bool` | `+ login(username: str, password: str) -> bool` | **SESUAI** — verifikasi PBKDF2 dengan `hmac.compare_digest`. |
| 4 | `Petugas` | `+ verifikasi(p : Pengaduan) : None` | `+ verifikasi(p: Pengaduan) -> None` | **SESUAI** — mengubah status ke `DIPROSES` melalui `p.ubahStatus()`. |
| 5 | `Petugas` | `+ ubahStatus(p : Pengaduan, s : StatusPengaduan) : None` | `+ ubahStatus(p: Pengaduan, s: StatusPengaduan) -> None` | **SESUAI** — mendelegasikan perubahan ke model `Pengaduan`. |
| 6 | `Kategori` | `+ getNama() : str` | `+ getNama() -> str` | **SESUAI** |
| 7 | `Pengaduan` | `+ ubahStatus(status : StatusPengaduan) : None` | `+ ubahStatus(status: StatusPengaduan) -> None` | **SESUAI** — memvalidasi tipe dan matriks transisi status. |
| 8 | `Pengaduan` | `+ getDetail() : dict` | `+ getDetail() -> dict` | **SESUAI** — mengembalikan detail termasuk data pengadu, kategori, petugas, dan tanggapan. |
| 9 | `Tanggapan` | `+ getIsi() : str` | `+ getIsi() -> str` | **SESUAI** |
| 10 | `PengaduanController` | `+ buatPengaduan(pengadu : Pengadu, data : dict) : Pengaduan` | `+ buatPengaduan(pengadu: Pengadu, data: dict) -> Pengaduan` | **SESUAI** — memanggil `pengadu.buatPengaduan()` lalu menyimpan melalui DAO. |
| 11 | `PengaduanController` | `+ cariPengaduan(kode : str) : Pengaduan` | `+ cariPengaduan(kode: str) -> Pengaduan` | **SESUAI** — mengembalikan `Pengaduan` atau melempar `PengaduanTidakDitemukanError`. |
| 12 | `PengaduanController` | `+ verifikasiPengaduan(kode : str) : None` | `+ verifikasiPengaduan(kode: str) -> None` | **SESUAI** — mendelegasikan ke `ubahStatus(kode, DIPROSES)`. |
| 13 | `PengaduanController` | `+ ubahStatus(kode : str, status : StatusPengaduan) : None` | `+ ubahStatus(kode: str, status: StatusPengaduan) -> None` | **SESUAI** — memvalidasi melalui model, lalu memperbarui DAO. |
| 14 | `PengaduanController` | `+ tambahTanggapan(kode : str, isi : str, p : Petugas) : None` | `+ tambahTanggapan(kode: str, isi: str, p: Petugas) -> None` | **SESUAI** — memeriksa hak akses `Petugas`, membuat `Tanggapan`, lalu menyimpan. |
| 15 | `PengaduanDAO` | `+ simpan(p : Pengaduan) : None` | `+ simpan(p: Pengaduan) -> None` | **SESUAI** — menyimpan pengaduan, pengadu, kategori, dan tanggapan dalam satu transaksi. |
| 16 | `PengaduanDAO` | `+ ambilSemua() : list[Pengaduan]` | `+ ambilSemua() -> List[Pengaduan]` | **SESUAI** — `List[Pengaduan]` ekuivalen dengan `list[Pengaduan]`. |
| 17 | `PengaduanDAO` | `+ cariByKode(kode : str) : Pengaduan` | `+ cariByKode(kode: str) -> Optional[Pengaduan]` | **SESUAI** — mengembalikan `Pengaduan` bila ditemukan dan `None` bila tidak; controller mengubah `None` menjadi exception. Nullable return adalah detail implementasi pencarian. |
| 18 | `PengaduanDAO` | `+ updateStatus(kode : str, status : StatusPengaduan) : None` | `+ updateStatus(kode: str, status: StatusPengaduan) -> None` | **SESUAI** |
| 19 | `PengaduanDAO` | `+ simpanTanggapan(kode : str, t : Tanggapan) : None` | `+ simpanTanggapan(kode: str, t: Tanggapan) -> None` | **SESUAI** — menyimpan tanggapan dan menetapkan petugas penanggap pertama sebagai petugas yang menangani. |

**Hasil:** **19/19 method diagram** tersedia dengan nama, parameter, dan visibilitas yang sesuai. Satu method memiliki detail return nullable (`cariByKode`) yang dijustifikasi oleh semantik pencarian.

### 5.2 Method tambahan di luar diagram

| Kelompok | Jumlah | Contoh | Status | Alasan |
|---|---:|---|---|---|
| Constructor | 8 | `User.__init__`, `Pengaduan.__init__`, `PengaduanDAO.__init__` | **TAMBAHAN** | Inisialisasi objek; diagram tidak menggambar constructor. |
| Accessor/property | 25 | `Pengaduan.status`, `Pengaduan.daftarTanggapan`, `Kategori.nama`, `Petugas.username` | **TAMBAHAN** | Membaca atribut privat secara terkontrol untuk GUI/DAO; menjaga encapsulation. |
| `User.__new__` | 1 | `User.__new__` | **TAMBAHAN** | Menegakkan sifat abstract `User`. |
| `PengaduanController.daftarPengaduan` | 1 | `daftarPengaduan() -> List[Pengaduan]` | **TAMBAHAN** | Dibutuhkan halaman petugas untuk menampilkan seluruh pengaduan; tetap melalui controller. |
| Helper privat DAO | 5 | `_pastikanPengadu`, `_pastikanKategori`, `_pastikanPetugas`, `_insertTanggapan`, `_map` | **TAMBAHAN** | Memisahkan detail persistensi dan pemetaan baris SQL ke objek domain. |

**Total method tambahan:** 40 method pendukung. Tidak ada method diagram yang hilang. Tidak ditemukan duplikasi method dengan nama dan tanggung jawab yang sama.

---

## 6. D. Tabel Kesesuaian Relationships

| No | Class A | Relasi pada Diagram | Implementasi pada Code | Status |
|---|---|---|---|---|
| 1 | `User` → `Pengadu` | Inheritance | `class Pengadu(User)` dan `super().__init__(nama, id)` | **SESUAI** |
| 2 | `User` → `Petugas` | Inheritance | `class Petugas(User)` dan `super().__init__(nama, id)` | **SESUAI** |
| 3 | `Pengadu` `1` — `0..*` `Pengaduan` (`mengirim`) | Association | `Pengaduan` menyimpan `_pengadu: Pengadu` non-null; satu pengadu dapat membuat banyak pengaduan melalui `Pengadu.buatPengaduan()` dan record baru di database. | **SESUAI** — navigasi satu arah dari `Pengaduan` ke `Pengadu`; sisi banyak direalisasikan oleh banyak record, bukan list di `Pengadu`. |
| 4 | `Petugas` `0..1` — `0..*` `Pengaduan` (`menangani`) | Association | `Pengaduan._petugas: Optional[Petugas]`; banyak pengaduan dapat merujuk petugas yang sama; `simpanTanggapan()` menetapkan petugas pertama. | **SESUAI** |
| 5 | `Petugas` `1` — `0..*` `Tanggapan` (`menulis`) | Association | `Tanggapan._petugas: Petugas` non-null; setiap tanggapan dibuat dengan petugas. | **SESUAI** |
| 6 | `Kategori` `1` — `0..*` `Pengaduan` (`mengelompokkan`) | Association | `Pengaduan._kategori: Kategori` non-null; kategori yang sama dapat dipakai banyak pengaduan. | **SESUAI** |
| 7 | `Pengaduan` `1` ◆— `0..*` `Tanggapan` (`memiliki`) | Composition | `Pengaduan._tanggapan: List[Tanggapan]`; tabel `tanggapan` memiliki FK `pengaduan_id` dengan `ON DELETE CASCADE`; DAO memuat tanggapan per pengaduan. | **SESUAI** — kepemilikan struktural dan lifecycle database terpenuhi. |
| 8 | `Pengaduan` `0..*` — `1` `StatusPengaduan` (`status`, association berarah) | Directed association | `Pengaduan._status: StatusPengaduan`; transisi divalidasi oleh `_TRANSISI`. | **SESUAI** |
| 9 | `PengaduanController` `1` → `1` `PengaduanDAO` (`menggunakan`) | Directed association | `PengaduanController.__init__(self, pengaduanDAO)` menyimpan `_pengaduanDAO`; seluruh operasi controller memakai DAO tersebut. | **SESUAI** — dependency injection melalui constructor. |
| 10 | `PengaduanController` ⇢ `Pengaduan` | Dependency | Controller mengimpor `Pengaduan`, membuat/mengembalikan `Pengaduan`, dan memanggil `Pengaduan.ubahStatus()`. | **SESUAI** |
| 11 | `PengaduanDAO` ⇢ `Pengaduan` | Dependency | DAO mengimpor `Pengaduan` dan menginstansiasinya di `_map()` untuk hasil query. | **SESUAI** |
| 12 | `PengaduanDAO` ⇢ `Tanggapan` | Dependency | DAO mengimpor `Tanggapan` dan menginstansiasinya saat memuat riwayat tanggapan. | **SESUAI** |
| 13 | `PengaduanController` | — (dependency tidak digambar) | Controller mengimpor `Tanggapan` dan membuat `Tanggapan(isi, p)` di `tambahTanggapan()`. | **TAMBAHAN** — dependency implementasi yang wajar, tetapi tidak tercantum pada diagram. |

**Hasil:** **12/12 relasi diagram** tercermin dalam source code, ditambah **1 dependency implementasi** (`PengaduanController` → `Tanggapan`) yang tidak digambar. Tidak ada relasi diagram yang hanya berupa komentar atau penamaan variabel tanpa implementasi struktural.

Dependency lain yang muncul dari signature method (misalnya `PengaduanController` memakai tipe `Pengadu`, `Petugas`, dan `StatusPengaduan`) tidak dihitung sebagai relasi tambahan karena tipe tersebut sudah menjadi bagian dari kontrak parameter pada diagram dan tidak digambar sebagai panah terpisah.

---

## 7. E. Evaluasi Penerapan OOP

### 7.1 Encapsulation

**Bukti:**

1. Seluruh atribut domain memakai prefix `_` (konvensi private Python), sesuai visibility `-` pada diagram.
2. Akses data dilakukan melalui `@property`, bukan akses langsung ke atribut privat.

```python
# lapor_pack/models/pengaduan.py
self._id = id
self._lokasi = lokasi.strip()
self._deskripsi = deskripsi.strip()
self._status = status

@property
def lokasi(self) -> str:
    return self._lokasi
```

3. Validasi dilakukan di constructor dan method domain, bukan di GUI.

```python
if not lokasi or not lokasi.strip():
    raise ValidasiError("Lokasi wajib diisi.")
if not deskripsi or not deskripsi.strip():
    raise ValidasiError("Deskripsi wajib diisi.")
```

4. `Pengaduan.daftarTanggapan` mengembalikan salinan list, sehingga caller tidak dapat mengubah koleksi internal secara langsung:

```python
@property
def daftarTanggapan(self) -> List[Tanggapan]:
    return list(self._tanggapan)
```

5. Pada DAO, koneksi dan helper persistensi bersifat privat (`_connection`, `_pastikanPengadu`, `_map`), sehingga detail SQL tidak bocor ke controller atau GUI.

**Catatan:** beberapa atribut memiliki setter (`id`, `petugas`) karena objek perlu diisi setelah insert database atau saat penugasan petugas. Setter tetap terkontrol dan bukan akses langsung ke atribut.

### 7.2 Inheritance

**Bukti:**

```python
# lapor_pack/models/user.py
class User:
    def __init__(self, nama: str, id: Optional[int] = None):
        self._id = id
        self._nama = nama.strip()

    def getNama(self) -> str:
        return self._nama


class Pengadu(User):
    def __init__(self, nama: str, kontak: str, id: Optional[int] = None):
        super().__init__(nama, id)
        self._kontak = (kontak or "").strip() or "-"


class Petugas(User):
    def __init__(self, nama: str, username: str, passwordHash: str, id: Optional[int] = None):
        super().__init__(nama, id)
        ...
```

`Pengadu` dan `Petugas` mewarisi `_id`, `_nama`, dan `getNama()` dari `User`. Ini menghindari duplikasi state dan perilaku dasar pengguna.

### 7.3 Polymorphism

**Bukti:**

1. `Pengadu` dan `Petugas` dapat diperlakukan sebagai `User`. Method `getNama()` yang dipanggil pada `Pengaduan` dan `Tanggapan` berasal dari superclass yang sama:

```python
# lapor_pack/models/pengaduan.py
"pengadu": self._pengadu.getNama(),
"petugas": self._petugas.getNama() if self._petugas else None,

# lapor_pack/models/tanggapan.py
def getIsi(self) -> str:
    return self._isi
```

2. GUI memakai kontrak method yang sama pada kumpulan akun petugas:

```python
# lapor_pack/gui/halaman_petugas.py
akun = next((p for p in self.app.daftarPetugas if p.login(username, password)), None)
```

**Catatan akademis:** polymorphism di proyek ini adalah **subtyping polymorphism** melalui inheritance dan substitusi object, bukan method overriding. Tidak ada method pada `Pengadu` atau `Petugas` yang menimpa implementasi `User`. Ini tidak dipaksakan karena kedua subclass memiliki perilaku domain yang berbeda dan diagram tidak mensyaratkan override.

### 7.4 Abstraction

**Bukti:**

1. `User` adalah abstract class secara perilaku. Instansiasi langsung dicegah:

```python
class User:
    """<<abstract>> User: tidak boleh diinstansiasi langsung."""

    def __new__(cls, *args, **kwargs):
        if cls is User:
            raise TypeError("User adalah kelas abstract, gunakan Pengadu atau Petugas.")
        return super().__new__(cls)
```

2. `PengaduanDAO` mengabstraksi detail SQL. Controller tidak menulis query dan tidak mengetahui bentuk tabel.
3. `PengaduanController` mengabstraksi alur aplikasi. GUI cukup memanggil operasi tingkat tinggi seperti `buatPengaduan()`, `cariPengaduan()`, dan `tambahTanggapan()`.
4. `StatusPengaduan` mengabstraksi himpunan status yang valid dan mencegah string bebas.

**Catatan:** proyek belum memakai `abc.ABC`/`@abstractmethod`. Mekanisme `__new__` sudah memenuhi perilaku abstract yang diuji (`User("x")` harus gagal), tetapi secara idiomatik Python, `abc.ABC` dapat dipertimbangkan di masa depan. Perubahan tersebut tidak dilakukan karena akan menambah override method yang tidak ada pada diagram.

### 7.5 Access Modifier, Constructor, Interface, dan Abstract Class

| Aspek | Temuan |
|---|---|
| Access modifier | Private memakai prefix `_`; public memakai nama tanpa prefix. Sesuai konvensi Python dan semangat diagram. |
| Constructor | Setiap class memiliki `__init__`; `PengaduanController` menerima DAO (dependency injection). Tidak digambar di UML, tetapi diperlukan. |
| Interface | Tidak ada `ABC`/`Protocol` khusus. Untuk skala aplikasi ini dan sesuai diagram, controller–DAO memakai class konkret. |
| Abstract class | `User` abstract secara perilaku melalui `__new__`. |
| Pemisahan tanggung jawab | Model = aturan domain; DAO = persistensi; Controller = orkestrasi; GUI = presentasi. |
| Duplikasi | Duplikasi kecil pada `Petugas.verifikasi()` dan `Petugas.ubahStatus()` (`if p.petugas is None: p.petugas = self`). Tidak signifikan, tetapi dapat diekstrak ke helper privat bila diinginkan. |

### 7.6 Prinsip SOLID

| Prinsip | Evaluasi |
|---|---|
| **S**ingle Responsibility | Terpenuhi secara umum: model tidak menulis SQL; DAO tidak mengatur UI; GUI tidak mengubah status langsung. |
| **O**pen/Closed | Cukup baik untuk skala proyek. Penambahan status baru mengharuskan perubahan `StatusPengaduan` dan `_TRANSISI`; ini wajar karena status adalah aturan domain inti. |
| **L**iskov Substitution | `Pengadu` dan `Petugas` dapat menggantikan `User` pada operasi yang hanya membutuhkan `getNama()`. Tidak ada override yang melanggar kontrak. |
| **I**nterface Segregation | Tidak ada interface gemuk. Class memiliki antarmuka kecil dan terfokus. |
| **D**ependency Inversion | Controller bergantung pada class konkret `PengaduanDAO`, sesuai diagram. Untuk aplikasi kecil ini dapat diterima; bila proyek berkembang, interface DAO dapat ditambahkan. |

---

## 8. Temuan Audit

### 8.1 Temuan struktural

| Kode | Temuan | Tingkat | Dampak |
|---|---|---|---|
| T-01 | Seluruh 9 class inti diagram tersedia. | Info | Tidak ada dampak; kesesuaian class terpenuhi. |
| T-02 | Seluruh 23 atribut diagram tersedia; ada 1 atribut tambahan `_tanggapan`. | Info | Atribut tambahan diperlukan untuk composition. |
| T-03 | Seluruh 19 method diagram tersedia; ada 40 method pendukung. | Info | Constructor/accessor/helper adalah kebutuhan implementasi Python. |
| T-04 | Seluruh 12 relasi diagram terimplementasi. | Info | Tidak ada relasi yang hanya dekoratif. |
| T-05 | 11 class pendukung (GUI dan exception) tidak tercantum pada diagram. | Minor | Diagram tidak menggambarkan seluruh aplikasi; perlu penjelasan scope. |
| T-06 | Tipe `id` dan `petugas` memakai `Optional[...]` meskipun diagram menulis tipe non-null. | Minor | Penyesuaian lifecycle objek dan multiplicity `0..1`; bukan kesalahan logika. |
| T-07 | `PengaduanDAO.cariByKode()` mengembalikan `Optional[Pengaduan]`, diagram menulis `Pengaduan`. | Minor | Diperlukan untuk menandakan hasil pencarian kosong; controller mengubahnya menjadi exception. |

### 8.2 Temuan non-struktural / desain

| Kode | Temuan | Tingkat | Penjelasan |
|---|---|---|---|
| T-08 | `PengaduanController.verifikasiPengaduan(kode)` tidak menerima objek `Petugas`, sehingga tidak dapat mencatat petugas yang memverifikasi. | Desain | `Petugas.verifikasi()` tersedia dan diuji, tetapi alur GUI memakai controller tanpa parameter petugas. Database baru mencatat petugas saat tanggapan pertama disimpan. Memperbaikinya memerlukan perubahan signature controller/DAO di luar diagram, sehingga **tidak dipaksakan**. |
| T-09 | `PengaduanController.tambahTanggapan()` menyimpan `Tanggapan` ke database, tetapi tidak menambahkan objek tersebut ke list `_tanggapan` pada objek `Pengaduan` yang sedang dipegang controller. | Desain | GUI selalu memuat ulang data setelah aksi, sehingga fitur tetap benar. Composition secara struktur dan database sudah terpenuhi. Penambahan method `Pengaduan.tambahTanggapan()` dapat dipertimbangkan bila konsistensi objek in-memory menjadi kebutuhan. |
| T-10 | `Petugas.verifikasi()` dan `Petugas.ubahStatus()` menduplikasi penugasan petugas. | Minor | Duplikasi dua baris; tidak memengaruhi perilaku. Dapat direfaktor ke helper privat tanpa mengubah kontrak. |
| T-11 | Controller tidak memeriksa identitas petugas pada `ubahStatus()` dan `verifikasiPengaduan()`; pengecekan login dilakukan di layer GUI. | Desain | Untuk aplikasi desktop single-user ini masih dapat diterima, tetapi controller belum menjadi batas otorisasi yang kuat. |

---

## 9. Rekomendasi Perbaikan

1. **Perjelas scope diagram.** Jika diagram dimaksudkan untuk seluruh aplikasi, tambahkan layer GUI dan exception. Jika diagram adalah diagram domain/backend, cantumkan catatan bahwa class GUI dan exception berada di luar scope. Dokumentasi ini memilih interpretasi kedua dan menjelaskannya secara transparan.
2. **Dokumentasikan konvensi nullability.** Tulis di dokumen UML bahwa `id` bertipe `Optional[int]` untuk objek transien dan `petugas` bertipe `Optional[Petugas]` karena multiplicity `0..1`.
3. **Jika verifier ingin dicatat saat verifikasi**, ubah kontrak menjadi `verifikasiPengaduan(kode, petugas)` dan tambahkan operasi DAO untuk menyimpan `petugas_id`. Perubahan ini **belum dilakukan** karena mengubah signature pada diagram dan berpotensi mengubah alur bisnis.
4. **Jika konsistensi object graph ingin ditingkatkan**, tambahkan `Pengaduan.tambahTanggapan(t)` dan panggil dari controller. Perubahan ini **belum dilakukan** agar tidak menambah API domain di luar diagram.
5. **Pertimbangkan `abc.ABC`** untuk `User` bila ingin abstract class yang lebih idiomatik. Perubahan ini tidak dilakukan karena mekanisme `__new__` sudah memenuhi perilaku yang diuji.
6. **Pertahankan pemisahan layer** dan jangan menambahkan query SQL ke GUI/controller.

---

## 10. Perbaikan yang Benar-Benar Dilakukan

| Jenis | Perubahan | Alasan |
|---|---|---|
| Source code | **Tidak ada perubahan fungsional** | Audit tidak menemukan class, atribut, method, atau relasi inti yang hilang/salah. Perubahan yang dipaksakan berisiko melanggar kontrak diagram dan fitur yang sudah berjalan. |
| Dokumentasi | Membuat `docs/AUDIT_CLASS_DIAGRAM.md` | Laporan audit yang dapat dipertanggungjawabkan. |
| Dokumentasi | Membuat `docs/DOKUMENTASI_OOP.md` | Dokumentasi class, relasi, OOP, dan alur aplikasi berdasarkan source code aktual. |
| Dokumentasi | Memperbarui `README.md` | Menyesuaikan deskripsi, struktur, teknologi, fitur, dan cara menjalankan. |
| Diagram revisi | Membuat `CD Lapor Pack - Revisi.png` | Versi hitam-putih yang mencerminkan source code dan temuan audit; **file asli `CD Lapor Pack.png` tetap tidak diubah**. |
| File diagram asli | **Tidak diubah** | Sesuai aturan audit. |

> Catatan: temuan T-08 dan T-09 adalah **rekomendasi desain**, bukan perubahan yang sudah diterapkan. Keduanya memerlukan keputusan pemilik proyek karena akan mengubah kontrak UML atau menambah API.

### 10.1 Isi diagram revisi

File **`CD Lapor Pack - Revisi.png`** dibuat sebagai versi terpisah dengan tampilan hitam-putih. Diagram ini memuat 9 class inti dan mencerminkan kondisi source code:

1. `User` tetap `<<abstract>>`, dengan `id : Optional[int]`.
2. `Pengaduan` menampilkan atribut **`- tanggapan : List<Tanggapan>`** untuk memperjelas composition.
3. Tipe nullable (`Optional[int]`, `Optional[Petugas]`) ditampilkan secara eksplisit.
4. `PengaduanController` menampilkan **`+ daftarPengaduan() : List<Pengaduan>`** sebagai method tambahan untuk GUI.
5. `PengaduanDAO.cariByKode()` ditulis dengan return **`Optional<Pengaduan>`**.
6. Dependency tambahan **`PengaduanController` ⇢ `Tanggapan`** digambar dan diberi label `membuat`.
7. Catatan revisi pada gambar menjelaskan perbedaan-perbedaan tersebut.

File asli **`CD Lapor Pack.png` tidak diubah**. Diagram revisi tidak menggantikan file asli; keduanya disimpan agar jejak audit tetap jelas.

[Buka file diagram revisi](../CD%20Lapor%20Pack%20-%20Revisi.png)

---

## 11. Verifikasi

### 11.1 Kompilasi

Perintah:

```bash
python -m compileall -q main.py lapor_pack tests
```

Hasil: **berhasil tanpa error** (`COMPILE_OK`).

### 11.2 Unit test

Perintah:

```bash
python -m unittest tests.test_lapor_pack -v
```

Hasil: **11 test lulus** (`Ran 11 tests ... OK`), mencakup:

- abstract class `User`,
- pembuatan dan pencarian pengaduan,
- validasi input,
- pengaduan tidak ditemukan,
- alur status dan penolakan transisi tidak valid,
- penolakan pengaduan,
- tanggapan dan hak akses,
- petugas pertama tidak tertimpa,
- login PBKDF2,
- operasi model `Petugas`,
- kode unik dan kontak opsional.

### 11.3 Pemeriksaan struktur

Pemeriksaan `inspect` menunjukkan:

- `Pengadu.__bases__ == (User,)`,
- `Petugas.__bases__ == (User,)`,
- `StatusPengaduan` memiliki empat nilai enum yang benar,
- seluruh class inti dapat diimpor,
- method dengan nama sesuai diagram tersedia pada class yang tepat.

### 11.4 Pengujian aplikasi GUI

Aplikasi GUI Flet **tidak dijalankan secara interaktif** dalam audit ini karena memerlukan sesi desktop. Yang diverifikasi adalah import modul, kompilasi seluruh file, dan unit test layer backend. Klaim ini sengaja dibatasi agar tidak menyatakan pengujian GUI yang belum dilakukan.

---

## 12. Ringkasan Audit

| Indikator | Jumlah |
|---|---:|
| Total class pada diagram | 9 |
| Total class inti yang ditemukan | 9 |
| Total class pendukung di luar diagram | 11 |
| Total class di source code | 20 |
| Class diagram yang sesuai | 9 |
| Class diagram yang tidak sesuai | 0 |
| Class diagram yang belum diimplementasikan | 0 |
| Atribut diagram yang sesuai | 23 dari 23 |
| Atribut diagram yang tidak sesuai | 0 (5 memakai varian nullable yang dijustifikasi) |
| Atribut tambahan | 1 (`_tanggapan`) |
| Method diagram yang sesuai | 19 dari 19 |
| Method diagram yang tidak sesuai | 0 (1 return nullable yang dijustifikasi) |
| Method tambahan | 40 |
| Relasi diagram yang sesuai | 12 dari 12 |
| Relasi diagram yang tidak sesuai | 0 |
| Relasi yang belum diimplementasikan | 0 |
| Relasi tambahan di luar diagram | 1 (`PengaduanController` ⇢ `Tanggapan`) |

### Permasalahan utama

1. Diagram tidak memuat layer GUI dan exception, sehingga cakupan diagram perlu dinyatakan secara eksplisit.
2. Ada penyesuaian tipe nullable pada atribut `id` dan `petugas` yang tidak dinotasikan di UML.
3. Alur verifikasi di controller belum mencatat petugas yang memverifikasi karena signature diagram tidak menyediakan parameter tersebut.
4. Composition sudah benar secara struktur dan database, tetapi object graph in-memory tidak diperbarui saat `tambahTanggapan()` dipanggil.

### Rekomendasi utama

1. Dokumentasikan scope diagram dan konvensi nullability.
2. Pertahankan implementasi saat ini karena seluruh elemen wajib diagram sudah terpenuhi.
3. Jika fitur pencatatan verifier atau konsistensi object graph in-memory dibutuhkan, ubah kontrak UML terlebih dahulu, lalu sesuaikan controller dan DAO secara terkontrol.

---

## 13. Kesimpulan

Project **LAPOR PACK sudah sesuai secara struktural dengan class diagram** untuk seluruh elemen wajib: **9/9 class inti, 23/23 atribut, 19/19 method, dan 12/12 relasi** ditemukan dan berfungsi, ditambah **1 dependency implementasi** controller → `Tanggapan`. Implementasi juga menerapkan encapsulation, inheritance, polymorphism melalui substitusi tipe, dan abstraction secara memadai untuk skala aplikasi.

Project **belum identik 100%** dengan gambar karena:

- terdapat **11 class pendukung** (GUI dan exception) yang tidak tercantum,
- terdapat **1 atribut tambahan** (`_tanggapan`) yang merupakan realisasi composition,
- terdapat **40 method pendukung** (constructor, property, helper DAO),
- terdapat penyesuaian tipe nullable dan satu return nullable yang tidak dinotasikan UML,
- terdapat dua celah desain pada alur verifikasi dan sinkronisasi object graph.

Tidak ada perubahan source code fungsional yang dilakukan karena tidak ditemukan kesalahan implementasi struktural yang mengharuskan perubahan. Perbaikan yang dilakukan berfokus pada dokumentasi agar project dapat dipertanggungjawabkan secara akademis.
