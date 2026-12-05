# Dokumentasi Object-Oriented Programming — LAPOR PACK

**Nama aplikasi:** LAPOR PACK  
**Jenis aplikasi:** Aplikasi desktop pengaduan fasilitas umum  
**Bahasa:** Python 3.10+ (diuji pada Python 3.11.9)  
**GUI:** Flet  
**Basis data:** SQLite (modul `sqlite3` bawaan Python)  
**Pola arsitektur:** Layered Architecture (GUI → Controller → DAO → Database) dengan model domain  
**Dokumen acuan UML:** `CD Lapor Pack.png`

Dokumen ini menjelaskan struktur project, setiap class, atribut, method, relasi, penerapan empat pilar OOP, serta alur interaksi antar-class **berdasarkan source code yang benar-benar ada**. Perbedaan kecil antara diagram dan implementasi dijelaskan secara transparan pada bagian akhir.

---

## 1. Deskripsi dan Tujuan Aplikasi

LAPOR PACK adalah aplikasi desktop yang memungkinkan warga melaporkan kerusakan fasilitas umum dan memantau status laporan. Petugas dapat login, melihat seluruh laporan, memverifikasi, mengubah status, menolak laporan, serta menulis tanggapan.

Tujuan aplikasi:

1. Menyediakan kanal pengaduan fasilitas umum yang sederhana.
2. Memberi kode unik pada setiap pengaduan agar mudah dilacak.
3. Mencatat riwayat tanggapan petugas.
4. Menjaga alur status pengaduan agar tidak berpindah sembarangan.
5. Menerapkan konsep OOP dan pemisahan tanggung jawab dalam struktur kode.

---

## 2. Teknologi yang Digunakan

| Teknologi | Fungsi |
|---|---|
| Python 3.10+ | Bahasa pemrograman utama |
| Flet | Framework GUI desktop |
| SQLite | Basis data lokal berbasis file |
| `hashlib` + `hmac` | Penyimpanan dan verifikasi password (PBKDF2-SHA256) |
| `unittest` | Pengujian otomatis layer backend |
| `unittest` + `inspect` | Verifikasi struktur class pada audit |

Aplikasi tidak memerlukan server atau koneksi internet. Database `lapor_pack.db` dibuat otomatis saat aplikasi pertama kali dijalankan.

---

## 3. Struktur Project

```
lapor_pack_app/
├── main.py
├── requirements.txt
├── README.md
├── CD Lapor Pack.png
├── lapor_pack/
│   ├── __init__.py
│   ├── database.py
│   ├── exceptions.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── kategori.py
│   │   ├── pengaduan.py
│   │   ├── tanggapan.py
│   │   └── status.py
│   ├── dao/
│   │   ├── __init__.py
│   │   └── pengaduan_dao.py
│   ├── controller/
│   │   ├── __init__.py
│   │   └── pengaduan_controller.py
│   └── gui/
│       ├── __init__.py
│       ├── app.py
│       ├── halaman_warga.py
│       ├── halaman_petugas.py
│       └── komponen.py
├── tests/
│   ├── __init__.py
│   └── test_lapor_pack.py
├── docs/
│   ├── AUDIT_CLASS_DIAGRAM.md
│   └── DOKUMENTASI_OOP.md
├── foto_pengaduan/          # salinan foto yang diunggah
└── lapor_pack.db            # database SQLite
```

### 3.1 Fungsi setiap folder/package

| Folder/Package | Fungsi |
|---|---|
| `lapor_pack/` | Package utama aplikasi. |
| `lapor_pack/models/` | Class domain: `User`, `Pengadu`, `Petugas`, `Kategori`, `Pengaduan`, `Tanggapan`, `StatusPengaduan`. Berisi aturan validasi dan transisi status. |
| `lapor_pack/dao/` | Data Access Object. Menyembunyikan detail SQL dan memetakan baris database menjadi objek domain. |
| `lapor_pack/controller/` | Mengoordinasikan alur aplikasi antara GUI dan DAO. |
| `lapor_pack/gui/` | Tampilan Flet: halaman warga, halaman petugas, komponen UI, dan koordinator aplikasi. |
| `lapor_pack/database.py` | Skema tabel SQLite dan fungsi `buatKoneksi()`. |
| `lapor_pack/exceptions.py` | Hierarchy exception domain. |
| `tests/` | Unit test backend. |
| `docs/` | Dokumentasi audit dan OOP. |
| `foto_pengaduan/` | Penyimpanan salinan foto pengaduan. |
| `main.py` | Entry point aplikasi dan konfigurasi akun petugas. |

### 3.2 Arsitektur aplikasi

```
┌─────────────────────────────────────────────────────┐
│                    GUI (Flet)                       │
│  AplikasiLaporPack, HalamanBuat, HalamanLacak,      │
│  HalamanLogin, HalamanDaftar, HalamanDetail         │
└───────────────────────┬─────────────────────────────┘
                        │ memanggil method controller
┌───────────────────────▼─────────────────────────────┐
│              PengaduanController                    │
│  orkestrasi pembuatan, pencarian, status, tanggapan │
└───────────────────────┬─────────────────────────────┘
                        │ memakai PengaduanDAO
┌───────────────────────▼─────────────────────────────┐
│                  PengaduanDAO                       │
│  query SQL, transaksi, mapping row → object         │
└───────────────────────┬─────────────────────────────┘
                        │ sqlite3.Connection
┌───────────────────────▼─────────────────────────────┐
│                  SQLite Database                    │
│  kategori, pengadu, petugas, pengaduan, tanggapan   │
└─────────────────────────────────────────────────────┘
```

Model domain (`User`, `Pengaduan`, dan lainnya) dipakai oleh GUI, controller, dan DAO. Model tidak mengetahui cara dirinya disimpan; persistensi menjadi tanggung jawab DAO.

---

## 4. Dokumentasi Class

Notasi visibility yang dipakai:

