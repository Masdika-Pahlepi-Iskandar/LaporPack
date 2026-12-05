from __future__ import annotations
from typing import List

from ..dao import PengaduanDAO
from ..exceptions import AutentikasiError, PengaduanTidakDitemukanError
from ..models import Pengadu, Pengaduan, Petugas, StatusPengaduan, Tanggapan


class PengaduanController:
    """Penghubung layer GUI dan DAO. Aturan alur status ada di model Pengaduan."""

    def __init__(self, pengaduanDAO: PengaduanDAO):
        self._pengaduanDAO = pengaduanDAO

    def buatPengaduan(self, pengadu: Pengadu, data: dict) -> Pengaduan:
        p = pengadu.buatPengaduan(data)
        self._pengaduanDAO.simpan(p)
        return p

    def cariPengaduan(self, kode: str) -> Pengaduan:
        p = self._pengaduanDAO.cariByKode(kode.strip().upper()) if kode else None
        if p is None:
            raise PengaduanTidakDitemukanError(f"Pengaduan dengan kode '{kode}' tidak ditemukan.")
        return p

    def daftarPengaduan(self) -> List[Pengaduan]:
        """Tambahan di luar diagram: dibutuhkan GUI petugas untuk menampilkan semua pengaduan."""
        return self._pengaduanDAO.ambilSemua()

    def verifikasiPengaduan(self, kode: str) -> None:
        self.ubahStatus(kode, StatusPengaduan.DIPROSES)

    def ubahStatus(self, kode: str, status: StatusPengaduan) -> None:
        p = self.cariPengaduan(kode)
        p.ubahStatus(status)  # validasi alur status ada di model
        self._pengaduanDAO.updateStatus(p.kode, p.status)

    def tambahTanggapan(self, kode: str, isi: str, p: Petugas) -> None:
        if not isinstance(p, Petugas):
            raise AutentikasiError("Aksi ini hanya boleh dilakukan oleh Petugas.")
        pengaduan = self.cariPengaduan(kode)
        self._pengaduanDAO.simpanTanggapan(pengaduan.kode, Tanggapan(isi, p))
