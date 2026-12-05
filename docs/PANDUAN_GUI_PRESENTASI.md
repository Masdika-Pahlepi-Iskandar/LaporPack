# Panduan GUI LAPOR PACK untuk Presentasi

**Acuan source code:** `lapor_pack/gui/`  
**Framework:** Flet 1.1.2  
**Tujuan dokumen:** menjelaskan setiap file, class, method, dan baris penting pada layer GUI dengan pola **apa – bagaimana – untuk apa – mengapa**, agar mudah dipahami dan dipertanggungjawabkan saat presentasi.

> Cara membaca: nomor baris mengacu pada file final di repository ini. Baris kosong, baris penutup kurung, dan garis pemisah komentar dibahas bersama blok kodenya. Setiap pernyataan logika tetap dijelaskan.

---

## 1. Gambaran Besar GUI

GUI LAPOR PACK terdiri dari **6 class** dan **satu modul komponen bersama**.

| File | Isi | Peran utama |
|---|---|---|
| `gui/__init__.py` | `AplikasiLaporPack` | Pintu keluar package GUI. |
| `gui/app.py` | `AplikasiLaporPack` | Koordinator jendela, state aplikasi, navigasi, dan pemasangan halaman. |
| `gui/komponen.py` | 14 fungsi komponen | Tema, warna, tombol, kartu, badge status, tabel, sidebar, timeline, dan notifikasi. |
| `gui/halaman_warga.py` | `HalamanBuat`, `HalamanLacak` | Halaman publik untuk membuat dan melacak pengaduan. |
| `gui/halaman_petugas.py` | `HalamanLogin`, `HalamanDaftar`, `HalamanDetail` | Halaman petugas: login, daftar laporan, detail, ubah status, dan tanggapan. |

Enam class GUI tersebut adalah **class pendukung presentasi**. Class inti domain/controller/DAO tetap berada di diagram utama. GUI tidak menyimpan SQL dan tidak memutuskan aturan transisi status.

### 1.1 Posisi GUI dalam arsitektur

```text
main.py
  |
  v
AplikasiLaporPack  (gui/app.py)
  |-- HalamanBuat, HalamanLacak             (warga)
  |-- HalamanLogin, HalamanDaftar, HalamanDetail (petugas)
  |-- komponen.py                            (tampilan bersama)
  |
  v
PengaduanController
  |-- model: Pengaduan, Pengadu, Petugas, Kategori, Tanggapan, StatusPengaduan
  |-- PengaduanDAO
  v
SQLite
```

Aturan pembagian tanggung jawab:

1. **GUI** menangani input, event, layout, dan umpan balik visual.
2. **Controller** menjadi batas use case; GUI memanggil method seperti `buatPengaduan()`, `cariPengaduan()`, `daftarPengaduan()`.
3. **Model** memiliki validasi dan aturan status.
4. **DAO** memiliki query dan transaksi SQLite.
5. **GUI tidak pernah** menjalankan `SELECT`, `INSERT`, atau `UPDATE` secara langsung.

### 1.2 Istilah Flet yang dipakai

| Istilah | Arti singkat | Contoh di project |
|---|---|---|
| `ft.Page` | Jendela utama aplikasi. | `self.page` |
| Control | Widget/elemen UI. | `ft.Text`, `ft.Container`, `ft.Row` |
| `Container` | Pembungkus yang bisa diberi padding, border, warna, shadow, dan event klik. | `kartu()`, `sidebar()` |
| `Row` / `Column` | Layout horizontal / vertikal. | form dan sidebar |
| `view` | Control akar milik satu halaman. | `self.view` |
| Event handler | Fungsi yang dipanggil saat klik/submit. | `self.kirim`, `self.cari` |
| `expand` | Mengisi ruang kosong; pada `Row`/`Column` menjadi bobot/fleks. | field dan tabel |
| `page.update()` | Mengirim perubahan control ke UI Flet. | setelah refresh data |
| `show_dialog()` | Menampilkan dialog/SnackBar. | notifikasi dan kode pengaduan |
| `FilePicker` | Service dialog pemilih file native. | upload foto |
| `async` / `await` | Menunggu operasi asynchronous. | `pilihFoto()` |

---

## 2. State Aplikasi

State adalah data yang menentukan tampilan saat ini. Semua state navigasi utama disimpan di `AplikasiLaporPack`.

| State | Nilai | Arti |
|---|---|---|
| `page` | `ft.Page` | Jendela Flet. |
| `controller` | `PengaduanController` | Jalur komunikasi ke model/DAO. |
| `daftarPetugas` | `list[Petugas]` | Akun yang boleh login. |
| `folderFoto` | `str` | Folder tujuan salinan foto. |
| `petugas` | `Petugas` atau `None` | Petugas yang sedang login. |
| `layar` | `"warga"`, `"login"`, `"petugas"` | Layar besar yang sedang aktif. |
| `menu` | `"buat"`, `"lacak"`, `"pengaduan"` | Subhalaman aktif. |
| `detailKode` | `str` atau `None` | Penanda apakah layar petugas menampilkan daftar atau detail. |

Alur state:

```text
warga/buat --pilih("lacak")--> warga/lacak
warga/buat --pilih("login")--> login
login --login berhasil--> petugas/pengaduan
petugas/pengaduan --buka(kode)--> petugas/detail
petugas/* --pilih("logout")--> warga/buat
```

Pendekatan ini disebut **state machine sederhana**: satu state menentukan satu tampilan. Aplikasi tidak memakai router karena hanya ada satu jendela desktop dan jumlah layar sedikit.

---

## 3. `gui/__init__.py` — Pintu Package GUI

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 1 | Docstring package | Menjelaskan bahwa GUI hanya berbicara dengan `PengaduanController`. | Dokumentasi arsitektur. | Agar aturan layer terbaca sejak pintu masuk package. |
| 2 | `from .app import AplikasiLaporPack` | Mengimpor class koordinator dari `app.py`. | Mengekspos satu class utama GUI. | `main.py` cukup mengimpor dari `lapor_pack.gui`, tidak perlu tahu file internal. |
| 4 | `__all__ = ["AplikasiLaporPack"]` | Menentukan nama yang diekspor. | Membatasi API publik package. | Halaman internal tetap detail implementasi. |

---

## 4. `gui/app.py` — Koordinator Aplikasi

### 4.1 Import dan konstanta menu (baris 1–11)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 1 | Docstring | Menandai file sebagai jendela utama. | Orientasi file. | Memudahkan navigasi source. |
| 2 | `import flet as ft` | Mengimpor Flet dengan alias pendek. | Membuat control dan membaca `Page`. | Alias `ft` adalah konvensi Flet. |
| 4 | Import `HalamanDaftar`, `HalamanDetail`, `HalamanLogin` | Mengambil tiga halaman petugas. | Dipakai di `__init__`. | Memisahkan detail halaman dari koordinator. |
| 5 | Import `HalamanBuat`, `HalamanLacak` | Mengambil dua halaman warga. | Dipakai di `__init__`. | Sama: app hanya mengoordinasikan. |
| 6 | Import `LATAR`, `NAVY`, `sidebar` | Mengambil warna dan komponen sidebar. | Tema root dan navigasi. | Menghindari duplikasi style di app. |
| 8 | `MENU_WARGA = [...]` | Daftar tuple `(kunci, ikon, label)`: `buat` dan `lacak`. | Sumber data menu sidebar warga. | Satu sumber kebenaran agar kunci menu selalu sama dengan state `menu`. |
| 9 | `BAWAH_WARGA = [...]` | Menu bawah khusus `login`. | Memisahkan aksi sekunder dari menu utama. | Login bukan halaman utama warga, jadi ditempatkan di bagian bawah. |
| 10 | `MENU_PETUGAS = [...]` | Menu utama petugas: `pengaduan`. | Sidebar petugas. | Hanya ada satu menu utama petugas. |
| 11 | `BAWAH_PETUGAS = [...]` | Menu bawah `logout`. | Aksi keluar. | Logout harus mudah ditemukan dan terpisah dari navigasi data. |

**Mengapa menu berupa tuple?** `sidebar()` hanya perlu melakukan `for` dan `item(*m)`. Format `(kunci, ikon, label)` memaksa setiap item memiliki data yang konsisten.

### 4.2 `AplikasiLaporPack.__init__` (baris 15–30)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 15 | `def __init__(self, page, controller, daftarPetugas, folderFoto)` | Konstruktor menerima jendela, controller, akun, dan folder foto. | Menyiapkan aplikasi. | Dependency injection: app tidak membuat database/controller sendiri, sehingga `main.py` menjadi composition root. |
| 16 | `self.page, self.controller, self.folderFoto = ...` | Menyimpan tiga dependensi sekaligus. | Dipakai halaman dan upload foto. | Mengurangi pengulangan akses. |
| 17 | `self.daftarPetugas = daftarPetugas` | Menyimpan daftar akun petugas. | Dicek saat login. | Login tidak perlu query database setiap kali. |
| 18 | `self.petugas = None` | Belum ada petugas login. | Menandai sesi publik. | `None` adalah state awal yang jelas. |
| 19 | `self.layar, self.menu = "warga", "buat"` | Layar awal warga dan submenu buat. | Menentukan tampilan pertama. | Pengguna langsung melihat form pengaduan tanpa login. |
| 20 | `self.detailKode = None` | Belum ada detail yang dipilih. | Menentukan daftar vs detail petugas. | Mencegah detail lama terbuka tanpa sengaja. |
| 21 | `page.title = ...` | Mengatur judul jendela. | Identitas aplikasi. | Terlihat di title bar dan taskbar. |
| 22 | `page.bgcolor, page.padding, page.spacing = LATAR, 0, 0` | Warna latar, padding root, dan jarak antar-control root. | Layout penuh dengan sidebar. | Padding/spacing default Flet akan mengganggu layout custom. |
| 23 | `page.theme_mode = ft.ThemeMode.LIGHT` | Memaksa tema terang. | Konsistensi warna. | Palet aplikasi dirancang untuk latar terang. |
| 24 | `page.theme = ft.Theme(...)` | Seed color navy dan font Segoe UI. | Menyelaraskan komponen Flet. | Warna dan font mengikuti identitas aplikasi. |
| 25 | `page.window.min_width, min_height = 980, 680` | Batas minimum jendela. | Mencegah layout rusak. | Sidebar 230 px + konten butuh ruang minimum. |
| 26 | `page.window.width, height = 1180, 780` | Ukuran awal jendela. | Pengalaman pertama yang nyaman. | Form dua kolom dan tabel butuh lebar. |
| 27 | `self.buat, self.lacak = HalamanBuat(self), HalamanLacak(self)` | Membuat dua halaman warga sekali. | Dipakai ulang saat navigasi. | Objek halaman menyimpan state field; membuat ulang akan menghapus input. |
| 28 | `self.login = HalamanLogin(self)` | Membuat halaman login. | Ditampilkan saat menu login. | Sama: satu instance agar konsisten. |
| 29 | `self.pengaduan, self.detail = HalamanDaftar(self), HalamanDetail(self)` | Membuat halaman daftar dan detail. | Navigasi petugas. | Halaman daftar bisa di-refresh tanpa membuat ulang objek. |
| 30 | `self.render()` | Merender layar awal. | Menampilkan UI pertama. | Konstruktor harus meninggalkan UI dalam keadaan siap. |