- `-` = private (prefix `_` pada Python).
- `+` = public.
- `#` = protected (tidak ditemukan pada diagram maupun source code).

### 4.1 `User` — abstract class

**Lokasi:** `lapor_pack/models/user.py`  
**Stereotype:** `<<abstract>>`  
**Tanggung jawab:** menyimpan identitas dasar pengguna dan menyediakan nama untuk ditampilkan.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_id` | `Optional[int]` | ID database; `None` sebelum disimpan. |
| `-` | `_nama` | `str` | Nama pengguna; divalidasi tidak boleh kosong. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__new__` | `cls, *args, **kwargs` | `User` | Mencegah instansiasi langsung `User`. |
| `+` | `__init__` | `nama: str`, `id: Optional[int] = None` | `None` | Menginisialisasi nama dan ID. |
| `+` | `id` (property) | — | `Optional[int]` | Getter ID. |
| `+` | `id` (setter) | `value: int` | `None` | Setter ID setelah insert. |
| `+` | `getNama` | — | `str` | Mengembalikan nama. |

#### Relasi

- Superclass dari `Pengadu`.
- Superclass dari `Petugas`.

#### Bukti implementasi

```python
class User:
    """<<abstract>> User: tidak boleh diinstansiasi langsung."""

    def __new__(cls, *args, **kwargs):
        if cls is User:
            raise TypeError("User adalah kelas abstract, gunakan Pengadu atau Petugas.")
        return super().__new__(cls)

    def __init__(self, nama: str, id: Optional[int] = None):
        if not nama or not nama.strip():
            raise ValidasiError("Nama wajib diisi.")
        self._id = id
        self._nama = nama.strip()
```

---

### 4.2 `Pengadu` — turunan `User`

**Lokasi:** `lapor_pack/models/user.py`  
**Tanggung jawab:** merepresentasikan warga yang membuat pengaduan.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_kontak` | `str` | Kontak warga; opsional, dinormalisasi menjadi `"-"`. |
| `-` | `_id` (warisan) | `Optional[int]` | ID pengadu. |
| `-` | `_nama` (warisan) | `str` | Nama pengadu. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `nama: str`, `kontak: str`, `id: Optional[int] = None` | `None` | Memanggil `super().__init__()` dan menyimpan kontak. |
| `+` | `kontak` (property) | — | `str` | Getter kontak. |
| `+` | `buatPengaduan` | `data: dict` | `Pengaduan` | Memvalidasi field dan membuat objek `Pengaduan`; penyimpanan dilakukan controller/DAO. |

#### Relasi

- Inheritance dari `User`.
- Association `1` ke `0..*` `Pengaduan` dengan label `mengirim` (direalisasikan oleh `Pengaduan._pengadu`).

#### Bukti implementasi

```python
class Pengadu(User):
    def __init__(self, nama: str, kontak: str, id: Optional[int] = None):
        super().__init__(nama, id)
        self._kontak = (kontak or "").strip() or "-"

    def buatPengaduan(self, data: dict) -> Pengaduan:
        for kunci in ("lokasi", "deskripsi", "kategori"):
            if not data.get(kunci):
                raise ValidasiError(f"Field '{kunci}' wajib diisi.")
        return Pengaduan(lokasi=data["lokasi"], deskripsi=data["deskripsi"],
                         kategori=data["kategori"], pengadu=self,
                         foto=data.get("foto", ""))
```

---

### 4.3 `Petugas` — turunan `User`

**Lokasi:** `lapor_pack/models/user.py`  
**Tanggung jawab:** merepresentasikan petugas yang login, memverifikasi, mengubah status, dan menulis tanggapan.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_username` | `str` | Username login; unik di database. |
| `-` | `_passwordHash` | `str` | Hash PBKDF2-SHA256 berformat `salt$hash`. |
| `-` | `_id` (warisan) | `Optional[int]` | ID petugas. |
| `-` | `_nama` (warisan) | `str` | Nama petugas. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `nama: str`, `username: str`, `passwordHash: str`, `id: Optional[int] = None` | `None` | Validasi username/hash dan memanggil superclass. |
| `+` | `username` (property) | — | `str` | Getter username. |
| `+` | `passwordHash` (property) | — | `str` | Getter hash; tidak membocorkan password mentah. |
| `+` | `login` | `username: str`, `password: str` | `bool` | Membandingkan PBKDF2 hash dengan `hmac.compare_digest`. |
| `+` | `verifikasi` | `p: Pengaduan` | `None` | Mengubah status ke `DIPROSES`; menetapkan petugas bila belum ada. |
| `+` | `ubahStatus` | `p: Pengaduan`, `s: StatusPengaduan` | `None` | Mendelegasikan perubahan status ke model. |

#### Relasi

- Inheritance dari `User`.
- Association `0..1` ke `0..*` `Pengaduan` dengan label `menangani`.
- Association `1` ke `0..*` `Tanggapan` dengan label `menulis`.

#### Bukti implementasi

```python
def login(self, username: str, password: str) -> bool:
    if username != self._username:
        return False
    try:
        salt_hex, hash_hex = self._passwordHash.split("$")
        h = hashlib.pbkdf2_hmac("sha256", password.encode(),
                                bytes.fromhex(salt_hex), _ITERASI)
    except (ValueError, AttributeError):
        return False
    return hmac.compare_digest(h.hex(), hash_hex)
```

---

### 4.4 `Kategori`

**Lokasi:** `lapor_pack/models/kategori.py`  
**Tanggung jawab:** menyimpan nama kategori pengaduan.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_id` | `Optional[int]` | ID kategori. |
| `-` | `_nama` | `str` | Nama kategori. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `nama: str`, `id: Optional[int] = None` | `None` | Validasi nama kategori. |
| `+` | `id` (property) | — | `Optional[int]` | Getter ID. |
| `+` | `id` (setter) | `value: int` | `None` | Setter ID. |
| `+` | `nama` (property) | — | `str` | Getter nama. |
| `+` | `getNama` | — | `str` | Mengembalikan nama. |

#### Relasi

- Association `1` ke `0..*` `Pengaduan` dengan label `mengelompokkan`.

#### Konstanta modul

```python
DAFTAR_KATEGORI = ["Jalan Rusak", "Drainase", "Lampu Jalan", "Sampah",
                   "Fasilitas Umum", "Lainnya"]
