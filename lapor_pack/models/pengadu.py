
from typing import Optional

from .user import User
from .pengaduan import Pengaduan
from ..exceptions import ValidasiError



class Pengadu(User):
    """Class untuk pengguna yang membuat pengaduan."""

    def __init__(
        self,
        nama: str,
        kontak: str,
        id: Optional[int] = None
    ):
        super().__init__(nama, id)

        self._kontak = (kontak or "").strip() or "-"

    @property
    def kontak(self) -> str:
        return self._kontak

    def buatPengaduan(self, data: dict) -> Pengaduan:
        """Membuat pengaduan baru."""

        for kunci in ("lokasi", "deskripsi", "kategori"):
            if not data.get(kunci):
                raise ValidasiError(
                    f"Field '{kunci}' wajib diisi."
                )

        return Pengaduan(
            lokasi=data["lokasi"],
            deskripsi=data["deskripsi"],
            kategori=data["kategori"],
            pengadu=self,
            foto=data.get("foto", "")
        )