**Mengapa halaman dibuat sekali?** Flet mempertahankan state control. Jika `HalamanBuat` dibuat ulang setiap render, teks yang sudah diketik pengguna bisa hilang. Dengan menyimpan instance, perpindahan menu hanya mengganti `view` yang dipasang.

### 4.3 `pilih()` — navigasi dari sidebar (baris 33–41)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 33 | `def pilih(self, kunci: str)` | Menerima kunci menu dari `sidebar`. | Satu pintu navigasi. | Semua klik sidebar masuk ke method yang sama. |
| 34–35 | `if kunci == "login": self.layar = "login"` | Pindah ke layar login. | Menampilkan form petugas. | Login adalah layar khusus, bukan submenu warga. |
| 36–37 | `elif kunci in ("beranda", "logout"): self.petugas, self.layar, self.menu = None, "warga", "buat"` | Menghapus sesi dan kembali ke beranda warga. | Logout/beranda. | Logout harus menghapus `petugas` agar akses petugas tidak tersisa. |
| 38–39 | `else: self.menu = kunci` | Menyimpan submenu yang dipilih. | Berpindah `buat`/`lacak`/`pengaduan`. | `layar` tetap, hanya isi yang berubah. |
| 40 | `self.detailKode = None` | Mereset detail. | Mencegah detail lama tampil setelah pindah menu. | Detail hanya boleh muncul setelah `buka(kode)`. |
| 41 | `self.render()` | Merender ulang UI. | Menampilkan state baru. | State sudah berubah; tampilan harus disinkronkan. |

### 4.4 `buka()` — membuka detail pengaduan (baris 43–46)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 43 | `def buka(self, kode: str)` | Menerima kode dari baris tabel. | Membuka detail tertentu. | Kode adalah identitas pengaduan. |
| 44 | `self.detail.kode = kode` | Memberi tahu halaman detail kode mana yang dibuka. | Data untuk `HalamanDetail.refresh()`. | Halaman detail perlu tahu record yang harus diambil. |
| 45 | `self.detailKode = kode` | Menandai app bahwa mode detail aktif. | `render()` memilih detail, bukan daftar. | State navigasi dan state data dipisahkan. |
| 46 | `self.render()` | Render ulang. | Menampilkan detail. | Perubahan state belum terlihat tanpa render. |

### 4.5 `render()` — memasang layar aktif (baris 48–65)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 48 | `def render(self)` | Method utama pengganti isi jendela. | Satu tempat untuk semua layar. | Menghindari logika render tersebar. |
| 49–51 | `if layar == "login": self.login.refresh(); isi = self.login.view` | Membersihkan field login lalu memakai view login. | Form login selalu kosong saat dibuka. | Mencegah password lama terlihat. |
| 52 | `else:` | Cabang untuk layar selain login. | Memisahkan logika. | Login punya layout tanpa sidebar. |
| 53–55 | `if layar == "warga": halaman = {...}.get(menu, buat); menu, bawah = MENU_WARGA, BAWAH_WARGA` | Memilih halaman warga berdasarkan menu; fallback ke `buat`. | Navigasi buat/lacak. | `dict.get` membuat aplikasi tetap aman jika menu tidak dikenal. |
| 56–58 | `else: halaman = detail if detailKode else pengaduan; menu, bawah = MENU_PETUGAS, BAWAH_PETUGAS` | Memilih detail atau daftar petugas. | Navigasi petugas. | `detailKode` adalah penanda mode detail. |
| 59–60 | `if hasattr(halaman, "refresh"): halaman.refresh()` | Memanggil refresh hanya jika halaman punya method itu. | Memuat data terbaru pada daftar/detail. | `HalamanBuat` dan `HalamanLacak` tidak perlu refresh; memanggilnya akan merusak input/hasil. |
| 61–63 | `isi = ft.Row([sidebar(...), ft.Container(halaman.view, ...)])` | Menyusun sidebar kiri dan konten kanan. | Layout utama aplikasi. | `expand=True` membuat konten mengisi sisa lebar; padding memberi napas visual. |
| 64 | `self.page.controls.clear()` | Menghapus seluruh control root lama. | Mengganti layar. | Mencegah control lama menumpuk. |
| 65 | `self.page.add(ft.Container(isi, expand=True))` | Menambahkan root baru. | Menampilkan layar. | `Page.add()` otomatis memanggil `update()` pada Flet 1.x. |

**Poin presentasi:** `render()` adalah inti pola Single Page Application sederhana. Ia tidak membuat jendela baru; ia mengganti isi `page.controls` berdasarkan state.

### 4.6 Catatan desain `app.py`

- `detailKode` dan `detail.kode` menyimpan nilai yang sama. `detailKode` dipakai app untuk memilih layar; `detail.kode` dipakai halaman untuk mengambil data. Pemisahan ini membuat navigasi dan data tidak saling bergantung, meskipun untuk aplikasi kecil keduanya bisa disatukan.
- Halaman dibuat sekali dan di-refresh saat dibutuhkan. Ini menjaga state form dan mengurangi alokasi objek.
- `hasattr()` adalah bentuk duck typing: yang penting halaman punya method `refresh`, bukan tipe class tertentu.

---

## 5. `gui/komponen.py` — Komponen Visual Bersama

Modul ini tidak berisi class. Ia berisi konstanta tema dan fungsi pembuat control. Tujuannya agar halaman tidak mengulang definisi warna, tombol, kartu, dan badge.

### 5.1 Konstanta tema (baris 1–14)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 1 | Docstring | Menandai modul tema/komponen. | Orientasi. | Memudahkan pencarian. |
| 3–5 | `import os`, `import flet as ft` | `os` untuk cek file foto; Flet untuk control. | Dipakai `foto()` dan seluruh komponen. | Import minimal. |
| 7 | `NAVY, NAVY_AKTIF, BIRU = ...` | Tiga warna utama aplikasi. | Sidebar, tombol, aksen. | Menjaga konsistensi merek. |
| 8 | `LATAR, TEKS, REDUP, GARIS = ...` | Warna latar, teks utama, teks sekunder, garis. | Tema umum. | Memudahkan perubahan tema global. |
| 9–14 | `STATUS = {...}` | Mapping status ke `(label, warna teks, warna latar, ikon)`. | Badge status. | Satu sumber data untuk semua tampilan status. |

**Catatan:** `lencana()` saat ini memakai tiga elemen pertama; elemen ikon disimpan sebagai metadata agar komponen status mudah dikembangkan tanpa mengubah struktur data.

### 5.2 `notif()` — SnackBar (baris 17–21)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 17 | `def notif(page, pesan, galat=False)` | Menerima page, pesan, dan flag error. | Notifikasi seragam. | Semua halaman memakai fungsi yang sama. |
| 18 | `page.show_dialog(ft.SnackBar(...))` | Menampilkan SnackBar lewat dialog stack Flet. | Umpan balik non-blocking. | SnackBar tidak menghentikan interaksi seperti AlertDialog. |
| 19 | `ft.Icon(ERROR_OUTLINE if galat else CHECK_CIRCLE_OUTLINE, color="white")` | Memilih ikon sesuai jenis pesan. | Membedakan sukses dan gagal. | Pengguna mengenali status dari ikon dan warna. |
| 20 | `ft.Text(pesan, color="white", expand=True)` | Menampilkan teks putih yang mengisi lebar. | Pesan terbaca jelas. | `expand` mencegah teks terpotong. |
| 21 | `bgcolor=...; behavior=FLOATING; duration=4000` | Merah untuk error, navy untuk sukses; melayang; 4 detik. | Konsistensi feedback. | Warna dan durasi cukup untuk dibaca tanpa mengganggu. |

### 5.3 `kartu()` — container putih (baris 24–26)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 24 | `def kartu(isi, padding=24, **kw)` | Menerima control isi dan opsi tambahan. | Membungkus konten dalam kartu. | `**kw` memberi fleksibilitas tanpa membuat banyak fungsi. |
| 25 | `ft.Container(..., bgcolor="white", border_radius=16, border=...)` | Latar putih, sudut membulat, border tipis. | Memisahkan konten dari latar. | Hierarki visual dan kesan rapi. |
| 26 | `shadow=ft.BoxShadow(...); **kw` | Bayangan halus dan opsi override. | Memberi kedalaman. | Shadow tipis tidak berlebihan; `**kw` bisa mengganti padding/alignment. |

### 5.4 `judul()` — judul halaman (baris 29–34)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 29 | `def judul(teks, sub="", kembali=None)` | Menerima judul, subjudul, dan callback kembali opsional. | Header halaman. | Satu format untuk semua halaman. |
| 30 | `kepala: list[ft.Control] = []` | List kosong bertipe control. | Menampung tombol back jika ada. | Anotasi menjaga tipe list tetap fleksibel. |
| 31–32 | `if kembali: kepala.append(IconButton(...))` | Menambahkan tombol panah jika callback diberikan. | Navigasi kembali. | Halaman yang tidak punya parent tidak perlu tombol back. |
| 33–34 | `ft.Row(kepala + [ft.Column([Text(teks), Text(sub)])])` | Menggabungkan tombol dan judul/subjudul. | Header konsisten. | `Row` menempatkan back di kiri judul; `Column` menyusun dua baris teks. |

### 5.5 `lencana()` — badge status (baris 37–40)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 37 | `def lencana(status)` | Menerima nilai status (string enum). | Menampilkan badge. | Dipakai tabel, detail, dan hasil lacak. |
| 38 | `label, warna, latar, _ = STATUS[status]` | Mengambil data visual status. | Warna/label sesuai status. | Mapping terpusat; `_` menandai ikon yang belum dipakai. |
| 39–40 | `ft.Container(ft.Text(label), bgcolor=latar, padding=..., border_radius=20)` | Membuat pill berwarna. | Status mudah dipindai. | Warna + teks lebih jelas daripada teks biasa. |

### 5.6 `tombol()` — tombol utama/sekunder (baris 43–47)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 43 | `def tombol(teks, ikon, aksi, warna=NAVY, isi=True)` | Parameter tombol dan variannya. | Tombol seragam. | `isi` menentukan filled/outlined. |
| 44 | `gaya = ft.ButtonStyle(...)` | Radius dan padding tombol. | Konsistensi bentuk. | Tombol terasa satu keluarga. |
| 45–46 | `if isi: return FilledButton(...)` | Tombol utama dengan latar warna. | Aksi pokok. | FilledButton menonjol. |
| 47 | `return OutlinedButton(...)` | Tombol sekunder bergaris. | Aksi alternatif. | Tidak bersaing visual dengan aksi utama. |