```

Daftar ini dipakai GUI untuk mengisi dropdown kategori.

---

### 4.5 `Pengaduan`

**Lokasi:** `lapor_pack/models/pengaduan.py`  
**Tanggung jawab:** entitas inti laporan; menyimpan data laporan, pemilik, kategori, petugas, status, dan daftar tanggapan. Class ini juga memegang aturan transisi status.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_id` | `Optional[int]` | ID database. |
| `-` | `_kode` | `str` | Kode unik `LP-YYYYMMDD-XXXXXX`. |
| `-` | `_lokasi` | `str` | Lokasi kejadian. |
| `-` | `_deskripsi` | `str` | Deskripsi kerusakan. |
| `-` | `_foto` | `str` | Path foto atau string kosong. |
| `-` | `_status` | `StatusPengaduan` | Status saat ini; default `MENUNGGU_VERIFIKASI`. |
| `-` | `_tanggalDibuat` | `datetime` | Waktu pembuatan. |
| `-` | `_pengadu` | `Pengadu` | Pemilik laporan; non-null. |
| `-` | `_kategori` | `Kategori` | Kategori laporan; non-null. |
| `-` | `_petugas` | `Optional[Petugas]` | Petugas yang menangani; boleh `None`. |
| `-` | `_tanggapan` | `List[Tanggapan]` | Koleksi tanggapan; realisasi composition. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `lokasi`, `deskripsi`, `kategori`, `pengadu`, `foto=""`, `kode=None`, `status=MENUNGGU_VERIFIKASI`, `tanggalDibuat=None`, `petugas=None`, `id=None`, `tanggapan=None` | `None` | Validasi input, membuat kode otomatis, menyimpan relasi dan koleksi tanggapan. |
| `+` | `id` (property/setter) | — / `value: int` | `Optional[int]` / `None` | Akses ID. |
| `+` | `kode` (property) | — | `str` | Kode pengaduan. |
| `+` | `lokasi` (property) | — | `str` | Lokasi. |
| `+` | `deskripsi` (property) | — | `str` | Deskripsi. |
| `+` | `foto` (property) | — | `str` | Path foto. |
| `+` | `status` (property) | — | `StatusPengaduan` | Status saat ini. |
| `+` | `tanggalDibuat` (property) | — | `datetime` | Waktu pembuatan. |
| `+` | `pengadu` (property) | — | `Pengadu` | Pemilik laporan. |
| `+` | `kategori` (property) | — | `Kategori` | Kategori laporan. |
| `+` | `petugas` (property/setter) | — / `value: Optional[Petugas]` | `Optional[Petugas]` / `None` | Petugas penanggung jawab. |
| `+` | `daftarTanggapan` (property) | — | `List[Tanggapan]` | Salinan koleksi tanggapan. |
| `+` | `ubahStatus` | `status: StatusPengaduan` | `None` | Memvalidasi matriks transisi lalu mengubah status. |
| `+` | `getDetail` | — | `dict` | Ringkasan data untuk GUI. |

#### Aturan transisi status

```python
_TRANSISI = {
    StatusPengaduan.MENUNGGU_VERIFIKASI: {StatusPengaduan.DIPROSES, StatusPengaduan.DITOLAK},
    StatusPengaduan.DIPROSES: {StatusPengaduan.SELESAI, StatusPengaduan.DITOLAK},
    StatusPengaduan.SELESAI: set(),
    StatusPengaduan.DITOLAK: set(),
}
```

Alur yang diizinkan:

```
MENUNGGU_VERIFIKASI ──► DIPROSES ──► SELESAI
        │                   │
        └──────► DITOLAK ◄──┘
```

Status `SELESAI` dan `DITOLAK` bersifat final.

#### Relasi

- Association `0..*` ke `1` `Pengadu` (pemilik).
- Association `0..*` ke `1` `Kategori`.
- Association `0..*` ke `0..1` `Petugas`.
- Composition `1` ◆— `0..*` `Tanggapan`.
- Directed association `0..*` ke `1` `StatusPengaduan`.

---

### 4.6 `Tanggapan`

**Lokasi:** `lapor_pack/models/tanggapan.py`  
**Tanggung jawab:** menyimpan isi tanggapan petugas beserta waktu dan penulisnya.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_id` | `Optional[int]` | ID tanggapan. |
| `-` | `_isi` | `str` | Isi tanggapan; wajib diisi. |
| `-` | `_tanggalDibuat` | `datetime` | Waktu tanggapan dibuat. |
| `-` | `_petugas` | `Petugas` | Petugas penulis; non-null. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `isi: str`, `petugas: Petugas`, `tanggalDibuat: Optional[datetime] = None`, `id: Optional[int] = None` | `None` | Validasi isi dan menyimpan data. |
| `+` | `id` (property/setter) | — / `value: int` | `Optional[int]` / `None` | Akses ID. |
| `+` | `tanggalDibuat` (property) | — | `datetime` | Waktu tanggapan. |
| `+` | `petugas` (property) | — | `Petugas` | Penulis tanggapan. |
| `+` | `getIsi` | — | `str` | Mengembalikan isi. |

#### Relasi

- Association `0..*` ke `1` `Petugas` (label `menulis`).
- Bagian dari composition `Pengaduan ◆— Tanggapan`.

---

### 4.7 `StatusPengaduan` — enumeration

**Lokasi:** `lapor_pack/models/status.py`

```python
class StatusPengaduan(Enum):
    MENUNGGU_VERIFIKASI = "MENUNGGU_VERIFIKASI"
    DIPROSES = "DIPROSES"
    SELESAI = "SELESAI"
    DITOLAK = "DITOLAK"
