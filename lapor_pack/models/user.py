
from __future__ import annotations
from typing import Optional

from ..exceptions import ValidasiError


class User:
    """Class induk untuk semua jenis user."""

    def __init__(self, nama: str, id: Optional[int] = None):
        if not nama or not nama.strip():
            raise ValidasiError("Nama wajib diisi.")

        self._id = id
        self._nama = nama.strip()

    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        self._id = value

    def getNama(self) -> str:
        return self._nama