**Mengapa `warna` bisa diubah?** Tombol `Tandai Selesai` memakai hijau dan `Tolak` memakai merah. Perubahan warna memberi makna semantik tanpa membuat fungsi baru.

### 5.7 `isian()` dan `pilihan()` (baris 50–57)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 50–52 | `isian()` membuat `ft.TextField` dengan border, fill, icon. | Input teks seragam. | Nama, kontak, lokasi, deskripsi, password, tanggapan. | `**kw` meneruskan opsi khusus seperti `multiline`, `password`, `on_submit`. |
| 55–57 | `pilihan()` membuat `ft.Dropdown` dengan `leading_icon`. | Input pilihan kategori. | Mencegah kategori di luar daftar. | Dropdown lebih aman dan konsisten daripada teks bebas. |

### 5.8 `logo()` (baris 60–64)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 60 | `def logo(ukuran=34, warna="white", teks=13)` | Ukuran, warna, dan ukuran teks dapat diatur. | Logo sidebar dan login. | Satu logo, dua konteks ukuran. |
| 61–64 | `ft.Column([Icon(CAMPAIGN_ROUNDED), Text("LAPOR\nPACK")])` | Ikon di atas teks dua baris, rata tengah. | Identitas visual. | Komposisi vertikal cocok untuk sidebar sempit. |

### 5.9 `baris_info()` (baris 67–71)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 67 | `def baris_info(label, nilai)` | Pasangan label–nilai. | Menampilkan detail pengaduan. | Format konsisten di banyak tempat. |
| 68 | `ft.Text(label, width=100, color=REDUP)` | Label lebar tetap. | Merapikan kolom label. | Nilai selalu mulai di posisi yang sama. |
| 69 | `ft.Text(":")` | Pemisah label dan nilai. | Keterbacaan. | Gaya daftar formal. |
| 70 | `ft.Text(nilai, expand=True, selectable=True)` | Nilai mengisi ruang dan bisa diblok. | Kode/lokasi bisa disalin. | `selectable` penting untuk kode pengaduan. |
| 71 | `vertical_alignment=START, spacing=6` | Label dan nilai rata atas. | Deskripsi panjang tetap rapi. | Mencegah label turun ke tengah saat nilai multiline. |

### 5.10 `info_pengaduan()` (baris 74–84)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 74 | `def info_pengaduan(p, lengkap=False)` | Menerima objek pengaduan dan mode lengkap. | Menampilkan data ringkas/lengkap. | Satu fungsi untuk warga dan petugas. |
| 75 | Docstring | Menjelaskan `lengkap=True` menambah kontak/petugas. | Dokumentasi perilaku. | Perbedaan data sensitif harus eksplisit. |
| 76 | `baris = [Kode, Nama Pelapor]` | Dua baris dasar. | Informasi publik. | Warga tidak perlu melihat data internal. |
| 77–78 | `if lengkap: append Kontak` | Kontak hanya untuk petugas. | Privasi pelapor. | Kontak tidak ditampilkan di halaman lacak publik. |
| 79–81 | `baris += [Kategori, Lokasi, Deskripsi, Tanggal]` | Data umum pengaduan. | Konteks laporan. | Semua peran membutuhkan data ini. |
| 82–83 | `if lengkap: append Petugas` | Nama petugas atau “Belum ditugaskan”. | Akuntabilitas penanganan. | Warga cukup melihat status/tanggapan; petugas perlu tahu penanggung jawab. |
| 84 | `return ft.Column(baris, spacing=8)` | Menyusun semua baris. | Layout detail. | Spacing 8 memberi jarak antarbaris. |

### 5.11 `foto()` (baris 87–90)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 87 | `def foto(p, tinggi=190, lebar=None)` | Membuat image dari path foto. | Menampilkan bukti visual. | Ukuran bisa disesuaikan per halaman. |
| 88 | `if p.foto and os.path.exists(p.foto):` | Cek path tidak kosong dan file benar-benar ada. | Mencegah gambar rusak. | Database bisa menyimpan path lama yang filenya sudah hilang. |
| 89 | `return ft.Image(...)` | Image dengan crop `COVER` dan sudut membulat. | Tampilan foto rapi. | `COVER` menjaga rasio tanpa distorsi. |
| 90 | `return None` | Tidak ada foto. | Pemanggil bisa memakai fallback. | `None` lebih eksplisit daripada control kosong. |

### 5.12 `timeline()` (baris 93–108)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 93 | `def timeline(daftar)` | Menerima daftar tanggapan. | Riwayat tanggapan. | Satu format untuk lacak dan detail. |
| 94–95 | `if not daftar: return Text("Belum ada tanggapan...")` | Empty state. | Memberi tahu pengguna. | UI tidak boleh kosong tanpa penjelasan. |
| 96 | `baris = []` | Menampung baris timeline. | Menyusun item. | Pola bangun list sebelum render. |
| 97 | `for i, t in enumerate(daftar):` | Iterasi dengan indeks. | Mengetahui item terakhir. | Garis penghubung terakhir harus berhenti. |
| 98 | `akhir = i == len(daftar) - 1` | Cek item terakhir. | Mengatur tinggi garis. | Tidak ada garis menggantung setelah item terakhir. |
| 99–102 | `ft.Row([Column([dot, line]), Column([...])])` | Titik biru dan garis vertikal di kiri; isi di kanan. | Visual timeline. | Membantu membaca urutan kronologis. |
| 100–101 | `Container(width=12,height=12,border_radius=6)` dan `Container(width=2,height=0 if akhir else 44)` | Titik dan garis. | Penanda waktu. | `height=0` pada item terakhir membuat timeline selesai rapi. |
| 103–105 | `Text("Petugas: " + nama)`, `Text(tanggal.strftime(...))` | Nama petugas dan waktu. | Konteks tanggapan. | Pengguna tahu siapa menjawab dan kapan. |
| 106 | `Text(t.getIsi(), selectable=True)` | Isi tanggapan. | Informasi utama. | Bisa disalin; `getIsi()` menjaga encapsulation. |
| 107 | `vertical_alignment=START, spacing=14` | Rata atas dan jarak. | Layout stabil. | Tanggapan panjang tidak menggeser titik. |
| 108 | `return ft.Column(baris, spacing=0)` | Menyusun semua item. | Timeline utuh. | Spacing diatur di dalam item, bukan antar-item. |

### 5.13 `tabel()` (baris 111–132)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 111 | `def tabel(daftar, buka)` | Menerima data dan callback buka detail. | Tabel daftar pengaduan. | Callback memisahkan tabel dari navigasi. |
| 112 | Docstring | Menjelaskan kolom dan klik baris. | Dokumentasi. | Memudahkan pemeliharaan. |
| 113–114 | `def sel(isi, bobot): return Container(isi, expand=bobot)` | Helper kolom dengan bobot. | Menyamakan lebar header dan isi. | `expand` numerik menjadi fleksibel. |
| 116–118 | `kepala = Container(Row([...]))` | Header lima kolom dengan bobot 3/2/3/2/2. | Judul kolom. | Bobot sama dengan baris data agar sejajar. |
| 119 | `isi: list[ft.Control] = [kepala]` | List dimulai dari header. | Menampung baris. | Anotasi tipe membuat list bisa diisi berbagai control. |
| 120 | `for p in daftar:` | Iterasi pengaduan. | Membuat satu baris per data. | Data dinamis. |
| 121–127 | `Row([kode, kategori, lokasi, status, tanggal])` | Lima kolom data. | Informasi ringkas. | Petugas dapat memindai laporan dengan cepat. |
| 122 | `Text(p.kode, weight=W_700, color=NAVY)` | Kode ditebalkan. | Identitas utama. | Kode adalah kunci pencarian. |
| 123 | `Text(p.kategori.nama)` | Nama kategori. | Klasifikasi. | Memudahkan prioritas. |
| 124 | `Text(p.lokasi, max_lines=1, overflow=ELLIPSIS)` | Lokasi satu baris. | Mencegah tabel melebar. | Teks panjang dipotong dengan elipsis. |
| 125 | `Row([lencana(p.status.value)])` | Badge status. | Status visual. | `value` adalah string yang dipakai mapping `STATUS`. |
| 126 | `Text(p.tanggalDibuat.strftime("%d/%m/%Y"))` | Tanggal lapor. | Kronologi. | Format Indonesia singkat. |
| 128–129 | `Container(..., ink=True, on_click=lambda e, k=p.kode: buka(k), border=...)` | Baris bisa diklik dan punya garis bawah. | Membuka detail. | `k=p.kode` mengikat nilai per baris; tanpa ini semua baris bisa membuka kode terakhir. |
| 130–131 | `if not daftar: append Text("Tidak ada pengaduan.")` | Empty state. | Informasi saat data kosong. | Mencegah tabel terlihat rusak. |
| 132 | `return ft.Column(isi, spacing=2)` | Menggabungkan header dan baris. | Tabel sederhana. | `Column` cukup untuk tabel non-scroll internal. |

**Pertanyaan khas:** “Kenapa tidak memakai `DataTable` Flet?” Jawaban: tabel ini perlu baris yang seluruhnya bisa diklik dan layout kolom fleksibel. `Container` + `Row` lebih sederhana untuk kebutuhan tersebut.

### 5.14 `sidebar()` (baris 135–151)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 135 | `def sidebar(menu, aktif, pilih, bawah)` | Menerima menu utama, menu aktif, callback, dan menu bawah. | Navigasi kiri. | Satu komponen untuk warga dan petugas. |
| 136 | Docstring | Menjelaskan format menu. | Dokumentasi. | Kontrak data jelas. |
| 137 | `def item(kunci, ikon, label):` | Helper satu item menu. | Mengurangi duplikasi. | Setiap item punya struktur sama. |
| 138 | `on = kunci == aktif` | Cek menu aktif. | Menentukan highlight. | State `menu` menentukan visual. |
| 139–141 | `Row([Icon(...), Text(label, weight=... if on else ...)])` | Ikon dan label; tebal jika aktif. | Keterbacaan. | Pengguna tahu posisi saat ini. |
| 142 | `bgcolor=NAVY_AKTIF if on else None` | Latar aktif. | Sorotan visual. | Perbedaan warna langsung terlihat. |
| 143–144 | `ink=True`, `on_click=lambda e, k=kunci: pilih(k)` | Efek klik dan callback. | Navigasi. | `k=kunci` menghindari late binding pada loop. |
| 145–151 | `ft.Container(ft.Column([...]), width=230, bgcolor=NAVY, ...)` | Logo, menu utama, spacer, divider, menu bawah. | Sidebar tetap. | `Container(expand=True)` di tengah mendorong menu bawah ke dasar. |