```

**Tanggung jawab:** membatasi nilai status menjadi empat nilai yang valid dan mencegah string bebas.

**Relasi:** directed association dari `Pengaduan` (`0..*` pengaduan memiliki `1` status).

---

### 4.8 `PengaduanController`

**Lokasi:** `lapor_pack/controller/pengaduan_controller.py`  
**Tanggung jawab:** menjadi penghubung antara GUI dan DAO; mengoordinasikan pembuatan, pencarian, perubahan status, dan penambahan tanggapan.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_pengaduanDAO` | `PengaduanDAO` | DAO yang diinjeksi melalui constructor. |

#### Methods

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `pengaduanDAO: PengaduanDAO` | `None` | Menyimpan DAO. |
| `+` | `buatPengaduan` | `pengadu: Pengadu`, `data: dict` | `Pengaduan` | Memanggil `pengadu.buatPengaduan(data)` lalu `DAO.simpan()`. |
| `+` | `cariPengaduan` | `kode: str` | `Pengaduan` | Mencari via DAO; melempar exception bila tidak ada. |
| `+` | `daftarPengaduan` | — | `List[Pengaduan]` | **Tambahan** untuk kebutuhan tabel GUI petugas. |
| `+` | `verifikasiPengaduan` | `kode: str` | `None` | Mengubah status ke `DIPROSES` melalui `ubahStatus()`. |
| `+` | `ubahStatus` | `kode: str`, `status: StatusPengaduan` | `None` | Cari pengaduan, validasi transisi di model, lalu update DAO. |
| `+` | `tambahTanggapan` | `kode: str`, `isi: str`, `p: Petugas` | `None` | Memeriksa hak akses, membuat `Tanggapan`, menyimpan via DAO. |

#### Relasi

- Directed association `1` ke `1` `PengaduanDAO` dengan label `menggunakan`.
- Dependency ke `Pengaduan` (membuat/mengembalikan objek).
- Dependency ke `Tanggapan` (membuat objek tanggapan) — secara tidak langsung melalui `Tanggapan(isi, p)`.

#### Bukti implementasi

```python
class PengaduanController:
    def __init__(self, pengaduanDAO: PengaduanDAO):
        self._pengaduanDAO = pengaduanDAO

    def buatPengaduan(self, pengadu: Pengadu, data: dict) -> Pengaduan:
        p = pengadu.buatPengaduan(data)
        self._pengaduanDAO.simpan(p)
        return p

    def tambahTanggapan(self, kode: str, isi: str, p: Petugas) -> None:
        if not isinstance(p, Petugas):
            raise AutentikasiError("Aksi ini hanya boleh dilakukan oleh Petugas.")
        pengaduan = self.cariPengaduan(kode)
        self._pengaduanDAO.simpanTanggapan(pengaduan.kode, Tanggapan(isi, p))
```

---

### 4.9 `PengaduanDAO`

**Lokasi:** `lapor_pack/dao/pengaduan_dao.py`  
**Tanggung jawab:** menyimpan dan mengambil data pengaduan dari SQLite, serta memetakan baris SQL menjadi objek domain.

#### Attributes

| Visibility | Nama | Tipe | Keterangan |
|---|---|---|---|
| `-` | `_connection` | `sqlite3.Connection` | Koneksi SQLite; realisasi konkret tipe `Connection` pada diagram. |

#### Methods publik

| Visibility | Nama | Parameter | Return | Keterangan |
|---|---|---|---|---|
| `+` | `__init__` | `connection: sqlite3.Connection` | `None` | Menyimpan koneksi. |
| `+` | `simpan` | `p: Pengaduan` | `None` | Menyimpan pengaduan baru, pengadu/kategori/petugas bila perlu, dan tanggapan dalam satu transaksi. |
| `+` | `ambilSemua` | — | `List[Pengaduan]` | Mengambil semua pengaduan, terbaru lebih dulu. |
| `+` | `cariByKode` | `kode: str` | `Optional[Pengaduan]` | Mencari berdasarkan kode; `None` bila tidak ada. |
| `+` | `updateStatus` | `kode: str`, `status: StatusPengaduan` | `None` | Memperbarui status; melempar exception bila kode tidak ada. |
| `+` | `simpanTanggapan` | `kode: str`, `t: Tanggapan` | `None` | Menyimpan tanggapan; petugas pertama menjadi penanggung jawab. |

#### Helper privat

| Nama | Fungsi |
|---|---|
| `_pastikanPengadu` | Insert pengadu baru bila belum memiliki ID. |
| `_pastikanKategori` | Mencari kategori berdasarkan nama atau insert baru. |
| `_pastikanPetugas` | Mencari petugas berdasarkan username atau insert baru. |
| `_insertTanggapan` | Insert satu tanggapan dan mengisi ID-nya. |
| `_map` | Memetakan satu baris hasil JOIN menjadi objek `Pengaduan` lengkap dengan tanggapan. |

#### Relasi

- Dependency ke `Pengaduan` dan `Tanggapan` (mengimpor, menginstansiasi, dan memetakan).
- Dipakai oleh `PengaduanController` melalui association `menggunakan`.

#### Contoh query

```python
_SELECT = """
SELECT p.*, pg.nama AS pengadu_nama, pg.kontak AS pengadu_kontak,
       k.nama AS kategori_nama,
       pt.nama AS petugas_nama, pt.username AS petugas_username,
       pt.password_hash AS petugas_hash
FROM pengaduan p
JOIN pengadu pg ON pg.id = p.pengadu_id
JOIN kategori k ON k.id = p.kategori_id
LEFT JOIN petugas pt ON pt.id = p.petugas_id
"""
```

---

### 4.10 Class GUI

Class GUI tidak tercantum pada class diagram domain, tetapi merupakan bagian nyata dari aplikasi. Seluruh class GUI hanya berkomunikasi dengan `PengaduanController`; tidak ada query SQL di layer ini.

#### `AplikasiLaporPack`

