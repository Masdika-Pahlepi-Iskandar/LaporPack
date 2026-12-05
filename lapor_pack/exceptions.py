"""Exception khusus domain LAPOR PACK."""


class LaporPackError(Exception):
    """Basis semua error aplikasi."""


class ValidasiError(LaporPackError):
    """Data input tidak valid."""


class PengaduanTidakDitemukanError(LaporPackError):
    """Pengaduan dengan kode tertentu tidak ada."""


class StatusTidakValidError(LaporPackError):
    """Perubahan status tidak diizinkan."""


class AutentikasiError(LaporPackError):
    """Login gagal / tidak berhak melakukan aksi."""