**Mengapa sidebar dibangun ulang setiap render?** Karena `aktif` berubah. Membangun ulang control sidebar murah dan memastikan highlight selalu benar.

---

## 6. `gui/halaman_warga.py` — Halaman Warga

### 6.1 Import (baris 1–28)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 1 | Docstring | Menandai halaman warga. | Orientasi. | Memudahkan navigasi. |
| 3 | `import contextlib` | Utilitas suppress exception. | Menahan error update saat halaman ditutup. | Update UI bisa gagal saat lifecycle berakhir. |
| 4–6 | `os`, `shutil`, `uuid` | Operasi path, copy file, nama unik. | Upload foto. | File perlu disalin dan diberi nama aman. |
| 8 | `import flet as ft` | Framework UI. | Semua control. | Konvensi. |
| 10 | `from ..exceptions import LaporPackError` | Exception domain. | Menangkap error yang bisa ditampilkan. | GUI hanya menangani error yang dikenal. |
| 11 | `DAFTAR_KATEGORI, Kategori, Pengadu` | Data kategori dan model yang dibuat GUI. | Form pengaduan. | GUI perlu membentuk objek domain untuk controller. |
| 12–28 | Import komponen | Warna, komponen, dan helper. | Tampilan halaman. | Menghindari duplikasi style. |

### 6.2 `HalamanBuat.__init__` (baris 31–56)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 31 | `class HalamanBuat:` | Class halaman form. | Membuat pengaduan. | Satu class untuk satu layar. |
| 32 | `def __init__(self, app):` | Menerima koordinator. | Akses page/controller/folder. | Halaman tidak membuat dependensi sendiri. |
| 33 | `self.app, self.page, self.controller = app, app.page, app.controller` | Alias dependensi. | Mempermudah pemanggilan. | Mengurangi `self.app.page` berulang. |
| 34 | `self.fotoPath = ""` | Path foto awal kosong. | Menandai belum ada foto. | String kosong mudah dicek. |
| 35 | `self.picker = ft.FilePicker()` | Membuat service pemilih file. | Dialog pilih foto. | FilePicker bukan control visual biasa. |
| 36 | `self.page.services.append(self.picker)` | Mendaftarkan picker ke page. | Agar dialog native bisa dipakai. | Flet 1.x memakai `page.services` untuk service. |
| 37 | `self.nama = isian(...)` | Field nama, ikon, hint, expand. | Input pelapor. | `expand=True` untuk layout dua kolom. |
| 38 | `self.kontak = isian(...)` | Field kontak opsional. | Kontak pelapor. | Boleh kosong; model mengubahnya menjadi “-”. |
| 39–40 | `self.kategori = pilihan(...)` | Dropdown dari `DAFTAR_KATEGORI`. | Memilih kategori. | Mencegah input kategori sembarang. |
| 41 | `self.lokasi = isian(...)` | Field lokasi. | Lokasi kerusakan. | Data wajib untuk laporan. |
| 42–43 | `self.deskripsi = isian(..., multiline=True, min_lines=4, max_lines=6)` | Textarea deskripsi. | Menjelaskan kerusakan. | Deskripsi butuh ruang lebih banyak. |
| 44–45 | `self.zona = ft.Container(..., ink=True, on_click=self.pilihFoto)` | Area upload yang bisa diklik. | Memilih foto. | Container kustom lebih jelas daripada tombol kecil. |
| 46 | `self._resetZona()` | Mengisi placeholder upload. | Tampilan awal. | Konten zona dibuat konsisten. |
| 47–48 | `ilustrasi = ft.Container(ft.Icon(...), ...)` | Lingkaran dekoratif. | Keseimbangan visual. | Form kiri tidak terlihat kosong. |
| 49–51 | `form = ft.Column([Row nama/kontak, Row kategori/lokasi, deskripsi, zona, tombol])` | Menyusun field. | Form lengkap. | Urutan mengikuti alur pengisian. |
| 52–56 | `self.view = ft.Column([judul(...), Row([kartu(form), ilustrasi])], scroll=..., expand=True)` | View akar halaman. | Ditampilkan `app.render()`. | Scroll mengantisipasi jendela pendek. |

**Mengapa field disimpan sebagai atribut `self`?** Agar nilainya bisa dibaca saat `kirim()` dan dikosongkan setelah sukses. Control lokal seperti `ilustrasi` tidak perlu disimpan karena tidak diubah lagi.

### 6.3 `_resetZona()` (baris 58–63)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 58 | `def _resetZona(self):` | Method privat. | Mengembalikan area upload ke placeholder. | Hanya dipakai internal class. |
| 59–61 | `Column([Icon(IMAGE_OUTLINED), Text("Upload Foto"), Text("Klik untuk memilih foto")])` | Ikon dan dua teks petunjuk. | Empty state upload. | Pengguna tahu area itu bisa diklik. |
| 62–63 | `horizontal_alignment=CENTER`, `alignment=CENTER`, `spacing=2` | Rata tengah. | Tampilan rapi. | Area upload berbentuk kotak; isi harus terpusat. |

### 6.4 `pilihFoto()` (baris 65–74)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 65 | `async def pilihFoto(self, e):` | Event handler asynchronous. | Menunggu dialog file. | `pick_files()` adalah operasi async. |
| 66 | `hasil = await self.picker.pick_files(...)` | Membuka dialog gambar. | Memilih file. | `file_type=IMAGE` memfilter file non-gambar. |
| 67 | `if hasil and hasil[0].path:` | Validasi hasil dan path. | Mencegah error bila user membatalkan. | `pick_files` bisa mengembalikan list kosong; path bisa `None`. |
| 68 | `self.fotoPath = hasil[0].path` | Menyimpan path sumber. | Dipakai saat submit. | Belum menyalin file agar tidak ada file yatim jika batal. |
| 69–72 | `isi = [Image(preview), Column([nama file, "Klik untuk mengganti"])]` | Preview dan info file. | Konfirmasi visual. | Pengguna melihat foto yang dipilih. |
| 73 | `self.zona.content = ft.Row(isi, ...)` | Mengganti placeholder dengan preview. | Feedback langsung. | Area upload tetap sama, isinya berubah. |
| 74 | `self.page.update()` | Mengirim perubahan ke UI. | Menampilkan preview. | Mutasi properti control tidak otomatis tampil tanpa update. |

### 6.5 `_salinFoto()` (baris 76–83)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 76 | `def _salinFoto(self):` | Method privat. | Menyalin foto ke folder aplikasi. | Detail filesystem tidak perlu diketahui halaman lain. |
| 77 | Docstring | Menjelaskan tujuan penyalinan. | Dokumentasi. | Alasan bisnis penting: file asli bisa dipindah. |
| 78–79 | `if not self.fotoPath: return ""` | Tidak ada foto → string kosong. | Menandai opsional. | Model menerima `foto=""`. |
| 80 | `os.makedirs(self.app.folderFoto, exist_ok=True)` | Membuat folder jika belum ada. | Tempat salinan. | `exist_ok` mencegah error saat folder sudah ada. |
| 81 | `tujuan = os.path.join(folder, f"{uuid.uuid4().hex[:10]}{ext}")` | Nama unik 10 karakter + ekstensi asli. | Menghindari bentrok nama. | Dua file bernama sama tidak saling menimpa. |
| 82 | `shutil.copyfile(self.fotoPath, tujuan)` | Menyalin file. | Foto tetap tersedia. | File asli bisa dipindah/dihapus pengguna. |
| 83 | `return tujuan` | Mengembalikan path salinan. | Disimpan ke database. | Database harus menunjuk file milik aplikasi. |

### 6.6 `kirim()` — submit pengaduan (baris 85–112)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 85 | `def kirim(self, e):` | Event handler tombol kirim. | Memproses form. | Satu entry point untuk submit. |
| 86 | `fotoTersalin = ""` | Inisialisasi path salinan. | Bisa dibersihkan jika gagal. | Harus diketahui apakah file sudah dibuat. |
| 87 | `try:` | Mulai operasi yang bisa gagal domain. | Menangani error validasi. | Copy dan create bisa menghasilkan `LaporPackError`. |
| 88 | `fotoTersalin = self._salinFoto()` | Salin foto lebih dulu. | Mendapat path final. | Database harus menyimpan path yang persisten. |
| 89–92 | `p = self.controller.buatPengaduan(Pengadu(...), {...})` | Membentuk `Pengadu` dan data, lalu memanggil controller. | Menyimpan pengaduan. | GUI tidak menyentuh DAO/SQL. |
| 89 | `Pengadu(self.nama.value or "", self.kontak.value or "")` | Mengubah field menjadi objek domain. | Identitas pelapor. | Model memvalidasi nama. |
| 90 | `"lokasi": self.lokasi.value, "deskripsi": self.deskripsi.value` | Mengambil nilai field. | Data laporan. | Controller/model memvalidasi isi. |
| 91 | `"kategori": Kategori(self.kategori.value) if ... else None` | Membuat kategori hanya jika dipilih. | Data kategori. | `None` memicu validasi “kategori wajib dipilih”. |
| 92 | `"foto": fotoTersalin` | Path foto hasil salinan. | Bukti visual. | Bukan path sementara dari picker. |
| 93 | `except LaporPackError as ex:` | Menangkap error domain. | Menampilkan pesan ke pengguna. | Error validasi/bisnis memang untuk pengguna. |
| 94–95 | `if fotoTersalin and os.path.exists(...): os.remove(...)` | Hapus foto yatim. | Menjaga kebersihan folder. | Jika penyimpanan gagal, file tidak boleh tertinggal. |
| 96 | `notif(self.page, str(ex), True)` | SnackBar error. | Memberi tahu penyebab. | Pesan exception sudah berbahasa manusia. |
| 97 | `return` | Hentikan proses. | Tidak lanjut ke reset/dialog sukses. | Submit gagal bukan sukses. |
| 98 | `kode = p.kode` | Simpan kode sebelum reset. | Ditampilkan ke pengguna. | Kode adalah kunci lacak. |
| 99–100 | `for f in (nama, kontak, lokasi, deskripsi): f.value = ""` | Kosongkan field. | Form siap dipakai lagi. | Mencegah kiriman ganda tidak sengaja. |
| 101 | `self.kategori.value, self.fotoPath = None, ""` | Reset kategori dan path. | State form bersih. | Konsisten dengan field lain. |
| 102 | `self._resetZona()` | Kembalikan placeholder upload. | Visual ikut bersih. | Jangan menampilkan preview foto lama. |
| 104–111 | `self.page.show_dialog(ft.AlertDialog(...))` | Dialog sukses berisi kode. | Pengguna mencatat kode. | Warga tidak punya akun; kode satu-satunya cara lacak. |
| 105 | `shape=ft.RoundedRectangleBorder(radius=18)` | Sudut dialog. | Estetika. | Konsisten dengan kartu. |
| 106 | `title=Row([Icon(CHECK_CIRCLE), Text("Pengaduan terkirim!")])` | Judul sukses. | Konfirmasi. | Ikon + teks jelas. |
| 107 | `Text("Simpan kode ini...")` | Instruksi. | Edukasi pengguna. | Kode mudah hilang jika tidak dijelaskan. |
| 108–109 | `Container(Text(kode, size=24, selectable=True), ...)` | Kode besar dan bisa diblok. | Memudahkan salin. | `selectable` penting untuk kode. |
| 110 | `tight=True, spacing=12` | Dialog ringkas. | Fokus ke kode. | Tidak perlu ruang kosong besar. |
| 111 | `actions=[FilledButton("Selesai", on_click=lambda ev: page.pop_dialog())]` | Tombol menutup dialog. | Kembali ke form. | `pop_dialog` menutup dialog teratas. |
| 112 | `self.page.update()` | Update eksplisit setelah dialog. | Memastikan state terbaru tampil. | `show_dialog` sudah update, tetapi update tambahan aman untuk batch perubahan. |