**Lokasi:** `lapor_pack/gui/app.py`  
**Tanggung jawab:** koordinator jendela utama, state sesi, dan navigasi.

| Atribut | Tipe | Keterangan |
|---|---|---|
| `page` | `ft.Page` | Halaman Flet. |
| `controller` | `PengaduanController` | Controller aplikasi. |
| `folderFoto` | `str` | Folder penyimpanan foto. |
| `daftarPetugas` | `list[Petugas]` | Akun yang boleh login. |
| `petugas` | `Optional[Petugas]` | Petugas yang sedang login. |
| `layar` | `str` | `warga`, `login`, atau `petugas`. |
| `menu` | `str` | Menu aktif. |
| `detailKode` | `Optional[str]` | Kode yang sedang dibuka. |
| `buat`, `lacak`, `login`, `pengaduan`, `detail` | objek halaman | Instance halaman GUI. |

Method: `__init__`, `pilih(kunci)`, `buka(kode)`, `render()`.

#### `HalamanBuat`

**Lokasi:** `lapor_pack/gui/halaman_warga.py`  
**Tanggung jawab:** form pembuatan pengaduan, pemilihan foto, dan pemanggilan `controller.buatPengaduan()`.

Method utama: `__init__`, `_resetZona()`, `pilihFoto(e)`, `_salinFoto()`, `kirim(e)`.

#### `HalamanLacak`

**Lokasi:** `lapor_pack/gui/halaman_warga.py`  
**Tanggung jawab:** mencari pengaduan berdasarkan kode dan menampilkan status serta timeline tanggapan.

Method utama: `__init__`, `cari(e)`.

#### `HalamanLogin`

**Lokasi:** `lapor_pack/gui/halaman_petugas.py`  
**Tanggung jawab:** form login dan pemilihan akun petugas dari `daftarPetugas`.

Method utama: `__init__`, `refresh()`, `masuk(e)`.

#### `HalamanDaftar`

**Lokasi:** `lapor_pack/gui/halaman_petugas.py`  
**Tanggung jawab:** menampilkan tabel seluruh pengaduan melalui `controller.daftarPengaduan()`.

Method utama: `__init__`, `refresh()`.

#### `HalamanDetail`

**Lokasi:** `lapor_pack/gui/halaman_petugas.py`  
**Tanggung jawab:** menampilkan detail pengaduan dan menyediakan aksi verifikasi, perubahan status, penolakan, dan tambah tanggapan.

Method utama: `__init__`, `refresh()`, `_jalan(fungsi, pesan)`, `_dialogTanggapan(e)`.

---

### 4.11 Hierarchy Exception

**Lokasi:** `lapor_pack/exceptions.py`

```
Exception
└── LaporPackError
    ├── ValidasiError
    ├── PengaduanTidakDitemukanError
    ├── StatusTidakValidError
    └── AutentikasiError
```

| Class | Fungsi |
|---|---|
| `LaporPackError` | Basis semua error aplikasi. |
| `ValidasiError` | Input tidak valid. |
| `PengaduanTidakDitemukanError` | Kode pengaduan tidak ditemukan. |
| `StatusTidakValidError` | Transisi status tidak diizinkan. |
| `AutentikasiError` | Login gagal atau aksi tidak berhak. |

GUI menangkap `LaporPackError` dan menampilkannya melalui `notif()`.

---

### 4.12 Fungsi pendukung

| Fungsi | Lokasi | Fungsi |
|---|---|---|
| `buatHash(password, salt=None)` | `models/user.py` | Menghasilkan hash PBKDF2-SHA256. |
| `_buatKode(waktu)` | `models/pengaduan.py` | Membuat kode unik pengaduan. |
| `buatKoneksi(path)` | `database.py` | Membuka SQLite, mengaktifkan foreign key, dan membuat skema. |
| `main(page)` | `main.py` | Entry point Flet; membuat koneksi, controller, dan aplikasi. |

---

## 5. Dokumentasi Relasi Antar-Class

| No | Class A | Relasi | Class B | Multiplicity | Implementasi |
|---|---|---|---|---|---|
| 1 | `User` | Inheritance | `Pengadu` | — | `class Pengadu(User)`. |
| 2 | `User` | Inheritance | `Petugas` | — | `class Petugas(User)`. |
| 3 | `Pengadu` | Association (`mengirim`) | `Pengaduan` | `1` — `0..*` | `Pengaduan._pengadu` non-null; satu pengadu dapat membuat banyak pengaduan. |
| 4 | `Petugas` | Association (`menangani`) | `Pengaduan` | `0..1` — `0..*` | `Pengaduan._petugas` optional; banyak pengaduan dapat ditangani petugas yang sama. |
| 5 | `Petugas` | Association (`menulis`) | `Tanggapan` | `1` — `0..*` | `Tanggapan._petugas` non-null. |
| 6 | `Kategori` | Association (`mengelompokkan`) | `Pengaduan` | `1` — `0..*` | `Pengaduan._kategori` non-null. |
| 7 | `Pengaduan` | Composition (`memiliki`) | `Tanggapan` | `1` ◆— `0..*` | `Pengaduan._tanggapan`; FK `tanggapan.pengaduan_id` dengan `ON DELETE CASCADE`. |
| 8 | `Pengaduan` | Directed association (`status`) | `StatusPengaduan` | `0..*` — `1` | `Pengaduan._status` bertipe enum. |
| 9 | `PengaduanController` | Directed association (`menggunakan`) | `PengaduanDAO` | `1` — `1` | Constructor injection `_pengaduanDAO`. |
| 10 | `PengaduanController` | Dependency | `Pengaduan` | — | Membuat/mengembalikan dan memanggil `Pengaduan.ubahStatus()`. |
| 11 | `PengaduanDAO` | Dependency | `Pengaduan` | — | Mengimpor dan menginstansiasi di `_map()`. |
| 12 | `PengaduanDAO` | Dependency | `Tanggapan` | — | Mengimpor dan menginstansiasi saat memuat tanggapan. |
| 13 | `PengaduanController` | Dependency (tambahan, tidak digambar) | `Tanggapan` | — | Controller membuat `Tanggapan(isi, p)` di `tambahTanggapan()`. |

