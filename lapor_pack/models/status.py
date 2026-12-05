from enum import Enum


class StatusPengaduan(Enum):
    MENUNGGU_VERIFIKASI = "MENUNGGU_VERIFIKASI"
    DIPROSES = "DIPROSES"
    SELESAI = "SELESAI"
    DITOLAK = "DITOLAK"