**Mengapa hanya menangkap `LaporPackError`?** Karena error di luar itu (bug program, error filesystem yang tidak terduga) tidak boleh disamarkan sebagai kesalahan input. Prinsipnya: tangani error yang dikenal, biarkan bug terlihat saat development.

**Mengapa kode ditampilkan di dialog, bukan halaman baru?** Karena alur submit selesai di tempat; dialog menghentikan langkah tanpa kehilangan konteks form.

### 6.7 `HalamanLacak.__init__` (baris 115–123)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 115 | `class HalamanLacak:` | Class halaman pencarian. | Melacak pengaduan. | Satu class satu layar. |
| 116 | `def __init__(self, app):` | Konstruktor. | Menyiapkan UI. | Dependensi dari app. |
| 117 | `self.app, self.page, self.controller = ...` | Alias. | Akses mudah. | Konsistensi dengan halaman lain. |
| 118 | `self.kode = isian(... on_submit=self.cari)` | Field kode; Enter memicu cari. | Input kode. | Mempercepat penggunaan keyboard. |
| 119 | `self.hasil = ft.Column(tight=True)` | Wadah hasil kosong. | Tempat hasil dinamis. | Bisa diganti tanpa membangun ulang seluruh view. |
| 120–123 | `self.view = Column([judul, Row([field, tombol]), hasil], ...)` | View pencarian. | Ditampilkan app. | Scroll dan expand menjaga layout. |

### 6.8 `cari()` (baris 125–142)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 125 | `def cari(self, e):` | Event handler pencarian. | Mencari berdasarkan kode. | Dipakai tombol dan `on_submit`. |
| 126 | `try:` | Mulai pencarian. | Menangkap error domain. | Kode tidak ditemukan adalah kondisi normal. |
| 127 | `p = self.controller.cariPengaduan(self.kode.value or "")` | Memanggil controller. | Mendapat objek pengaduan. | Controller menormalisasi kode dan mengambil data. |
| 128 | `except LaporPackError as ex:` | Tangkap error domain. | Tampilkan pesan. | Error pencarian bukan crash. |
| 129 | `self.hasil.controls = []` | Hapus hasil lama. | Cegah hasil basi. | Pesan error tidak boleh berdampingan dengan data lama. |
| 130 | `notif(self.page, str(ex), True)` | SnackBar error. | Umpan balik. | Sama dengan form. |
| 131 | `else:` | Jalur sukses. | Membangun hasil. | Try/except/else memisahkan alur. |
| 132 | `gambar = foto(p, 150, 220) or ft.Icon(DESCRIPTION, ...)` | Foto atau ikon fallback. | Selalu ada visual. | Laporan tanpa foto tetap terlihat lengkap. |
| 133–140 | `self.hasil.controls = [kartu(Column([...]))]` | Kartu hasil: header, info, divider, timeline. | Menampilkan detail lacak. | Satu kartu ringkas, tidak perlu halaman baru. |
| 134–135 | `Row([Text("Hasil Pencarian"), lencana(status)], alignment=SPACE_BETWEEN)` | Header dan status. | Ringkasan cepat. | Status adalah informasi paling penting. |
| 136–137 | `Row([Container(gambar), Container(info_pengaduan(p), expand=True)])` | Foto dan data. | Layout dua kolom. | Foto di kiri, teks di kanan; `expand` memberi ruang teks. |
| 138 | `ft.Divider(color=GARIS)` | Garis pemisah. | Hierarki visual. | Memisahkan info dan riwayat. |
| 139 | `Text("Riwayat Tanggapan", ...)` | Judul bagian. | Orientasi. | Pengguna tahu bagian berikutnya. |
| 140 | `timeline(p.daftarTanggapan)` | Timeline tanggapan. | Riwayat. | Memakai komponen bersama. |
| 141–142 | `with contextlib.suppress(Exception): self.page.update()` | Update UI, abaikan error lifecycle. | Menampilkan hasil. | Jika jendela sudah ditutup saat callback selesai, update bisa gagal; jangan crash. |

**Mengapa `info_pengaduan(p)` tanpa `lengkap=True`?** Halaman lacak adalah area publik. Kontak pelapor dan nama petugas tidak perlu ditampilkan. Ini keputusan privasi, bukan sekadar estetika.

---

## 7. `gui/halaman_petugas.py` — Halaman Petugas

### 7.1 Import (baris 1–21)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 1 | Docstring | Menandai halaman petugas. | Orientasi. | Navigasi source. |
| 3 | `import flet as ft` | Framework UI. | Semua control. | Konvensi. |
| 5 | `AutentikasiError, LaporPackError` | Exception domain. | Login dan aksi. | GUI menampilkan pesan domain. |
| 6 | `StatusPengaduan as S` | Enum status dengan alias pendek. | Perbandingan status. | `S.MENUNGGU_VERIFIKASI` lebih ringkas. |
| 7–21 | Import komponen | Tombol, kartu, tabel, timeline, dll. | Tampilan petugas. | Reuse komponen warga. |

### 7.2 `HalamanLogin.__init__` (baris 24–39)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 24 | `class HalamanLogin:` | Class form login. | Autentikasi petugas. | Satu layar satu class. |
| 25 | `def __init__(self, app):` | Konstruktor. | Menyiapkan form. | Dependensi eksplisit. |
| 26 | `self.app, self.page = app, app.page` | Alias app/page. | Akses state dan UI. | Konsisten. |
| 27 | `self.user = isian("Username", ..., autofocus=True)` | Field username fokus awal. | Input username. | Mempercepat login. |
| 28–29 | `self.sandi = isian(..., password=True, can_reveal_password=True, on_submit=self.masuk)` | Field password tersembunyi, bisa dilihat, Enter login. | Input password. | Keamanan + kenyamanan. |
| 30–39 | `self.view = Container(Container(Column([...])))` | Kartu login di tengah layar. | Layout login. | Dua Container: satu untuk ukuran kartu, satu untuk centering. |
| 31 | `Container(logo(54, NAVY, 22), alignment=CENTER)` | Logo besar. | Identitas. | Login butuh branding. |
| 32–33 | `Text("Login Petugas", ...)` | Judul form. | Konteks. | Pengguna tahu sedang login sebagai petugas. |
| 34 | `self.user, self.sandi` | Menyisipkan field ke Column. | Input. | Control sudah dibuat. |
| 35 | `tombol("Login", LOGIN, self.masuk)` | Tombol submit. | Memproses login. | Memakai komponen tombol bersama. |
| 36–37 | `TextButton("Kembali ke Beranda", on_click=lambda e: app.pilih("beranda"))` | Tombol kembali. | Keluar dari login. | Navigasi tetap lewat app. |
| 38 | `spacing=14, horizontal_alignment=STRETCH, scroll=AUTO` | Jarak, lebar penuh, scroll. | Form rapi. | Field mengisi kartu; scroll untuk layar kecil. |
| 39 | `width=380, padding=20, expand=True, alignment=CENTER, bgcolor="white"` | Ukuran kartu dan latar. | Fokus ke form. | Kartu putih di tengah latar aplikasi. |

### 7.3 `refresh()` dan `masuk()` (baris 41–53)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 41–42 | `def refresh(self): self.user.value = self.sandi.value = ""` | Mengosongkan field. | Login selalu bersih. | Password lama tidak boleh terlihat. |
| 44 | `def masuk(self, e):` | Event handler login. | Memvalidasi akun. | Satu entry point. |
| 45 | `username, password = (self.user.value or "").strip(), self.sandi.value or ""` | Normalisasi input. | Menghindari spasi tak sengaja. | Username biasanya tidak peka spasi tepi. |
| 46 | `akun = next((p for p in self.app.daftarPetugas if p.login(username, password)), None)` | Cari akun pertama yang cocok. | Autentikasi. | `Petugas.login()` memverifikasi hash, bukan teks biasa. |
| 47–49 | `if akun is None: notif(...); return` | Pesan gagal generik. | Menolak login. | Tidak membocorkan apakah username atau password yang salah. |
| 50 | `self.app.petugas = akun` | Simpan sesi. | Akses halaman petugas. | State login ada di app. |
| 51 | `self.app.layar, self.app.menu = "petugas", "pengaduan"` | Pindah ke daftar. | Layar petugas. | Login sukses langsung ke pekerjaan utama. |
| 52 | `notif(... f"Selamat datang, {akun.getNama()}!")` | Sambutan. | Umpan balik. | Mengonfirmasi akun yang login. |
| 53 | `self.app.render()` | Render layar petugas. | Menampilkan daftar. | State sudah berubah. |

**Mengapa login tidak query database?** Daftar akun petugas disediakan `main.py` sebagai konfigurasi aplikasi. Login memverifikasi objek `Petugas` di memori. Ini cukup untuk skala tugas; jika aplikasi berkembang, akun bisa dipindah ke tabel dan autentikasi dipindah ke service/DAO.

### 7.4 `HalamanDaftar` (baris 56–65)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 56–57 | `class HalamanDaftar:` + docstring | Halaman daftar semua laporan. | Melihat data. | Satu class satu tanggung jawab. |
| 58 | `def __init__(self, app):` | Konstruktor. | Menyiapkan view. | Dependensi dari app. |
| 59 | `self.app, self.page, self.controller = ...` | Alias. | Akses controller. | Konsisten. |
| 60 | `self.tabel = ft.Container()` | Wadah tabel kosong. | Diisi saat refresh. | View stabil; hanya isi yang berubah. |
| 61–62 | `self.view = Column([judul, kartu(self.tabel)], ...)` | Header dan kartu tabel. | Layout daftar. | Scroll dan expand. |
| 64 | `def refresh(self):` | Memuat data terbaru. | Dipanggil `app.render()`. | Data harus segar setelah status berubah. |
| 65 | `self.tabel.content = tabel(self.controller.daftarPengaduan(), self.app.buka)` | Ambil semua data, bangun tabel, pasang callback buka. | Menampilkan daftar. | Controller adalah satu-satunya jalur data. |

