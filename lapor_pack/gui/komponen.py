"""Tema & komponen UI bersama LAPOR PACK (Flet)."""

import os

import flet as ft

NAVY, NAVY_AKTIF, BIRU = "#14305F", "#2B5199", "#2563EB"
LATAR, TEKS, REDUP, GARIS = "#F3F6FB", "#12233F", "#64748B", "#DFE6F1"
STATUS = {
    "MENUNGGU_VERIFIKASI": ("Menunggu", "#B45309", "#FEF3C7", ft.Icons.HOURGLASS_TOP),
    "DIPROSES": ("Diproses", "#1D4ED8", "#DBEAFE", ft.Icons.SETTINGS),
    "SELESAI": ("Selesai", "#047857", "#D1FAE5", ft.Icons.CHECK_CIRCLE),
    "DITOLAK": ("Ditolak", "#B91C1C", "#FEE2E2", ft.Icons.CANCEL),
}


def notif(page, pesan, galat=False):
    page.show_dialog(ft.SnackBar(
        ft.Row([ft.Icon(ft.Icons.ERROR_OUTLINE if galat else ft.Icons.CHECK_CIRCLE_OUTLINE, color="white"),
                ft.Text(pesan, color="white", expand=True)]),
        bgcolor="#B91C1C" if galat else NAVY, behavior=ft.SnackBarBehavior.FLOATING, duration=4000))


def kartu(isi, padding=24, **kw):
    return ft.Container(isi, padding=padding, bgcolor="white", border_radius=16, border=ft.Border.all(1, GARIS),
                        shadow=ft.BoxShadow(blur_radius=18, color="#14305F12", offset=ft.Offset(0, 5)), **kw)


def judul(teks, sub="", kembali=None):
    kepala: list[ft.Control] = []
    if kembali:
        kepala.append(ft.IconButton(ft.Icons.ARROW_BACK, on_click=kembali, tooltip="Kembali"))
    return ft.Row(kepala + [ft.Column([ft.Text(teks, size=26, weight=ft.FontWeight.W_800, color=TEKS),
                                       ft.Text(sub, size=14, color=REDUP)], spacing=2)], spacing=6)


def lencana(status):
    label, warna, latar, _ = STATUS[status]
    return ft.Container(ft.Text(label, size=12, weight=ft.FontWeight.W_700, color=warna), bgcolor=latar,
                        padding=ft.Padding.symmetric(horizontal=12, vertical=4), border_radius=20)


def tombol(teks, ikon, aksi, warna=NAVY, isi=True):
    gaya = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=10), padding=ft.Padding.symmetric(horizontal=22, vertical=16))
    if isi:
        return ft.FilledButton(teks, icon=ikon, on_click=aksi, style=gaya, bgcolor=warna, color="white")
    return ft.OutlinedButton(teks, icon=ikon, on_click=aksi, style=gaya)


def isian(label, ikon=None, **kw):
    return ft.TextField(label=label, prefix_icon=ikon, border_radius=10, border_color=GARIS,
                        focused_border_color=BIRU, filled=True, fill_color="#FAFCFF", **kw)


def pilihan(label, ikon=None, **kw):
    return ft.Dropdown(label=label, leading_icon=ikon, border_radius=10, border_color=GARIS,
                       filled=True, fill_color="#FAFCFF", **kw)


def logo(ukuran=34, warna="white", teks=13):
    return ft.Column([ft.Icon(ft.Icons.CAMPAIGN_ROUNDED, color=warna, size=ukuran),
                      ft.Text("LAPOR\nPACK", size=teks, weight=ft.FontWeight.W_900, color=warna,
                              text_align=ft.TextAlign.CENTER)],
                     horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)


def baris_info(label, nilai):
    return ft.Row([ft.Text(label, size=13, color=REDUP, width=100),
                   ft.Text(":", size=13, color=REDUP),
                   ft.Text(nilai, size=14, color=TEKS, weight=ft.FontWeight.W_500, expand=True, selectable=True)],
                  vertical_alignment=ft.CrossAxisAlignment.START, spacing=6)


def info_pengaduan(p, lengkap=False):
    """lengkap=True (khusus petugas) menambah Kontak & Petugas; halaman warga tidak menampilkannya."""
    baris: list[ft.Control] = [baris_info("Kode Pengaduan", p.kode), baris_info("Nama Pelapor", p.pengadu.getNama())]
    if lengkap:
        baris.append(baris_info("Kontak", p.pengadu.kontak))
    baris += [baris_info("Kategori", p.kategori.nama), baris_info("Lokasi", p.lokasi),
              baris_info("Deskripsi", p.deskripsi),
              baris_info("Tanggal Lapor", p.tanggalDibuat.strftime("%d %b %Y, %H:%M"))]
    if lengkap:
        baris.append(baris_info("Petugas", p.petugas.getNama() if p.petugas else "Belum ditugaskan"))
    return ft.Column(baris, spacing=8)