Relasi nomor 1–12 berasal dari class diagram. Relasi nomor 13 adalah dependency implementasi tambahan: controller perlu membuat objek `Tanggapan` sebelum menyimpannya melalui DAO. Dependency ini tidak digambar pada UML, tetapi tidak mengubah struktur relasi wajib.

### 5.1 Penjelasan arah navigasi

- **Pengadu–Pengaduan**: Objek `Pengaduan` menyimpan referensi ke `Pengadu`. `Pengadu` tidak menyimpan list pengaduan. Hubungan "satu pengadu banyak pengaduan" tetap benar karena setiap laporan baru adalah objek/record baru dengan `pengadu_id` yang sama.
- **Petugas–Pengaduan**: `Pengaduan` menyimpan referensi opsional ke `Petugas`. Sisi banyak direalisasikan oleh banyak record pengaduan yang menunjuk `petugas_id` yang sama.
- **Petugas–Tanggapan**: Setiap `Tanggapan` wajib memiliki `Petugas`; satu petugas dapat menulis banyak tanggapan.
- **Kategori–Pengaduan**: Setiap pengaduan wajib memiliki satu kategori; satu kategori dapat dipakai banyak pengaduan.
- **Pengaduan–Tanggapan**: `Pengaduan` memiliki koleksi `_tanggapan`. Di database, penghapusan pengaduan akan menghapus tanggapan melalui `ON DELETE CASCADE`. Ini adalah realisasi composition.
- **Pengaduan–StatusPengaduan**: Status bukan objek terpisah yang dapat diubah bebas; status adalah nilai enum yang melekat pada pengaduan dan divalidasi oleh `_TRANSISI`.

---

## 6. Penerapan Empat Pilar OOP

### 6.1 Encapsulation

**Definisi operasional pada proyek:** data internal class dilindungi dari akses langsung; perubahan data melewati method/property yang memvalidasi.

**Bukti:**

1. Atribut domain diberi prefix `_`:

```python
self._id = id
self._nama = nama.strip()
self._status = status
self._tanggapan: List[Tanggapan] = list(tanggapan or [])
```

2. Akses melalui property:

```python
@property
def status(self) -> StatusPengaduan:
    return self._status

@property
def daftarTanggapan(self) -> List[Tanggapan]:
    return list(self._tanggapan)   # salinan, bukan referensi langsung
```

3. Validasi berada di model:

```python
if not lokasi or not lokasi.strip():
    raise ValidasiError("Lokasi wajib diisi.")
if not deskripsi or not deskripsi.strip():
    raise ValidasiError("Deskripsi wajib diisi.")
```

4. DAO menyembunyikan SQL di balik method publik (`simpan`, `ambilSemua`, `cariByKode`, `updateStatus`, `simpanTanggapan`) dan helper privat.

5. Controller menyembunyikan detail orkestrasi; GUI tidak memanggil DAO secara langsung.

**Implikasi akademis:** encapsulation tidak hanya berupa getter/setter, tetapi juga menjaga invariant domain: status tidak bisa melompati transisi yang tidak valid, nama/lokasi/deskripsi tidak boleh kosong, dan daftar tanggapan tidak dapat dimutasi dari luar.

### 6.2 Inheritance

**Bukti:**

```python
class User:
    def __init__(self, nama: str, id: Optional[int] = None):
        self._id = id
        self._nama = nama.strip()

    def getNama(self) -> str:
        return self._nama


class Pengadu(User):
    def __init__(self, nama: str, kontak: str, id: Optional[int] = None):
        super().__init__(nama, id)


class Petugas(User):
    def __init__(self, nama: str, username: str, passwordHash: str, id: Optional[int] = None):
        super().__init__(nama, id)
```

**Manfaat:** `_id`, `_nama`, dan `getNama()` tidak diduplikasi. Perubahan pada logika dasar pengguna cukup dilakukan di `User`.

### 6.3 Polymorphism

**Bentuk yang diterapkan:** subtyping polymorphism, yaitu objek `Pengadu` dan `Petugas` dapat diperlakukan sebagai `User`.

**Bukti:**

```python
# Pengaduan memakai getNama() milik superclass
"pengadu": self._pengadu.getNama(),
"petugas": self._petugas.getNama() if self._petugas else None,
```

```python
# Tanggapan memakai getNama() milik superclass
ft.Text("Petugas: " + t.petugas.getNama())
```

```python
# Login memilih Petugas berdasarkan kontrak method yang sama
akun = next((p for p in self.app.daftarPetugas if p.login(username, password)), None)
```

**Catatan:** tidak ada method `getNama()` yang dioverride di subclass. Polymorphism di sini bersifat pewarisan antarmuka dan substitusi object, bukan dynamic dispatch akibat override. Untuk kebutuhan aplikasi ini, bentuk tersebut sudah memadai dan tidak dipaksakan.

### 6.4 Abstraction

**Bukti:**

1. `User` tidak dapat diinstansiasi langsung:

```python
def __new__(cls, *args, **kwargs):
    if cls is User:
        raise TypeError("User adalah kelas abstract, gunakan Pengadu atau Petugas.")
    return super().__new__(cls)
```

2. `PengaduanDAO` mengabstraksi detail tabel dan query. Controller hanya melihat operasi domain.
3. `PengaduanController` mengabstraksi alur bisnis. GUI hanya memanggil operasi tingkat tinggi.
4. `StatusPengaduan` mengabstraksi himpunan status yang legal.
5. Exception hierarchy mengabstraksi jenis kesalahan domain sehingga GUI dapat menangani semuanya melalui `LaporPackError`.