### 7.5 `HalamanDetail.__init__` (baris 68–72)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 68 | `class HalamanDetail:` | Halaman detail. | Melihat dan mengubah satu laporan. | Fokus pada satu record. |
| 69 | `def __init__(self, app):` | Konstruktor. | Menyiapkan view. | Dependensi eksplisit. |
| 70 | `self.app, self.page, self.controller = ...` | Alias. | Akses state/controller. | Konsisten. |
| 71 | `self.kode: str \| None = None` | Kode belum dipilih. | Guard di refresh. | Halaman tidak boleh mencari `None`. |
| 72 | `self.view = ft.Column(spacing=18, expand=True, scroll=AUTO)` | View kosong yang bisa diisi. | Wadah dinamis. | `refresh()` mengganti `controls`. |

### 7.6 `HalamanDetail.refresh()` (baris 74–100)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 74 | `def refresh(self):` | Memuat detail berdasarkan `self.kode`. | Menampilkan data terbaru. | Dipanggil setiap kembali ke detail. |
| 75–76 | `if self.kode is None: return` | Guard. | Mencegah pencarian kosong. | `refresh()` bisa dipanggil sebelum `buka()`. |
| 77 | `p = self.controller.cariPengaduan(self.kode)` | Ambil data. | Objek domain untuk tampilan. | GUI tidak query SQL. |
| 78 | `info = Container(info_pengaduan(p, True), expand=True)` | Info lengkap termasuk kontak/petugas. | Kebutuhan petugas. | Petugas perlu data koordinasi. |
| 79 | `gambar = foto(p, 190, 260)` | Foto opsional. | Bukti visual. | Bisa `None`. |
| 80 | `isi: list[ft.Control] = [info]` | List konten kiri. | Menampung info/foto. | Tipe fleksibel. |
| 81–82 | `if gambar: isi.insert(0, Container(Container(gambar), ...))` | Foto di depan info jika ada. | Layout foto–teks. | Tanpa foto, info tetap rapi. |
| 83 | `kiri = ft.Row(isi, vertical_alignment=START)` | Baris konten atas. | Foto + info. | Rata atas untuk teks panjang. |
| 84 | `aksi = []` | List tombol aksi. | Menampung tombol sesuai status. | Tombol dibangun dinamis. |
| 85–87 | `if status == MENUNGGU: append Verifikasi` | Tombol verifikasi. | Memajukan status. | Hanya relevan saat menunggu. |
| 88–90 | `if status == DIPROSES: append Tandai Selesai` | Tombol selesai. | Menutup laporan. | Hanya relevan saat diproses. |
| 91–93 | `if status in (MENUNGGU, DIPROSES): append Tolak` | Tombol tolak. | Menolak laporan. | Status final tidak bisa ditolak lagi. |
| 94 | `aksi.append(tombol("Tambah Tanggapan", ..., isi=False))` | Tombol tanggapan selalu ada. | Komunikasi petugas–warga. | Saat ini tanggapan diizinkan sebagai catatan tambahan. |
| 95–100 | `self.view.controls = [header, kartu(kiri), kartu(timeline), Row(aksi)]` | Menyusun seluruh detail. | Tampilan final. | Mengganti isi view tanpa membuat ulang objek. |
| 96–97 | `Row([judul(...), lencana(status)], alignment=SPACE_BETWEEN)` | Judul dan badge. | Header. | Status terlihat sejajar judul. |
| 98–99 | `kartu(kiri)` dan `kartu(Column([...timeline]))` | Dua kartu. | Pemisahan informasi. | Foto/info dan riwayat tidak bercampur. |
| 100 | `ft.Row(aksi, spacing=10, wrap=True)` | Tombol aksi. | Aksi status. | `wrap` mencegah tombol keluar layar. |

**Mengapa tombol status ditentukan di GUI?** Untuk UX: pengguna tidak melihat aksi yang tidak mungkin. Namun validasi tetap dilakukan model/controller. Jadi tidak ada tombol “Selesai” saat status masih menunggu, tetapi jika state berubah di belakang layar, controller tetap menolak transisi tidak valid.

### 7.7 `_jalan()` — pembungkus aksi (baris 102–112)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 102 | `def _jalan(self, fungsi, pesan):` | Menerima fungsi aksi dan pesan sukses. | Membuat event handler. | Menghindari duplikasi try/except di tiga tombol. |
| 103 | `def jalan(e):` | Handler yang dikembalikan. | Dipasang ke tombol. | Flet mengirim event `e`. |
| 104–105 | `try: fungsi()` | Jalankan aksi tanpa argumen. | Memanggil controller. | Lambda sudah membungkus kode/status. |
| 106–108 | `except LaporPackError: notif(...); return` | Tangani error domain. | Pesan ke pengguna. | Aksi gagal tidak boleh menampilkan pesan sukses. |
| 109 | `notif(self.page, pesan)` | Pesan sukses. | Konfirmasi. | Pengguna tahu aksi berhasil. |
| 110 | `self.refresh()` | Muat ulang detail. | Status/tombol ikut berubah. | Data di layar harus sinkron dengan database. |
| 111 | `self.page.update()` | Kirim perubahan. | Tampilkan hasil. | Refresh mengubah `view.controls`. |
| 112 | `return jalan` | Kembalikan handler. | Dipakai `tombol(...)`. | Pola higher-order function. |

**Mengapa `fungsi` berupa lambda?** Karena tombol yang berbeda perlu aksi berbeda, tetapi pola penanganan error/refresh-nya sama. Contoh: `lambda: controller.verifikasiPengaduan(self.kode)`.

### 7.8 `_dialogTanggapan()` (baris 114–132)

| Baris | Kode | Apa dan bagaimana | Untuk apa | Mengapa |
|---|---|---|---|---|
| 114 | `def _dialogTanggapan(self, e):` | Membuka dialog tanggapan. | Input petugas. | Dialog fokus, tidak memenuhi halaman. |
| 115 | `isi = isian(..., multiline=True, min_lines=3, max_lines=5)` | Textarea tanggapan. | Menulis pesan. | Butuh beberapa baris. |
| 117 | `def kirim(ev):` | Handler tombol kirim. | Memproses tanggapan. | Closure mengakses `isi`. |
| 118–119 | `self.controller.tambahTanggapan(self.kode, isi.value, self.app.petugas)` | Kirim ke controller. | Validasi + simpan. | GUI tidak menyimpan tanggapan langsung. |
| 120–122 | `except LaporPackError: notif(...); return` | Error domain. | Dialog tetap terbuka. | Pengguna bisa memperbaiki input. |
| 123 | `self.page.pop_dialog()` | Tutup dialog. | Kembali ke detail. | Aksi sukses selesai. |
| 124 | `notif(self.page, "Tanggapan terkirim")` | Konfirmasi. | Umpan balik. | Konsisten dengan aksi lain. |
| 125 | `self.refresh()` | Muat ulang timeline. | Tanggapan baru muncul. | Data harus sinkron. |
| 126 | `self.page.update()` | Update UI. | Tampilkan timeline baru. | Perubahan control perlu dikirim. |
| 128–132 | `self.page.show_dialog(ft.AlertDialog(...))` | Dialog dengan field, Batal, Kirim. | Input dan keputusan. | Dua aksi jelas: batal atau kirim. |
| 129 | `shape=..., title=Text("Tambah Tanggapan")` | Judul dialog. | Konteks. | Pengguna tahu aksi yang sedang dilakukan. |
| 130 | `content=Container(isi, width=460)` | Field di dalam dialog. | Lebar nyaman. | Textarea tidak terlalu sempit. |
| 131 | `TextButton("Batal", on_click=lambda ev: page.pop_dialog())` | Tombol batal. | Menutup tanpa simpan. | Aksi destruktif harus mudah dibatalkan. |
| 132 | `FilledButton("Kirim", ..., on_click=kirim)` | Tombol kirim. | Menyimpan. | Aksi utama menonjol. |

**Mengapa error tidak menutup dialog?** Karena kesalahan biasanya berasal dari input (misalnya isi kosong) atau sesi petugas. Menutup dialog akan memaksa pengguna mengetik ulang. Dialog dibiarkan terbuka agar bisa diperbaiki.

**Mengapa `self.app.petugas` bisa `None`?** Secara UI, dialog hanya bisa dibuka setelah login. Namun controller tetap memeriksa tipe `Petugas` dan melempar `AutentikasiError` jika bukan. Ini pertahanan berlapis.

---

## 8. Alur End-to-End untuk Presentasi

### 8.1 Startup

```text
main.py
  -> buatKoneksi(DB_PATH)
  -> PengaduanController(PengaduanDAO(conn))
  -> AplikasiLaporPack(page, controller, DAFTAR_PETUGAS, FOLDER_FOTO)
       -> membuat semua halaman
       -> render() layar warga/buat
```

Kalimat presentasi: “`main.py` adalah composition root. Ia membuat koneksi, controller, dan menyerahkannya ke GUI. GUI tidak membuat database sendiri.”

### 8.2 Warga membuat pengaduan

```text
Klik "Kirim Pengaduan"
  -> HalamanBuat.kirim()
  -> _salinFoto()
  -> controller.buatPengaduan(Pengadu, data)
  -> Pengadu.buatPengaduan(data)  [validasi model]
  -> PengaduanDAO.simpan(p)       [INSERT + transaksi]
  -> p.kode dikembalikan
  -> form dikosongkan
  -> AlertDialog menampilkan kode
```

Yang ditunjukkan saat demo: isi form, pilih foto, klik kirim, salin kode dari dialog.

### 8.3 Warga melacak pengaduan

```text
Input kode / tekan Enter
  -> HalamanLacak.cari()
  -> controller.cariPengaduan(kode)
  -> DAO.cariByKode(kode.strip().upper())
  -> model Pengaduan dirakit kembali
  -> kartu hasil + badge status + timeline
```

Yang ditunjukkan: masukkan kode dengan huruf kecil; controller menormalisasi menjadi uppercase.

### 8.4 Login petugas

```text
Klik "Login Petugas"
  -> app.pilih("login") -> render form login
  -> isi username/password -> HalamanLogin.masuk()
  -> cari Petugas di daftarPetugas
  -> Petugas.login() memverifikasi PBKDF2
  -> app.petugas = akun
  -> app.layar = "petugas", app.menu = "pengaduan"
  -> render daftar
```

Yang ditunjukkan: login salah menampilkan pesan generik; login benar membuka daftar.

### 8.5 Petugas melihat daftar dan detail

