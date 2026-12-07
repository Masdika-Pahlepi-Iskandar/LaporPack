from __future__ import annotations
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from ..exceptions import ValidasiError

if TYPE_CHECKING:
    from .petugas import Petugas


class Tanggapan:
    def __init__(self, isi: str, petugas: "Petugas",
                 tanggalDibuat: Optional[datetime] = None, id: Optional[int] = None):
        if not isi or not isi.strip():
            raise ValidasiError("Isi tanggapan wajib diisi.")
        self._id = id
        self._isi = isi.strip()
        self._tanggalDibuat = tanggalDibuat or datetime.now()
        self._petugas = petugas

    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        self._id = value

    @property
    def tanggalDibuat(self) -> datetime:
        return self._tanggalDibuat

    @property
    def petugas(self) -> "Petugas":
        return self._petugas

    def getIsi(self) -> str:
        return self._isi
