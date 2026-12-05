from __future__ import annotations
import hashlib
import hmac
import os
from typing import Optional

from ..exceptions import ValidasiError
from .pengaduan import Pengaduan
from .status import StatusPengaduan

_ITERASI = 120_000


def buatHash(password: str, salt: Optional[bytes] = None) -> str:
    """Hasilkan passwordHash berformat 'salt$hash' (PBKDF2-SHA256)."""
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERASI)
    return f"{salt.hex()}${h.hex()}"


class User:
    """<<abstract>> User: tidak boleh diinstansiasi langsung."""

    def __new__(cls, *args, **kwargs):
        if cls is User:
            raise TypeError("User adalah kelas abstract, gunakan Pengadu atau Petugas.")
        return super().__new__(cls)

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


class Pengadu(User):
    def __init__(self, nama: str, kontak: str, id: Optional[int] = None):
        super().__init__(nama, id)
        self._kontak = (kontak or "").strip() or "-"  # kontak boleh kosong

    @property
    def kontak(self) -> str:
        return self._kontak

    def buatPengaduan(self, data: dict) -> Pengaduan:
        """data: lokasi, deskripsi, kategori (objek Kategori), foto (opsional)."""
        for kunci in ("lokasi", "deskripsi", "kategori"):
            if not data.get(kunci):
                raise ValidasiError(f"Field '{kunci}' wajib diisi.")
        return Pengaduan(lokasi=data["lokasi"], deskripsi=data["deskripsi"],
                         kategori=data["kategori"], pengadu=self,
                         foto=data.get("foto", ""))


class Petugas(User):
    def __init__(self, nama: str, username: str, passwordHash: str, id: Optional[int] = None):
        super().__init__(nama, id)
        if not username or not username.strip():
            raise ValidasiError("Username wajib diisi.")
        if not passwordHash:
            raise ValidasiError("Password hash wajib ada.")
        self._username = username.strip()
        self._passwordHash = passwordHash

    @property
    def username(self) -> str:
        return self._username

    @property
    def passwordHash(self) -> str:
        return self._passwordHash

    def login(self, username: str, password: str) -> bool:
        if username != self._username:
            return False
        try:
            salt_hex, hash_hex = self._passwordHash.split("$")
            h = hashlib.pbkdf2_hmac("sha256", password.encode(),
                                    bytes.fromhex(salt_hex), _ITERASI)
        except (ValueError, AttributeError):
            return False
        return hmac.compare_digest(h.hex(), hash_hex)

    def verifikasi(self, p: Pengaduan) -> None:
        """Verifikasi pengaduan: MENUNGGU_VERIFIKASI -> DIPROSES."""
        p.ubahStatus(StatusPengaduan.DIPROSES)
        if p.petugas is None:
            p.petugas = self

    def ubahStatus(self, p: Pengaduan, s: StatusPengaduan) -> None:
        p.ubahStatus(s)
        if p.petugas is None:
            p.petugas = self
