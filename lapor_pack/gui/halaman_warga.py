"""Halaman warga: Buat Pengaduan dan Lacak Pengaduan."""

import asyncio
import contextlib
import os
import shutil
import uuid

import flet as ft
import flet_geolocator as fg

from ..exceptions import LaporPackError
from ..lokasi import cariAlamat, teksLokasi
from ..models import DAFTAR_KATEGORI, Kategori, Pengadu
from .komponen import (
    BIRU,
    GARIS,
    NAVY,
    REDUP,
    TEKS,
    foto,
    info_pengaduan,
    isian,
    judul,
    kartu,
    lencana,
    notif,
    pilihan,
    tabel,
    timeline,
    tombol,
)


class HalamanBuat:
    def __init__(self, app):
        self.app, self.page, self.controller = app, app.page, app.controller
        self.fotoPath = ""
        self.picker = ft.FilePicker()
        self.page.services.append(self.picker)
        self.nama = isian("Nama Pelapor", ft.Icons.PERSON_OUTLINE, hint_text="Masukkan nama Anda", expand=True)
        self.kontak = isian("Kontak (Opsional)", ft.Icons.PHONE_OUTLINED, hint_text="Contoh: 081234567890", expand=True)
        self.kategori = pilihan("Kategori", ft.Icons.CATEGORY_OUTLINED, expand=True,
                                options=[ft.dropdown.Option(k) for k in DAFTAR_KATEGORI])
        self.geo = fg.Geolocator()
        self.page.services.append(self.geo)
        self.lokasi = isian("Lokasi Kejadian", ft.Icons.PLACE_OUTLINED, hint_text="Ketik alamat atau bagikan lokasi", expand=True,
                            suffix=ft.IconButton(ft.Icons.MY_LOCATION, icon_color=BIRU, tooltip="Bagikan lokasi saya",
                                                 on_click=self.bagikanLokasi))
        self.deskripsi = isian("Deskripsi Kerusakan", ft.Icons.NOTES, multiline=True, min_lines=4, max_lines=6,
                               hint_text="Jelaskan detail kerusakan...")
        self.zona = ft.Container(border_radius=12, border=ft.Border.all(1.5, "#B8C6DD"), bgcolor="#F8FAFD", height=96,
                                 alignment=ft.Alignment.CENTER, ink=True, on_click=self.pilihFoto)
        self._resetZona()
        ilustrasi = ft.Container(ft.Icon(ft.Icons.ASSIGNMENT_TURNED_IN, size=120, color=BIRU), bgcolor="#EAF1FF",
                                 width=220, height=220, border_radius=110, alignment=ft.Alignment.CENTER)
        form = ft.Column([ft.Row([self.nama, self.kontak], spacing=14), ft.Row([self.kategori, self.lokasi], spacing=14),
                          self.deskripsi, self.zona, tombol("Kirim Pengaduan", ft.Icons.SEND_ROUNDED, self.kirim)],
                         spacing=16, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        self.view = ft.Column([judul("Form Pengaduan", "Sampaikan laporan kerusakan fasilitas umum"),
                               ft.Row([ft.Container(kartu(form), expand=True),
                                       ft.Container(ilustrasi, padding=ft.Padding.only(left=10), alignment=ft.Alignment.TOP_CENTER)],
                                      vertical_alignment=ft.CrossAxisAlignment.START)],
                              spacing=20, scroll=ft.ScrollMode.AUTO, expand=True)

    def _resetZona(self):
        self.zona.content = ft.Column([ft.Icon(ft.Icons.IMAGE_OUTLINED, color=REDUP),
                                       ft.Text("Upload Foto", weight=ft.FontWeight.W_700, color=TEKS),
                                       ft.Text("Klik untuk memilih foto", size=12, color=REDUP)],
                                      horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER,
                                      spacing=2)

    async def pilihFoto(self, e):
        hasil = await self.picker.pick_files(dialog_title="Pilih foto", file_type=ft.FilePickerFileType.IMAGE)
        if hasil and hasil[0].path:
            self.fotoPath = hasil[0].path
            isi: list[ft.Control] = [
                ft.Image(src=self.fotoPath, height=76, width=110, fit=ft.BoxFit.COVER, border_radius=8),
                ft.Column([ft.Text(hasil[0].name, color=TEKS, weight=ft.FontWeight.W_600),
                           ft.Text("Klik untuk mengganti foto", size=12, color=REDUP)], spacing=2)]
            self.zona.content = ft.Row(isi, alignment=ft.MainAxisAlignment.CENTER, spacing=16)
            self.page.update()

    async def bagikanLokasi(self, e):
        """Ambil posisi perangkat (GPS/Wi-Fi) lalu isi kolom Lokasi Kejadian."""
        self.lokasi.helper = "Mencari lokasi Anda..."
        self.page.update()
        try:
            izin = await self.geo.request_permission()
            if izin in (fg.GeolocatorPermissionStatus.DENIED, fg.GeolocatorPermissionStatus.DENIED_FOREVER):
                notif(self.page, "Izin lokasi ditolak. Aktifkan izin lokasi untuk aplikasi ini di pengaturan Windows.", True)
                return
            if not await self.geo.is_location_service_enabled():
                notif(self.page, "Layanan lokasi perangkat mati. Nyalakan dulu di Settings > Privacy > Location.", True)
                return
            pos = await asyncio.wait_for(self.geo.get_current_position(), timeout=25)
            alamat = await asyncio.to_thread(cariAlamat, pos.latitude, pos.longitude)
            self.lokasi.value = teksLokasi(alamat, pos.latitude, pos.longitude)
            notif(self.page, "Lokasi berhasil dibagikan." if alamat else
                  "Lokasi didapat (alamat tidak ditemukan, koordinat dipakai). Anda bisa mengeditnya.")
        except asyncio.TimeoutError:
            notif(self.page, "Waktu habis saat mencari lokasi. Coba lagi atau ketik alamat manual.", True)
        except Exception as ex:
            notif(self.page, f"Tidak bisa mengambil lokasi: {ex}", True)
        finally:
            self.lokasi.helper = None
            self.page.update()

    def _salinFoto(self):
        """Salin foto ke folder aplikasi supaya tetap ada walau file aslinya dipindah."""
        if not self.fotoPath:
            return ""
        os.makedirs(self.app.folderFoto, exist_ok=True)
        tujuan = os.path.join(self.app.folderFoto, f"{uuid.uuid4().hex[:10]}{os.path.splitext(self.fotoPath)[1]}")
        shutil.copyfile(self.fotoPath, tujuan)
        return tujuan

    def kirim(self, e):
        fotoTersalin = ""
        try:
            fotoTersalin = self._salinFoto()
            p = self.controller.buatPengaduan(Pengadu(self.nama.value or "", self.kontak.value or ""), {
                "lokasi": self.lokasi.value, "deskripsi": self.deskripsi.value,
                "kategori": Kategori(self.kategori.value) if self.kategori.value else None,
                "foto": fotoTersalin})
        except LaporPackError as ex:
            if fotoTersalin and os.path.exists(fotoTersalin):  # jangan tinggalkan foto yatim
                os.remove(fotoTersalin)
            notif(self.page, str(ex), True)
            return
        kode = p.kode
        for f in (self.nama, self.kontak, self.lokasi, self.deskripsi):
            f.value = ""
        self.kategori.value, self.fotoPath = None, ""
        self._resetZona()

        self.page.show_dialog(ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=18),
            title=ft.Row([ft.Icon(ft.Icons.CHECK_CIRCLE, color="#047857"), ft.Text("Pengaduan terkirim!")]),
            content=ft.Column([ft.Text("Simpan kode ini untuk memantau pengaduanmu:", color=REDUP),
                               ft.Container(ft.Text(kode, size=24, weight=ft.FontWeight.W_800, color=NAVY, selectable=True),
                                            bgcolor="#EAF1FF", padding=16, border_radius=12, alignment=ft.Alignment.CENTER)],
                              tight=True, spacing=12),
            actions=[ft.FilledButton("Selesai", bgcolor=NAVY, on_click=lambda ev: self.page.pop_dialog())]))
        self.page.update()