**Catatan:** proyek belum memakai `abc.ABC`/`@abstractmethod`. Mekanisme `__new__` sudah memenuhi perilaku abstract yang diuji. Jika dosen mensyaratkan abstract class idiomatik, `User` dapat diubah menjadi `ABC` dengan abstract method, tetapi perubahan itu akan menambah override di subclass yang tidak ada pada diagram.

### 6.5 Constructor

Setiap class memiliki constructor. Constructor terpenting:

| Class | Constructor | Peran |
|---|---|---|
| `Pengaduan` | `__init__(lokasi, deskripsi, kategori, pengadu, ...)` | Validasi input, membuat kode, menyimpan relasi. |
| `PengaduanController` | `__init__(pengaduanDAO)` | Dependency injection DAO. |
| `PengaduanDAO` | `__init__(connection)` | Menerima koneksi SQLite. |
| `Petugas` | `__init__(nama, username, passwordHash, id=None)` | Menyiapkan akun dan hash. |
| `Tanggapan` | `__init__(isi, petugas, tanggalDibuat=None, id=None)` | Validasi isi tanggapan. |

Constructor tidak digambar pada class diagram, tetapi merupakan kebutuhan implementasi Python.

### 6.6 Interface dan Abstract Class

- **Abstract class:** `User` (perilaku abstract melalui `__new__`).
- **Interface eksplisit:** tidak ada. Untuk ukuran aplikasi ini, controller dan DAO saling terhubung melalui class konkret sesuai diagram.
- **Rekomendasi:** jika aplikasi berkembang, buat interface/`Protocol` untuk DAO agar controller tidak bergantung pada implementasi SQLite.

### 6.7 Pemisahan Tanggung Jawab dan SOLID

| Layer/Class | Tanggung jawab tunggal |
|---|---|
| `User`, `Pengadu`, `Petugas` | Identitas dan perilaku pengguna. |
| `Kategori` | Data kategori. |
| `Pengaduan` | State laporan dan aturan transisi status. |
| `Tanggapan` | Isi dan metadata tanggapan. |
| `PengaduanController` | Orkestrasi use case. |
| `PengaduanDAO` | Persistensi dan mapping data. |
| GUI | Presentasi dan interaksi pengguna. |
| `exceptions.py` | Representasi error domain. |

**SOLID:**

- **SRP:** terpenuhi secara umum; tidak ada GUI yang menulis SQL atau model yang mengatur tampilan.
- **OCP:** status baru memerlukan perubahan enum dan matriks transisi; ini adalah aturan domain inti, bukan pelanggaran berat.
- **LSP:** `Pengadu` dan `Petugas` dapat menggantikan `User` pada operasi `getNama()`.
- **ISP:** tidak ada interface gemuk; method setiap class relatif kecil.
- **DIP:** controller bergantung pada class konkret DAO. Ini sesuai diagram, tetapi dapat ditingkatkan dengan interface bila proyek membesar.

---

## 7. Alur Interaksi Antar-Class

### 7.1 Alur startup aplikasi

1. `main.py` menentukan lokasi database dan folder foto.
2. `buatKoneksi(DB_PATH)` membuka SQLite, mengaktifkan foreign key, dan menjalankan skema.
3. `PengaduanDAO(conn)` dibuat.
4. `PengaduanController(dao)` dibuat.
5. `AplikasiLaporPack(page, controller, DAFTAR_PETUGAS, FOLDER_FOTO)` dibuat.
6. `AplikasiLaporPack` membuat instance `HalamanBuat`, `HalamanLacak`, `HalamanLogin`, `HalamanDaftar`, dan `HalamanDetail`, lalu memanggil `render()`.
7. Halaman awal adalah mode warga dengan menu "Buat Pengaduan".

### 7.2 Alur membuat pengaduan

```
HalamanBuat.kirim()
   ├─ _salinFoto() → menyalin foto ke folder aplikasi
   ├─ membuat Pengadu(nama, kontak)
   ├─ membuat Kategori(nama)
   └─ controller.buatPengaduan(pengadu, data)
         ├─ pengadu.buatPengaduan(data)
         │     └─ new Pengaduan(...)  [validasi + kode otomatis]
         └─ DAO.simpan(p)
               ├─ _pastikanPengadu()
               ├─ _pastikanKategori()
               ├─ INSERT pengaduan
               └─ p.id = lastrowid
```

Setelah berhasil, GUI menampilkan dialog berisi kode pengaduan. Kode ini yang dipakai warga untuk melacak laporan.

### 7.3 Alur melacak pengaduan

```
HalamanLacak.cari()
   └─ controller.cariPengaduan(kode)
         └─ DAO.cariByKode(kode)
               ├─ query JOIN pengaduan + pengadu + kategori + petugas
               └─ _map(row)
                     ├─ membuat Pengadu
                     ├─ membuat Kategori
                     ├─ membuat Petugas (jika ada)
                     ├─ query tanggapan
                     └─ new Pengaduan(..., tanggapan=daftar)
```

Jika kode tidak ditemukan, `cariByKode()` mengembalikan `None`; controller melempar `PengaduanTidakDitemukanError`; GUI menampilkan notifikasi.

### 7.4 Alur login petugas

```
HalamanLogin.masuk()
   ├─ mengambil username dan password
   ├─ iterasi app.daftarPetugas
   │     └─ Petugas.login(username, password)
   │           ├─ cocokkan username
   │           ├─ hitung PBKDF2 dengan salt tersimpan
   │           └─ hmac.compare_digest()
   ├─ jika gagal → AutentikasiError → notifikasi
   └─ jika berhasil → app.petugas = akun; layar = "petugas"
```

### 7.5 Alur daftar dan detail pengaduan

```
HalamanDaftar.refresh()
   └─ controller.daftarPengaduan()
         └─ DAO.ambilSemua()
               └─ SELECT ... ORDER BY tanggal_dibuat DESC

HalamanDetail.refresh()
   └─ controller.cariPengaduan(kode)
         └─ DAO.cariByKode(kode) → Pengaduan lengkap
```

