"""LAPOR PACK - aplikasi desktop pengaduan fasilitas umum. Jalankan: python main.py"""
import os
import sys

import flet as ft

from lapor_pack import PengaduanController, PengaduanDAO, buatKoneksi
from lapor_pack.gui import AplikasiLaporPack
from lapor_pack.models import Petugas, buatHash

# Saat jadi .exe, simpan data di sebelah file .exe (bukan folder sementara PyInstaller)
FOLDER = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
          else os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(FOLDER, "lapor_pack.db")      # data permanen
FOLDER_FOTO = os.path.join(FOLDER, "foto_pengaduan")  # salinan foto yang diunggah

# Akun petugas. Tambah akun baru dengan menambah baris di daftar ini.
DAFTAR_PETUGAS = [
    Petugas("Petugas Admin", "Kelompok7", buatHash("josjis")),
]


def main(page: ft.Page):
    conn = buatKoneksi(DB_PATH)
    controller = PengaduanController(PengaduanDAO(conn))
    AplikasiLaporPack(page, controller, DAFTAR_PETUGAS, FOLDER_FOTO)


if __name__ == "__main__":
    ft.run(main)
