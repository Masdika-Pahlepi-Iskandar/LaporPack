from __future__ import annotations
import uuid
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING

from ..exceptions import StatusTidakValidError, ValidasiError
from .status import StatusPengaduan
from .tanggapan import Tanggapan

if TYPE_CHECKING:
    from .kategori import Kategori
    from .pengadu import Pengadu
    from .petugas import Petugas

# Alur status: MENUNGGU_VERIFIKASI -> DIPROSES | DITOLAK ; DIPROSES -> SELESAI | DITOLAK
_TRANSISI = {
    StatusPengaduan.MENUNGGU_VERIFIKASI: {StatusPengaduan.DIPROSES, StatusPengaduan.DITOLAK},
    StatusPengaduan.DIPROSES: {StatusPengaduan.SELESAI, StatusPengaduan.DITOLAK},
    StatusPengaduan.SELESAI: set(),
    StatusPengaduan.DITOLAK: set(),
}


def _buatKode(waktu: datetime) -> str:
    return f"LP-{waktu:%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"


class Pengaduan:
    def __init__(self, lokasi: str, deskripsi: str, kategori: "Kategori", pengadu: "Pengadu",
                 foto: str = "", kode: Optional[str] = None,
                 status: StatusPengaduan = StatusPengaduan.MENUNGGU_VERIFIKASI,
                 tanggalDibuat: Optional[datetime] = None, petugas: Optional["Petugas"] = None,
                 id: Optional[int] = None, tanggapan: Optional[List[Tanggapan]] = None):
        if not lokasi or not lokasi.strip():
            raise ValidasiError("Lokasi wajib diisi.")
        if not deskripsi or not deskripsi.strip():
            raise ValidasiError("Deskripsi wajib diisi.")
        if kategori is None:
            raise ValidasiError("Kategori wajib dipilih.")
        if pengadu is None:
            raise ValidasiError("Pengadu wajib ada.")
        self._id = id
        self._tanggalDibuat = tanggalDibuat or datetime.now()
        self._kode = kode or _buatKode(self._tanggalDibuat)
        self._lokasi = lokasi.strip()
        self._deskripsi = deskripsi.strip()
        self._foto = foto or ""
        self._status = status
        self._pengadu = pengadu
        self._kategori = kategori
        self._petugas = petugas
        # Composition: Tanggapan dimiliki oleh Pengaduan
        self._tanggapan: List[Tanggapan] = list(tanggapan or [])

    # ---- akses atribut (private di diagram) ----
    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        self._id = value

    @property
    def kode(self) -> str:
        return self._kode

    @property
    def lokasi(self) -> str:
        return self._lokasi

    @property
    def deskripsi(self) -> str:
        return self._deskripsi

    @property
    def foto(self) -> str:
        return self._foto

    @property
    def status(self) -> StatusPengaduan:
        return self._status

    @property
    def tanggalDibuat(self) -> datetime:
        return self._tanggalDibuat

    @property
    def pengadu(self) -> "Pengadu":
        return self._pengadu

    @property
    def kategori(self) -> "Kategori":
        return self._kategori

    @property
    def petugas(self) -> Optional["Petugas"]:
        return self._petugas

    @petugas.setter
    def petugas(self, value: Optional["Petugas"]) -> None:
        self._petugas = value

    @property
    def daftarTanggapan(self) -> List[Tanggapan]:
        return list(self._tanggapan)

    # ---- operasi pada diagram ----
    def ubahStatus(self, status: StatusPengaduan) -> None:
        if not isinstance(status, StatusPengaduan):
            raise ValidasiError("Status harus bertipe StatusPengaduan.")
        if status not in _TRANSISI[self._status]:
            raise StatusTidakValidError(
                f"Status tidak dapat diubah dari {self._status.value} ke {status.value}.")
        self._status = status

    def tambahTanggapan(self, tanggapan: Tanggapan) -> None:
        self._tanggapan.append(tanggapan)

    def getDetail(self) -> dict:
        return {
            "id": self._id,
            "kode": self._kode,
            "lokasi": self._lokasi,
            "deskripsi": self._deskripsi,
            "foto": self._foto,
            "status": self._status.value,
            "tanggalDibuat": self._tanggalDibuat.isoformat(timespec="seconds"),
            "pengadu": self._pengadu.getNama(),
            "kategori": self._kategori.getNama(),
            "petugas": self._petugas.getNama() if self._petugas else None,
            "tanggapan": [
                {"isi": t.getIsi(),
                 "tanggalDibuat": t.tanggalDibuat.isoformat(timespec="seconds"),
                 "petugas": t.petugas.getNama()}
                for t in self._tanggapan
            ],
        }
