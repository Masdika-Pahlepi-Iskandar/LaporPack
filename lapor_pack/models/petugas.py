from __future__ import annotations

import hashlib
import hmac
import os
from typing import Optional

from .user import User
from .pengaduan import Pengaduan
from .status import StatusPengaduan
from .tanggapan import Tanggapan
from ..exceptions import ValidasiError


_ITERASI = 120_000


def buatHash(password: str, salt: Optional[bytes] = None) -> str:
    """Membuat password hash menggunakan PBKDF2-SHA256."""

    salt = salt or os.urandom(16)

    h = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        _ITERASI
    )

    return f"{salt.hex()}${h.hex()}"


class Petugas(User):
    """Class untuk petugas pengelola pengaduan."""

    def __init__(
        self,
        nama: str,
        username: str,
        passwordHash: str,
        id: Optional[int] = None
    ):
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

            h = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                bytes.fromhex(salt_hex),
                _ITERASI
            )

        except (ValueError, AttributeError):
            return False

        return hmac.compare_digest(
            h.hex(),
            hash_hex
        )

    def verifikasi(self, p: Pengaduan) -> None:
        """Mengubah status pengaduan menjadi DIPROSES."""

        p.ubahStatus(StatusPengaduan.DIPROSES)

        if p.petugas is None:
            p.petugas = self

    def ubahStatus(
        self,
        p: Pengaduan,
        s: StatusPengaduan
    ) -> None:
        """Mengubah status pengaduan."""

        p.ubahStatus(s)

        if p.petugas is None:
            p.petugas = self

    def beriTanggapan(self, p: Pengaduan, isi: str) -> Tanggapan:
        """Memberi tanggapan pada pengaduan."""

        t = Tanggapan(isi, self)
        p.tambahTanggapan(t)

        if p.petugas is None:
            p.petugas = self

        return t