def foto(p, tinggi=190, lebar=None):
    if p.foto and os.path.exists(p.foto):
        return ft.Image(src=p.foto, height=tinggi, width=lebar, fit=ft.BoxFit.COVER, border_radius=12)
    return None


def timeline(daftar):
    if not daftar:
        return ft.Text("Belum ada tanggapan dari petugas.", size=13, color=REDUP, italic=True)
    baris = []
    for i, t in enumerate(daftar):
        akhir = i == len(daftar) - 1
        baris.append(ft.Row([
            ft.Column([ft.Container(width=12, height=12, bgcolor=BIRU, border_radius=6),
                       ft.Container(width=2, height=0 if akhir else 44, bgcolor=GARIS)],
                      spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Column([ft.Row([ft.Text("Petugas: " + t.petugas.getNama(), weight=ft.FontWeight.W_700, color=TEKS, size=13),
                               ft.Text(t.tanggalDibuat.strftime("%d %b %Y, %H:%M"), size=12, color=REDUP)],
                              spacing=14, wrap=True),
                       ft.Text(t.getIsi(), size=14, color=TEKS, selectable=True)], spacing=2, expand=True)],
            vertical_alignment=ft.CrossAxisAlignment.START, spacing=14))
    return ft.Column(baris, spacing=0)


def tabel(daftar, buka):
    """Tabel klik-baris: Kode | Kategori | Lokasi | Status | Tanggal."""
    def sel(isi, bobot):
        return ft.Container(isi, expand=bobot)

    kepala = ft.Container(ft.Row([sel(ft.Text(h, size=12, weight=ft.FontWeight.W_700, color=REDUP), b)
                                  for h, b in (("Kode", 3), ("Kategori", 2), ("Lokasi", 3), ("Status", 2), ("Tanggal", 2))]),
                          padding=ft.Padding.symmetric(horizontal=16, vertical=10), bgcolor="#F6F9FD", border_radius=8)
    isi: list[ft.Control] = [kepala]
    for p in daftar:
        isi.append(ft.Container(ft.Row([
            sel(ft.Text(p.kode, size=13, weight=ft.FontWeight.W_700, color=NAVY), 3),
            sel(ft.Text(p.kategori.nama, size=13, color=TEKS), 2),
            sel(ft.Text(p.lokasi, size=13, color=TEKS, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS), 3),
            sel(ft.Row([lencana(p.status.value)]), 2),
            sel(ft.Text(p.tanggalDibuat.strftime("%d/%m/%Y"), size=13, color=REDUP), 2)],
            vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.Padding.symmetric(horizontal=16, vertical=10), ink=True, border_radius=8,
            on_click=lambda e, k=p.kode: buka(k), border=ft.Border(bottom=ft.BorderSide(1, "#EEF2F8"))))
    if not daftar:
        isi.append(ft.Container(ft.Text("Tidak ada pengaduan.", color=REDUP, italic=True), padding=20))
    return ft.Column(isi, spacing=2)


def sidebar(menu, aktif, pilih, bawah):
    """menu/bawah: daftar (kunci, ikon, label). Aktif disorot."""
    def item(kunci, ikon, label):
        on = kunci == aktif
        return ft.Container(ft.Row([ft.Icon(ikon, color="white", size=20),
                                    ft.Text(label, color="white", size=14,
                                            weight=ft.FontWeight.W_700 if on else ft.FontWeight.W_500)], spacing=12),
                            bgcolor=NAVY_AKTIF if on else None, border_radius=10, ink=True,
                            padding=ft.Padding.symmetric(horizontal=14, vertical=12),
                            on_click=lambda e, k=kunci: pilih(k))
    return ft.Container(ft.Column([
        ft.Container(logo(), padding=ft.Padding.only(top=26, bottom=24), alignment=ft.Alignment.CENTER),
        ft.Column([item(*m) for m in menu], spacing=6),
        ft.Container(expand=True),
        ft.Divider(color="#3A5A96"),
        ft.Column([item(*m) for m in bawah], spacing=6)], expand=True),
        width=230, bgcolor=NAVY, padding=ft.Padding.symmetric(horizontal=14, vertical=8))