```text
render layar petugas
  -> HalamanDaftar.refresh()
  -> controller.daftarPengaduan()
  -> DAO.ambilSemua()
  -> tabel(...)

Klik baris
  -> app.buka(kode)
  -> HalamanDetail.refresh()
  -> controller.cariPengaduan(kode)
  -> info lengkap + foto + timeline + tombol sesuai status
```

### 8.6 Petugas mengubah status

```text
Klik Verifikasi / Tandai Selesai / Tolak
  -> _jalan(...) membuat handler
  -> controller.verifikasiPengaduan / ubahStatus
  -> model Pengaduan.ubahStatus() memvalidasi transisi
  -> DAO.updateStatus()
  -> notif sukses + refresh detail
```

Status yang valid:

| Status sekarang | Aksi yang tampil | Status tujuan |
|---|---|---|
| `MENUNGGU_VERIFIKASI` | Verifikasi | `DIPROSES` |
| `MENUNGGU_VERIFIKASI` | Tolak | `DITOLAK` |
| `DIPROSES` | Tandai Selesai | `SELESAI` |
| `DIPROSES` | Tolak | `DITOLAK` |
| `SELESAI` / `DITOLAK` | Hanya Tambah Tanggapan | tidak berubah |

### 8.7 Petugas menambah tanggapan

```text
Klik Tambah Tanggapan
  -> AlertDialog dengan TextField
  -> isi -> Kirim
  -> controller.tambahTanggapan(kode, isi, petugas)
  -> validasi Petugas + validasi isi Tanggapan
  -> DAO.simpanTanggapan()
  -> dialog ditutup
  -> timeline di-refresh
```

### 8.8 Logout

```text
Klik Logout
  -> app.pilih("logout")
  -> app.petugas = None
  -> layar = "warga", menu = "buat"
  -> detailKode = None
  -> render beranda warga
```

---

## 9. Kaitan GUI dengan OOP dan Class Diagram

### 9.1 Encapsulation

- Method internal GUI diberi awalan `_`: `_resetZona()`, `_salinFoto()`, `_jalan()`, `_dialogTanggapan()`. Tujuannya hanya dipakai di dalam class.
- State halaman disimpan sebagai atribut dan diakses lewat method seperti `refresh()`.
- Data model diakses lewat property/getter seperti `p.kode`, `p.pengadu.getNama()`, `t.getIsi()`. GUI tidak mengubah atribut privat model.

### 9.2 Abstraction

- `PengaduanController` menyediakan operasi tingkat use case: `buatPengaduan`, `cariPengaduan`, `daftarPengaduan`, `ubahStatus`, `tambahTanggapan`.
- GUI tidak perlu tahu tabel, SQL, atau cara objek dirakit dari database.
- `komponen.py` menyembunyikan detail style Flet di balik fungsi sederhana seperti `kartu()`, `tombol()`, `isian()`.

### 9.3 Inheritance

GUI **tidak memaksakan inheritance** antar-halaman karena setiap halaman punya layout dan tanggung jawab berbeda. Yang dipakai adalah **composition**: `AplikasiLaporPack` memiliki halaman; halaman memiliki control; control memiliki child.

Inheritance tetap muncul di tempat yang tepat:

- Semua exception domain turunan `LaporPackError`, sehingga GUI bisa menangkap satu tipe umum.
- `StatusPengaduan` adalah enum; nilai-nilainya menjadi state.
- Control Flet seperti `FilledButton` dan `OutlinedButton` sama-sama turunan `Control`, sehingga bisa dimasukkan ke list control.

Kalimat presentasi: “Kami tidak memakai inheritance hanya agar terlihat OOP. Inheritance dipakai saat ada hubungan ‘is-a’ yang nyata, misalnya exception. Untuk layar, hubungannya ‘has-a’, jadi composition lebih tepat.”

### 9.4 Polymorphism

- `except LaporPackError` menangkap `ValidasiError`, `PengaduanTidakDitemukanError`, `StatusTidakValidError`, dan `AutentikasiError` karena semuanya subclass. GUI menampilkan `str(ex)` tanpa perlu mengetahui class spesifik.
- `tombol()` mengembalikan `FilledButton` atau `OutlinedButton`, tetapi keduanya diperlakukan sebagai control.
- `sidebar()` menerima daftar menu dengan format sama untuk warga dan petugas.

### 9.5 Hubungan dengan diagram

Enam class GUI adalah **class pendukung presentasi** di luar 9 class inti diagram:

- `AplikasiLaporPack`
- `HalamanBuat`
- `HalamanLacak`
- `HalamanLogin`
- `HalamanDaftar`
- `HalamanDetail`

Relasi konseptual:

```text
AplikasiLaporPack  o-- HalamanBuat / HalamanLacak / HalamanLogin / HalamanDaftar / HalamanDetail
Halaman*           --> PengaduanController
PengaduanController --> PengaduanDAO
PengaduanController --> model domain
```

Jika dosen bertanya “kenapa GUI tidak ada di class diagram inti?”, jawab: diagram inti membatasi scope pada domain, controller, dan DAO. GUI adalah layer presentasi yang bergantung pada controller; keberadaannya didokumentasikan terpisah agar diagram inti tidak penuh dengan detail widget.

---

## 10. Naskah Presentasi Singkat (7 Menit)

### Menit 0:00–0:45 — Pembuka

“LAPOR PACK adalah aplikasi desktop berbasis Python dan Flet. Arsitekturnya berlapis: GUI, controller, DAO, dan model. Pada presentasi ini saya fokus ke layer GUI: bagaimana tampilan dibangun, bagaimana event diproses, dan bagaimana GUI tetap tidak mencampuri SQL atau aturan status.”

### Menit 0:45–1:45 — `app.py`

“`AplikasiLaporPack` adalah koordinator. Ia menyimpan `page`, `controller`, daftar petugas, folder foto, dan state `layar`, `menu`, `detailKode`, serta `petugas`. Method `render()` mengganti isi halaman berdasarkan state. Halaman dibuat sekali agar input tidak hilang, lalu di-refresh hanya jika punya method `refresh()`.”

### Menit 1:45–2:45 — `komponen.py`

“Komponen visual dipisahkan agar konsisten. Warna, badge status, tombol, kartu, field, sidebar, tabel, dan timeline punya satu definisi. Halaman tinggal memanggil fungsi. Ini mengurangi duplikasi dan memudahkan perubahan tema.”

### Menit 2:45–4:15 — Alur buat pengaduan

“Di `HalamanBuat`, user mengisi nama, kontak opsional, kategori, lokasi, deskripsi, dan foto. Foto hanya dipreview saat dipilih; saat submit baru disalin ke folder aplikasi dengan nama UUID. Lalu GUI memanggil `controller.buatPengaduan`. Model memvalidasi, DAO menyimpan dalam transaksi, dan GUI menampilkan kode pengaduan. Jika gagal, foto salinan dihapus agar tidak menjadi file yatim.”

### Menit 4:15–5:15 — Alur lacak

“`HalamanLacak` memanggil `controller.cariPengaduan`. Controller menormalisasi kode dan DAO mengambil data. Hasilnya ditampilkan sebagai kartu berisi status, info, dan timeline. Halaman publik tidak menampilkan kontak pelapor untuk privasi.”

### Menit 5:15–6:30 — Alur petugas

“Login memverifikasi password hash lewat `Petugas.login`. Setelah login, `HalamanDaftar` menampilkan semua laporan. Klik baris memanggil `app.buka(kode)`, lalu `HalamanDetail` menampilkan data lengkap. Tombol aksi mengikuti status: verifikasi, selesai, tolak, dan tambah tanggapan. Semua aksi dibungkus `_jalan()` agar error domain ditampilkan sebagai SnackBar dan data di-refresh.”

### Menit 6:30–7:00 — Penutup OOP

“GUI memakai composition, encapsulation melalui method privat, abstraction melalui controller, dan polymorphism melalui hierarchy exception. GUI hanya bertanggung jawab pada presentasi; aturan bisnis tetap di model dan akses data tetap di DAO.”

---

## 11. Checklist Demo

1. Jalankan `python main.py`.
2. Tunjukkan layar awal `warga/buat`.
3. Isi form, pilih foto, klik **Kirim Pengaduan**.
4. Salin kode dari dialog.
5. Buka menu **Lacak Pengaduan**, masukkan kode (coba huruf kecil).
6. Tunjukkan status, info, dan timeline.
7. Klik **Login Petugas**, coba password salah, lalu login `admin` / `admin123`.
8. Tunjukkan tabel daftar pengaduan.
9. Klik salah satu baris, tunjukkan detail dan tombol sesuai status.
10. Klik **Verifikasi**, lalu **Tambah Tanggapan**.
11. Kembali ke daftar, tunjukkan status berubah.
12. Klik **Logout**, tunjukkan kembali ke beranda warga.

---

## 12. Bank Pertanyaan Dosen dan Jawaban

### A. Arsitektur dan OOP

**1. Apa tanggung jawab layer GUI?**  
Menampilkan data, menerima input, menangani event, dan memberi umpan balik. GUI tidak mengakses database dan tidak memutuskan transisi status.

**2. Mengapa GUI tidak boleh berisi SQL?**  
Agar perubahan database tidak memaksa perubahan tampilan, dan agar aturan data tetap terpusat di DAO. Ini mengurangi coupling dan memudahkan pengujian.

**3. Mengapa memakai controller?**  
Controller menjadi batas use case. GUI memanggil operasi tingkat aplikasi, bukan method DAO satu per satu. Controller juga mengatur urutan validasi dan penyimpanan.

**4. Mengapa `AplikasiLaporPack` tidak mewarisi `ft.Page`?**  
Karena aplikasi **memiliki** page, bukan **adalah** page. Flet membangun UI dengan komposisi control. Inheritance di sini tidak memberi keuntungan dan justru mengunci desain.

**5. Di mana encapsulation di GUI?**  
Method internal memakai awalan `_`, control disimpan sebagai atribut, dan halaman hanya mengekspos `view` serta `refresh()` bila perlu.

**6. Di mana polymorphism?**  
Pada hierarchy `LaporPackError`: GUI menangkap tipe umum dan menampilkan pesan tanpa memeriksa subclass. Juga pada control Flet yang diperlakukan sebagai `Control`.

**7. Kenapa tidak ada inheritance antar-halaman?**  
Karena hubungannya bukan “HalamanBuat adalah HalamanLacak”. Setiap halaman punya layout dan event berbeda. Yang tepat adalah komposisi: app memiliki halaman, halaman memiliki control.

**8. Apakah GUI termasuk class diagram?**  
Class GUI adalah class pendukung di luar 9 class inti. Diagram inti fokus pada domain, controller, dan DAO. Detail GUI didokumentasikan terpisah.

### B. Flet dan Layout

**9. Apa fungsi `self.view`?**  
Control akar milik satu halaman. `app.render()` memasang `halaman.view` ke dalam layout utama.

