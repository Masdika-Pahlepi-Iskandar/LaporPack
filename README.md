# LAPOR PACK

Aplikasi desktop pengaduan fasilitas umum berbasis **Python + Flet + SQLite**. Warga dapat membuat dan melacak pengaduan; petugas dapat login, memverifikasi, mengubah status, menolak, dan menulis tanggapan.

Project ini menerapkan konsep Object-Oriented Programming (OOP) dan mengikuti **Class Diagram LAPOR PACK** (`CD Lapor Pack.png`) untuk class inti domain, controller, dan DAO.

## Tujuan

- Menyediakan kanal pengaduan fasilitas umum yang mudah digunakan.
- Memberi kode unik pada setiap laporan agar dapat dilacak.
- Mencatat status dan riwayat tanggapan petugas.
- Menerapkan encapsulation, inheritance, polymorphism, abstraction, serta pemisahan tanggung jawab antara model, DAO, controller, dan GUI.

## Teknologi

| Teknologi | Fungsi |
|---|---|
| Python 3.10+ (diuji 3.11.9) | Bahasa pemrograman |
| Flet (`flet>=1.1`) | GUI desktop |
| SQLite (`sqlite3`) | Basis data lokal |
| PBKDF2-SHA256 (`hashlib`, `hmac`) | Hash dan verifikasi password |
| `unittest` | Pengujian backend |

## Fitur Utama

### Warga (tanpa login)

- **Buat Pengaduan**: mengisi nama, kontak opsional, kategori, lokasi, deskripsi, dan foto.
- **Kode Pengaduan**: kode unik dibuat otomatis, misalnya `LP-20260101-A1B2C3`.
- **Lacak Pengaduan**: mencari laporan berdasarkan kode dan melihat status serta riwayat tanggapan.

### Petugas (login)

- **Login** menggunakan username dan password.
- **Daftar Pengaduan**: melihat seluruh laporan warga.
- **Detail Pengaduan**: melihat data lengkap, foto, status, dan tanggapan.
- **Verifikasi**: mengubah status `MENUNGGU_VERIFIKASI` menjadi `DIPROSES`.
- **Ubah Status**: menandai `SELESAI` atau `DITOLAK`.
- **Tambah Tanggapan**: menulis tanggapan untuk warga.

### Alur status

```
MENUNGGU_VERIFIKASI ──► DIPROSES ──► SELESAI
        │                   │
        └──────► DITOLAK ◄──┘
```

Status `SELESAI` dan `DITOLAK` bersifat final. Transisi tidak valid ditolak oleh model `Pengaduan`.

## Struktur Project

```
lapor_pack_app/
├── main.py                         # Entry point aplikasi Flet
├── requirements.txt                # Dependensi
├── CD Lapor Pack.png               # Class diagram acuan
├── lapor_pack/
│   ├── database.py                 # Skema dan koneksi SQLite
│   ├── exceptions.py               # Exception domain
│   ├── models/                     # User, Pengadu, Petugas, Kategori, Pengaduan, Tanggapan, Status
│   ├── dao/                        # PengaduanDAO
│   ├── controller/                 # PengaduanController
│   └── gui/                        # AplikasiLaporPack dan halaman-halaman Flet
├── tests/
│   └── test_lapor_pack.py          # Unit test backend
├── docs/
│   ├── AUDIT_CLASS_DIAGRAM.md      # Audit kesesuaian UML vs source code
│   ├── DOKUMENTASI_OOP.md          # Dokumentasi class, relasi, OOP, dan alur aplikasi
│   └── PANDUAN_GUI_PRESENTASI.md   # Bedah GUI per baris/class + panduan presentasi
├── foto_pengaduan/                 # Salinan foto yang diunggah
└── lapor_pack.db                   # Database SQLite (dibuat otomatis)
```

### Pembagian layer

| Layer | Isi | Tanggung jawab |
|---|---|---|
| Model | `models/` | Atribut domain, validasi, aturan transisi status |
| DAO | `dao/` | Query SQL, transaksi, mapping row → object |
| Controller | `controller/` | Orkestrasi use case antara GUI dan DAO |
| GUI | `gui/` | Tampilan Flet dan interaksi pengguna |
| Infrastruktur | `database.py`, `exceptions.py` | Koneksi/skema dan error domain |

## Instalasi dan Menjalankan

### 1. Prasyarat

- Python 3.10 atau lebih baru.
- Windows/Linux/macOS dengan lingkungan desktop untuk Flet.

### 2. Install dependensi

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows PowerShell/CMD
pip install -r requirements.txt
```

### 3. Jalankan aplikasi

```bash
python main.py
```

Database `lapor_pack.db` dibuat otomatis saat pertama dijalankan. Foto yang diunggah disalin ke folder `foto_pengaduan/`.

### 4. Akun petugas bawaan

| Username | Password |
|---|---|
| `admin` | `admin123` |

Akun petugas dapat ditambahkan dengan menambah baris `Petugas(...)` pada `DAFTAR_PETUGAS` di `main.py`.

## Pengujian

```bash
python -m unittest tests.test_lapor_pack -v
```

Test mencakup:

- `User` tidak dapat diinstansiasi langsung.
- Pembuatan dan pencarian pengaduan.
- Validasi input.
- Pengaduan tidak ditemukan.
- Alur status dan penolakan transisi tidak valid.
- Penolakan pengaduan.
- Tanggapan dan hak akses.
- Petugas penanggap pertama tidak tertimpa.
- Login PBKDF2.
- Operasi model `Petugas`.
- Kode unik dan kontak opsional.

Kompilasi seluruh source code:

```bash
python -m compileall -q main.py lapor_pack tests
```

## Membuat Executable Windows

```bash
flet pack main.py --name "LAPOR PACK"
```

Hasil build berada di folder `dist/`. Database dan folder foto akan berada di sebelah file executable.

## Dokumentasi

- **`docs/AUDIT_CLASS_DIAGRAM.md`** - hasil pembacaan class diagram, tabel kesesuaian class/atribut/method/relasi, temuan audit, dan rekomendasi.
- **`docs/DOKUMENTASI_OOP.md`** - struktur project, dokumentasi setiap class, relasi antar-class, penerapan empat pilar OOP, dan alur interaksi.
- **`docs/PANDUAN_GUI_PRESENTASI.md`** - bedah GUI per file/class/baris dengan pola apa-bagaimana-untuk apa-mengapa, alur end-to-end, naskah presentasi, dan bank pertanyaan dosen.
- **`CD Lapor Pack - Revisi.png`** - class diagram revisi hitam-putih untuk 9 class inti, sesuai dengan source code; file asli `CD Lapor Pack.png` tetap dipertahankan.

## Catatan Kesesuaian dengan Class Diagram

Seluruh **9 class inti** pada diagram telah diimplementasikan:

`User`, `Pengadu`, `Petugas`, `Kategori`, `Pengaduan`, `Tanggapan`, `StatusPengaduan`, `PengaduanController`, dan `PengaduanDAO`.

Source code juga memiliki **class pendukung** yang tidak tercantum pada diagram domain, yaitu 6 class GUI (`AplikasiLaporPack`, `HalamanBuat`, `HalamanLacak`, `HalamanLogin`, `HalamanDaftar`, `HalamanDetail`) dan 5 class exception (`LaporPackError`, `ValidasiError`, `PengaduanTidakDitemukanError`, `StatusTidakValidError`, `AutentikasiError`).

Detail penyesuaian tipe nullable (`id`, `petugas`), return nullable `cariByKode()`, dan rekomendasi desain dijelaskan pada `docs/AUDIT_CLASS_DIAGRAM.md`.
