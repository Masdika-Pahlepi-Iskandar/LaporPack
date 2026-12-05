"""Halaman petugas: Login, Daftar Pengaduan, Detail Pengaduan."""

import flet as ft

from ..exceptions import AutentikasiError, LaporPackError
from ..models import StatusPengaduan as S
from .komponen import (
    NAVY,
    TEKS,
    foto,
    info_pengaduan,
    isian,
    judul,
    kartu,
    lencana,
    logo,
    notif,
    tabel,
    timeline,
    tombol,
)


class HalamanLogin:
    def __init__(self, app):
        self.app, self.page = app, app.page
        self.user = isian("Username", ft.Icons.PERSON, autofocus=True)
        self.sandi = isian("Password", ft.Icons.LOCK, password=True, can_reveal_password=True,
                           on_submit=self.masuk)
        self.view = ft.Container(ft.Container(ft.Column([
            ft.Container(logo(54, NAVY, 22), alignment=ft.Alignment.CENTER),
            ft.Text("Login Petugas", size=18, weight=ft.FontWeight.W_700, color=TEKS,
                    text_align=ft.TextAlign.CENTER),
            self.user, self.sandi,
            tombol("Login", ft.Icons.LOGIN, self.masuk),
            ft.TextButton("Kembali ke Beranda", icon=ft.Icons.ARROW_BACK,
                          on_click=lambda e: self.app.pilih("beranda"))],
            spacing=14, horizontal_alignment=ft.CrossAxisAlignment.STRETCH, scroll=ft.ScrollMode.AUTO),
            width=380, padding=20), expand=True, alignment=ft.Alignment.CENTER, bgcolor="white")

    def refresh(self):
        self.user.value = self.sandi.value = ""

    def masuk(self, e):
        username, password = (self.user.value or "").strip(), self.sandi.value or ""
        akun = next((p for p in self.app.daftarPetugas if p.login(username, password)), None)
        if akun is None:
            notif(self.page, str(AutentikasiError("Username atau password salah.")), True)
            return
        self.app.petugas = akun
        self.app.layar, self.app.menu = "petugas", "pengaduan"
        notif(self.page, f"Selamat datang, {akun.getNama()}!")
        self.app.render()


class HalamanDaftar:
    """Daftar semua pengaduan; klik baris untuk membuka detail."""
    def __init__(self, app):
        self.app, self.page, self.controller = app, app.page, app.controller
        self.tabel = ft.Container()
        self.view = ft.Column([judul("Pengaduan", "Daftar semua laporan warga"), kartu(self.tabel, padding=18)],
                              spacing=18, expand=True, scroll=ft.ScrollMode.AUTO)

    def refresh(self):
        self.tabel.content = tabel(self.controller.daftarPengaduan(), self.app.buka)


class HalamanDetail:
    def __init__(self, app):
        self.app, self.page, self.controller = app, app.page, app.controller
        self.kode: str | None = None
        self.view = ft.Column(spacing=18, expand=True, scroll=ft.ScrollMode.AUTO)

    def refresh(self):
        if self.kode is None:
            return
        p = self.controller.cariPengaduan(self.kode)
        info = ft.Container(info_pengaduan(p, True), expand=True)
        gambar = foto(p, 190, 260)
        isi: list[ft.Control] = [info]
        if gambar:
            isi.insert(0, ft.Container(gambar, padding=ft.Padding.only(right=22)))
        kiri = ft.Row(isi, vertical_alignment=ft.CrossAxisAlignment.START)
        aksi = []
        if p.status == S.MENUNGGU_VERIFIKASI:
            aksi.append(tombol("Verifikasi", ft.Icons.VERIFIED_OUTLINED, self._jalan(
                lambda: self.controller.verifikasiPengaduan(self.kode), "Pengaduan diverifikasi")))
        if p.status == S.DIPROSES:
            aksi.append(tombol("Tandai Selesai", ft.Icons.CHECK, self._jalan(
                lambda: self.controller.ubahStatus(self.kode, S.SELESAI), "Status: Selesai"), warna="#047857"))
        if p.status in (S.MENUNGGU_VERIFIKASI, S.DIPROSES):
            aksi.append(tombol("Tolak", ft.Icons.BLOCK, self._jalan(
                lambda: self.controller.ubahStatus(self.kode, S.DITOLAK), "Pengaduan ditolak"), warna="#B91C1C"))
        aksi.append(tombol("Tambah Tanggapan", ft.Icons.CHAT_BUBBLE_OUTLINE, self._dialogTanggapan, isi=False))
        self.view.controls = [
            ft.Row([judul("Detail Pengaduan", p.kode, kembali=lambda e: self.app.pilih("pengaduan")),
                    lencana(p.status.value)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            kartu(kiri), kartu(ft.Column([ft.Text("Riwayat Tanggapan", size=16, weight=ft.FontWeight.W_700, color=TEKS),
                                          timeline(p.daftarTanggapan)], spacing=14)),
            ft.Row(aksi, spacing=10, wrap=True)]

    def _jalan(self, fungsi, pesan):
        def jalan(e):
            try:
                fungsi()
            except LaporPackError as ex:
                notif(self.page, str(ex), True)
                return
            notif(self.page, pesan)
            self.refresh()
            self.page.update()
        return jalan

    def _dialogTanggapan(self, e):
        isi = isian("Tulis tanggapan untuk warga", ft.Icons.CHAT_BUBBLE_OUTLINE, multiline=True, min_lines=3, max_lines=5)

        def kirim(ev):
            try:
                self.controller.tambahTanggapan(self.kode, isi.value, self.app.petugas)
            except LaporPackError as ex:
                notif(self.page, str(ex), True)
                return
            self.page.pop_dialog()
            notif(self.page, "Tanggapan terkirim")
            self.refresh()
            self.page.update()

        self.page.show_dialog(ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=18), title=ft.Text("Tambah Tanggapan"),
            content=ft.Container(isi, width=460),
            actions=[ft.TextButton("Batal", on_click=lambda ev: self.page.pop_dialog()),
                     ft.FilledButton("Kirim", icon=ft.Icons.SEND, bgcolor=NAVY, on_click=kirim)]))