**10. Mengapa halaman dibuat sekali, bukan setiap render?**  
Karena control Flet menyimpan state. Membuat ulang `HalamanBuat` setiap render bisa menghapus teks yang sedang diketik.

**11. Mengapa `page.controls.clear()` lalu `page.add()`?**  
Untuk mengganti seluruh isi jendela dengan layar baru. `page.add()` pada Flet 1.x otomatis memanggil update.

**12. Mengapa ada `page.update()` eksplisit?**  
Karena mengubah properti control tidak selalu langsung dikirim ke UI. Update diperlukan setelah batch perubahan, misalnya mengganti isi `self.hasil.controls`.

**13. Mengapa memakai `hasattr(halaman, "refresh")`?**  
Karena hanya halaman yang punya data dinamis yang perlu refresh. `HalamanBuat` dan `HalamanLacak` tidak punya `refresh()`; memanggilnya akan error.

**14. Mengapa `FilePicker` di-append ke `page.services`?**  
Di Flet 1.x, FilePicker adalah service, bukan control visual. Service harus terdaftar di page agar dialog native berfungsi.

**15. Mengapa `pilihFoto` async?**  
Karena `pick_files()` menunggu dialog sistem. `await` memberi kesempatan event loop memproses UI tanpa memblokir aplikasi.

**16. Apa fungsi `expand=True`?**  
Membuat control mengisi ruang yang tersedia. Pada `Row`/`Column`, nilai numerik seperti `expand=3` menjadi bobot fleksibel.

**17. Mengapa `selectable=True` pada kode?**  
Agar pengguna bisa memblok dan menyalin kode pengaduan, yang merupakan kunci untuk melacak laporan.

**18. Mengapa SnackBar, bukan AlertDialog, untuk error?**  
SnackBar non-blocking: pengguna tetap bisa memperbaiki form. AlertDialog dipakai untuk keputusan yang membutuhkan perhatian penuh, seperti kode pengaduan atau input tanggapan.

### C. Alur dan Business Logic

**19. Mengapa tombol status berbeda-beda?**  
Agar UI mencerminkan state machine: verifikasi hanya saat menunggu, selesai hanya saat diproses, tolak saat menunggu/diproses. Ini meningkatkan UX, tetapi model tetap memvalidasi.

**20. Apa yang terjadi jika status berubah di belakang layar?**  
Controller mengambil data terbaru sebelum mengubah status. Jika transisi tidak valid, model melempar `StatusTidakValidError`; `_jalan()` menangkapnya dan menampilkan pesan.

**21. Mengapa validasi tetap di model, bukan hanya di GUI?**  
Karena GUI bisa dilewati (misalnya unit test atau pemanggilan controller langsung). Model adalah pertahanan terakhir integritas data.

**22. Mengapa kontak tidak ditampilkan di halaman lacak?**  
Halaman lacak bersifat publik. `info_pengaduan(p)` tanpa `lengkap=True` menyembunyikan kontak dan nama petugas untuk privasi.

**23. Mengapa foto disalin, bukan langsung memakai path asli?**  
File asli bisa dipindah atau dihapus pengguna. Salinan di folder aplikasi membuat data tetap valid.

**24. Mengapa nama file memakai UUID?**  
Mencegah tabrakan nama dan menghindari ketergantungan pada nama file asli. Ekstensi tetap dipertahankan agar file bisa dibuka.

**25. Mengapa foto dihapus jika penyimpanan pengaduan gagal?**  
Agar tidak ada file yatim yang memenuhi folder tetapi tidak tercatat di database.

**26. Mengapa hanya menangkap `LaporPackError`?**  
Karena itu error domain yang memang bisa dijelaskan ke pengguna. Bug pemrograman atau error sistem tidak boleh ditelan diam-diam.

**27. Mengapa kode pengaduan ditampilkan di dialog?**  
Warga tidak memiliki akun. Kode adalah satu-satunya identitas untuk melacak laporan, jadi harus terlihat dan mudah disalin.

**28. Bagaimana kode dinormalisasi?**  
Controller memanggil `kode.strip().upper()` sebelum mencari, sehingga input `lp-...` tetap ditemukan.

### D. Login, Keamanan, dan Data

**29. Mengapa password tidak disimpan sebagai teks biasa?**  
`main.py` menyimpan hash dari `buatHash()`, dan `Petugas.login()` memverifikasi dengan PBKDF2-SHA256 serta `hmac.compare_digest`. GUI tidak pernah membandingkan password mentah.

**30. Mengapa pesan login salah dibuat generik?**  
Agar tidak membocorkan apakah username atau password yang salah. Ini mengurangi information leakage.

**31. Mengapa akun petugas berasal dari `main.py`?**  
Untuk scope aplikasi ini, akun adalah konfigurasi awal. Jika kebutuhan berkembang, akun dapat dipindah ke tabel dan autentikasi ke service/DAO tanpa mengubah layout GUI.

**32. Apakah logout menghapus data?**  
Tidak. Logout hanya menghapus sesi di memori (`self.petugas = None`) dan kembali ke beranda. Data pengaduan tetap di database.

### E. Pertanyaan “kenapa baris ini ada?”

**33. Kenapa `lambda e, k=p.kode: buka(k)` memakai `k=p.kode`?**  
Karena lambda di dalam loop harus mengikat nilai `p.kode` saat baris dibuat. Tanpa default argument, semua lambda bisa menangkap nilai terakhir (late binding).

**34. Kenapa `_jalan()` mengembalikan function?**  
Karena Flet membutuhkan event handler. `_jalan()` adalah factory: ia membuat handler yang sudah dilengkapi try/except, notifikasi, refresh, dan update.

**35. Kenapa `_dialogTanggapan()` membuat field baru setiap kali dipanggil?**  
Agar dialog selalu mulai kosong dan tidak membawa input lama. Field hanya hidup selama dialog dibuka.

**36. Kenapa `HalamanDetail.refresh()` punya guard `if self.kode is None`?**  
Karena `refresh()` bisa dipanggil oleh `render()` sebelum ada kode dipilih. Guard mencegah pemanggilan controller dengan `None`.

**37. Kenapa `app.render()` dipanggil setelah mengubah state?**  
Karena render adalah satu-satunya tempat yang menerjemahkan state menjadi layout. Tanpa render, state berubah tetapi layar tidak.

**38. Kenapa `detailKode` di-reset saat pindah menu?**  
Agar detail lama tidak muncul kembali ketika pengguna berpindah ke daftar atau halaman lain.

### F. Jika diminta menjelaskan baris acak

Gunakan formula empat langkah:

1. **Apa:** sebut control/statement-nya, misalnya “ini membuat `ft.Container`”.
2. **Bagaimana:** sebut isi/parameter penting, misalnya “dengan padding 24, border radius 16, dan shadow”.
3. **Untuk apa:** sebut fungsi UI-nya, misalnya “membungkus form agar terlihat seperti kartu”.
4. **Mengapa:** sebut alasan desain, misalnya “agar konten terpisah dari latar dan konsisten dengan halaman lain”.

Contoh jawaban lengkap:

> “Baris ini membuat `self.zona`, yaitu `Container` yang bisa diklik. Di dalamnya nanti ada ikon dan teks upload. Saya memakai `Container` karena seluruh area harus menjadi target klik, bukan hanya tombol kecil. `on_click=self.pilihFoto` menghubungkannya ke dialog file. `ink=True` memberi efek ripple agar pengguna tahu area itu interaktif.”

---

## 13. Peta Cakupan Baris

Tabel ini memastikan seluruh baris logika GUI tercakup dalam dokumen.

| File | Rentang baris | Bagian dokumen |
|---|---|---|
| `gui/__init__.py` | 1–4 | Bagian 3 |
| `gui/app.py` | 1–11 | 4.1 |
| `gui/app.py` | 14–30 | 4.2 |
| `gui/app.py` | 33–41 | 4.3 |
| `gui/app.py` | 43–46 | 4.4 |
| `gui/app.py` | 48–65 | 4.5 |
| `gui/komponen.py` | 1–14 | 5.1 |
| `gui/komponen.py` | 17–21 | 5.2 |
| `gui/komponen.py` | 24–26 | 5.3 |
| `gui/komponen.py` | 29–34 | 5.4 |
| `gui/komponen.py` | 37–40 | 5.5 |
| `gui/komponen.py` | 43–47 | 5.6 |
| `gui/komponen.py` | 50–57 | 5.7 |
| `gui/komponen.py` | 60–64 | 5.8 |
| `gui/komponen.py` | 67–71 | 5.9 |
| `gui/komponen.py` | 74–84 | 5.10 |
| `gui/komponen.py` | 87–90 | 5.11 |
| `gui/komponen.py` | 93–108 | 5.12 |
| `gui/komponen.py` | 111–132 | 5.13 |
| `gui/komponen.py` | 135–151 | 5.14 |
| `gui/halaman_warga.py` | 1–28 | 6.1 |
| `gui/halaman_warga.py` | 31–56 | 6.2 |
| `gui/halaman_warga.py` | 58–63 | 6.3 |
| `gui/halaman_warga.py` | 65–74 | 6.4 |
| `gui/halaman_warga.py` | 76–83 | 6.5 |
| `gui/halaman_warga.py` | 85–112 | 6.6 |
| `gui/halaman_warga.py` | 115–123 | 6.7 |
| `gui/halaman_warga.py` | 125–142 | 6.8 |
| `gui/halaman_petugas.py` | 1–21 | 7.1 |
| `gui/halaman_petugas.py` | 24–39 | 7.2 |
| `gui/halaman_petugas.py` | 41–53 | 7.3 |
| `gui/halaman_petugas.py` | 56–65 | 7.4 |
| `gui/halaman_petugas.py` | 68–72 | 7.5 |
| `gui/halaman_petugas.py` | 74–100 | 7.6 |
| `gui/halaman_petugas.py` | 102–112 | 7.7 |
| `gui/halaman_petugas.py` | 114–132 | 7.8 |

---

## 14. Ringkasan Satu Halaman

- `app.py` = **otak navigasi**: menyimpan state dan memilih halaman.
- `komponen.py` = **design system**: warna, tombol, kartu, tabel, sidebar.
- `halaman_warga.py` = **input dan pelacakan publik**: form, upload, cari kode.
- `halaman_petugas.py` = **operasi petugas**: login, daftar, detail, status, tanggapan.
- `controller` = **batas use case**; `model` = **aturan**; `DAO` = **database**.
- Prinsip utama: **GUI mengatur tampilan dan event, bukan SQL dan bukan aturan bisnis.**

Jika hanya punya satu kalimat untuk ditulis di slide:

> “GUI LAPOR PACK adalah layer presentasi berbasis komposisi control Flet yang membaca state dari `AplikasiLaporPack`, memanggil use case pada `PengaduanController`, dan menampilkan hasilnya tanpa mengetahui detail database.”
