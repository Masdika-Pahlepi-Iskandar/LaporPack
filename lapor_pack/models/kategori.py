from __future__ import annotations
from typing import Optional

from ..exceptions import ValidasiError

# Pilihan kategori yang ditampilkan di form pengaduan.
DAFTAR_KATEGORI = ["Jalan Rusak", "Drainase", "Lampu Jalan", "Sampah", "Fasilitas Umum", "Lainnya"]


class Kategori:
    def __init__(self, nama: str, id: Optional[int] = None):
        if not nama or not nama.strip():
            raise ValidasiError("Nama kategori wajib diisi.")
        self._id = id
        self._nama = nama.strip()

    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        self._id = value

    @property
    def nama(self) -> str:
        return self._nama

    def getNama(self) -> str:
        return self._nama