`HalamanDetail` menampilkan tombol aksi berdasarkan status:

| Status | Aksi yang tersedia |
|---|---|
| `MENUNGGU_VERIFIKASI` | Verifikasi, Tolak, Tambah Tanggapan |
| `DIPROSES` | Tandai Selesai, Tolak, Tambah Tanggapan |
| `SELESAI` | Tambah Tanggapan |
| `DITOLAK` | Tambah Tanggapan |

### 7.6 Alur verifikasi dan perubahan status

```
HalamanDetail (tombol Verifikasi)
   └─ controller.verifikasiPengaduan(kode)
         └─ controller.ubahStatus(kode, DIPROSES)
               ├─ controller.cariPengaduan(kode)
               ├─ pengaduan.ubahStatus(DIPROSES)
               │     └─ validasi _TRANSISI
               └─ DAO.updateStatus(kode, status)
```

Tombol "Tandai Selesai" dan "Tolak" memakai jalur yang sama dengan status `SELESAI` atau `DITOLAK`.

### 7.7 Alur menambah tanggapan

```
HalamanDetail._dialogTanggapan()
   └─ controller.tambahTanggapan(kode, isi, app.petugas)
         ├─ validasi isinstance(p, Petugas)
         ├─ controller.cariPengaduan(kode)
         ├─ new Tanggapan(isi, p)
         └─ DAO.simpanTanggapan(kode, t)
               ├─ SELECT id, petugas_id FROM pengaduan WHERE kode=?
               ├─ INSERT tanggapan
               └─ jika petugas_id NULL:
                     UPDATE pengaduan SET petugas_id = petugas pertama
```

Setelah aksi, `HalamanDetail.refresh()` memuat ulang data dari database sehingga riwayat tanggapan dan status terbaru tampil.

### 7.8 Alur composition `Pengaduan`–`Tanggapan`

1. `Pengaduan.__init__` menyimpan `tanggapan` ke `self._tanggapan`.
2. `Pengaduan.daftarTanggapan` mengembalikan salinan list.
3. `PengaduanDAO._map` memuat semua tanggapan untuk satu pengaduan dan meneruskannya ke constructor `Pengaduan`.
4. Tabel `tanggapan` memakai foreign key `pengaduan_id` dengan `ON DELETE CASCADE`, sehingga lifecycle tanggapan terikat pada pengaduan.
5. `PengaduanDAO.simpanTanggapan` menambahkan tanggapan baru ke database; GUI memuat ulang objek pengaduan sehingga koleksi terbaru terlihat.

---

## 8. Catatan Implementasi Dibandingkan Class Diagram

| No | Hal | Diagram | Implementasi | Status |
|---|---|---|---|---|
| 1 | Class GUI | Tidak ada | 6 class GUI | Tambahan pendukung |
| 2 | Exception | Tidak ada | 5 class exception | Tambahan pendukung |
| 3 | Constructor | Tidak digambar | 8 constructor | Tambahan implementasi |
| 4 | Accessor/property | Tidak digambar | 25 property | Tambahan implementasi |
| 5 | `daftarPengaduan` | Tidak ada | Ada di controller | Tambahan untuk GUI |
| 6 | Helper DAO | Tidak ada | 5 helper privat | Tambahan implementasi |
| 7 | `_tanggapan` | Implisit dari composition | List pada `Pengaduan` | Tambahan realisasi relasi |
| 8 | Tipe `id` | `int` | `Optional[int]` | Penyesuaian lifecycle |
| 9 | Tipe `petugas` | `Petugas` | `Optional[Petugas]` | Sesuai multiplicity `0..1` |
| 10 | `cariByKode` | `Pengaduan` | `Optional[Pengaduan]` | Nullable untuk hasil kosong |
| 11 | `User` abstract | `<<abstract>>` | `__new__` guard | Sesuai perilaku |
| 12 | Verifikasi petugas | `verifikasiPengaduan(kode)` | Tidak mencatat petugas verifier | Celah desain; tidak diubah |

Penjelasan lengkap terdapat pada `docs/AUDIT_CLASS_DIAGRAM.md`.

---

## 9. Cara Menjalankan dan Menguji

### 9.1 Instalasi

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 9.2 Menjalankan aplikasi

```bash
python main.py
```

Akun petugas bawaan:

- Username: `admin`
- Password: `admin123`

Akun dapat ditambahkan dengan menambah baris `Petugas(...)` pada `DAFTAR_PETUGAS` di `main.py`.

### 9.3 Menjalankan unit test

```bash
python -m unittest tests.test_lapor_pack -v
```

Hasil verifikasi terakhir: **11 test lulus**.

### 9.4 Kompilasi

```bash
python -m compileall -q main.py lapor_pack tests
```

Hasil verifikasi terakhir: **berhasil tanpa error**.

### 9.5 Membuat executable Windows

```bash
flet pack main.py --name "LAPOR PACK"
```

Hasil berada di folder `dist/`.

---

## 10. Kesimpulan Dokumentasi

LAPOR PACK menerapkan OOP secara nyata, bukan hanya penamaan class:

- **Encapsulation** melalui atribut privat, property, validasi, dan helper DAO.
- **Inheritance** melalui `User` → `Pengadu`/`Petugas`.
- **Polymorphism** melalui substitusi object dan kontrak method bersama.
- **Abstraction** melalui `User` abstract, pemisahan layer controller/DAO, dan enum status.
- **Composition** antara `Pengaduan` dan `Tanggapan` didukung koleksi objek dan foreign key cascade.
- **Relasi** diagram terwujud dalam referensi objek dan query database, bukan sekadar komentar.

Seluruh 9 class inti, 23 atribut, 19 method, dan 12 relasi pada diagram telah ditemukan. Elemen tambahan (GUI, exception, constructor, property, helper) diperlukan agar aplikasi desktop dapat berjalan dan diuji. Detail ketidaksesuaian yang bersifat penyesuaian tipe serta rekomendasi desain telah dicatat pada dokumen audit.