class HalamanLacak:
    JUMLAH_TERBARU = 50

    def __init__(self, app):
        self.app, self.page, self.controller = app, app.page, app.controller
        self.kode = isian("Masukkan kode pengaduan...", ft.Icons.SEARCH, expand=True, on_submit=self.cari)
        self.hasil = ft.Column(tight=True)
        self.terbaru = ft.Column(spacing=2, scroll=ft.ScrollMode.AUTO, expand=True)
        self.jumlah = ft.Text("", size=12, color=REDUP)
        daftar = kartu(ft.Column([
            ft.Row([ft.Text("Pengaduan Terbaru", size=18, weight=ft.FontWeight.W_800, color=TEKS), self.jumlah],
                   alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Text("Klik salah satu pengaduan untuk melihat detail dan riwayat tanggapannya.", size=13, color=REDUP),
            ft.Container(self.terbaru, height=380)], spacing=10), padding=20)
        self.view = ft.Column([
            judul("Lacak Pengaduan", "Pantau perkembangan laporan Anda"),
            ft.Row([self.kode, tombol("Cari", ft.Icons.SEARCH, self.cari)], spacing=12), self.hasil, daftar],
            spacing=20, scroll=ft.ScrollMode.AUTO, expand=True)

    def refresh(self):
        """Dipanggil tiap halaman dibuka: muat ulang daftar pengaduan terbaru (tanpa page.update)."""
        semua = self.controller.daftarPengaduan()  # sudah urut terbaru -> terlama
        self.hasil.controls = []
        self.terbaru.controls = [tabel(semua[:self.JUMLAH_TERBARU], self.bukaDariDaftar)]
        self.jumlah.value = f"{min(len(semua), self.JUMLAH_TERBARU)} dari {len(semua)} pengaduan"

    def bukaDariDaftar(self, kode):
        self.kode.value = kode
        self.cari(None)

    def cari(self, e):
        try:
            p = self.controller.cariPengaduan(self.kode.value or "")
        except LaporPackError as ex:
            self.hasil.controls = []
            notif(self.page, str(ex), True)
        else:
            gambar = foto(p, 150, 220) or ft.Icon(ft.Icons.DESCRIPTION, size=110, color="#4C8BF5")
            self.hasil.controls = [kartu(ft.Column([
                ft.Row([ft.Text("Hasil Pencarian", size=18, weight=ft.FontWeight.W_800, color=TEKS), lencana(p.status.value)],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Container(gambar, padding=ft.Padding.only(right=24)), ft.Container(info_pengaduan(p), expand=True)],
                       vertical_alignment=ft.CrossAxisAlignment.START),
                ft.Divider(color=GARIS),
                ft.Text("Riwayat Tanggapan", size=16, weight=ft.FontWeight.W_700, color=TEKS),
                timeline(p.daftarTanggapan)], spacing=14))]
        with contextlib.suppress(Exception):
            self.page.update()
