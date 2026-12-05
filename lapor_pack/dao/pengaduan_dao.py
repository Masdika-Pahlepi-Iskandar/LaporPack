from __future__ import annotations

import sqlite3
from datetime import datetime

from ..exceptions import PengaduanTidakDitemukanError
from ..models import Kategori, Pengadu, Pengaduan, Petugas, StatusPengaduan, Tanggapan

_SELECT = """
SELECT p.*, pg.nama AS pengadu_nama, pg.kontak AS pengadu_kontak,
       k.nama AS kategori_nama,
       pt.nama AS petugas_nama, pt.username AS petugas_username,
       pt.password_hash AS petugas_hash
FROM pengaduan p
JOIN pengadu pg ON pg.id = p.pengadu_id
JOIN kategori k ON k.id = p.kategori_id
LEFT JOIN petugas pt ON pt.id = p.petugas_id
"""


class PengaduanDAO:
    def __init__(self, connection: sqlite3.Connection):
        self._connection = connection

    # ---------- operasi pada diagram ----------
    def simpan(self, p: Pengaduan) -> None:
        """Simpan pengaduan baru beserta tanggapannya (satu transaksi)."""
        with self._connection:
            self._pastikanPengadu(p.pengadu)
            self._pastikanKategori(p.kategori)
            if p.petugas is not None:
                self._pastikanPetugas(p.petugas)
            cur = self._connection.execute(
                """INSERT INTO pengaduan(kode, lokasi, deskripsi, foto, status, tanggal_dibuat,
                                         pengadu_id, kategori_id, petugas_id)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (p.kode, p.lokasi, p.deskripsi, p.foto, p.status.value, p.tanggalDibuat.isoformat(),
                 p.pengadu.id, p.kategori.id, p.petugas.id if p.petugas else None))
            pengaduanId = cur.lastrowid
            if pengaduanId is None:
                raise RuntimeError("Gagal menyimpan pengaduan: ID tidak tersedia.")
            p.id = pengaduanId
            for t in p.daftarTanggapan:
                if t.id is None:
                    self._insertTanggapan(pengaduanId, t)

    def ambilSemua(self) -> list[Pengaduan]:
        rows = self._connection.execute(_SELECT + " ORDER BY p.tanggal_dibuat DESC, p.id DESC").fetchall()
        return [self._map(r) for r in rows]

    def cariByKode(self, kode: str) -> Pengaduan | None:
        r = self._connection.execute(_SELECT + " WHERE p.kode = ?", (kode,)).fetchone()
        return self._map(r) if r else None

    def updateStatus(self, kode: str, status: StatusPengaduan) -> None:
        with self._connection:
            cur = self._connection.execute(
                "UPDATE pengaduan SET status=? WHERE kode=?", (status.value, kode))
        if cur.rowcount == 0:
            raise PengaduanTidakDitemukanError(f"Pengaduan {kode} tidak ditemukan.")

    def simpanTanggapan(self, kode: str, t: Tanggapan) -> None:
        """Simpan tanggapan. Petugas penanggap pertama dicatat sebagai petugas yang menangani."""
        with self._connection:
            row = self._connection.execute(
                "SELECT id, petugas_id FROM pengaduan WHERE kode=?", (kode,)).fetchone()
            if row is None:
                raise PengaduanTidakDitemukanError(f"Pengaduan {kode} tidak ditemukan.")
            self._insertTanggapan(row["id"], t)
            if row["petugas_id"] is None:
                self._connection.execute(
                    "UPDATE pengaduan SET petugas_id=? WHERE id=?", (t.petugas.id, row["id"]))

    # ---------- helper internal ----------
    def _pastikanPengadu(self, pg: Pengadu) -> None:
        if pg.id is None:
            cur = self._connection.execute(
                "INSERT INTO pengadu(nama, kontak) VALUES (?,?)", (pg.getNama(), pg.kontak))
            pg.id = cur.lastrowid

    def _pastikanKategori(self, k: Kategori) -> None:
        if k.id is None:
            row = self._connection.execute(
                "SELECT id FROM kategori WHERE nama=? COLLATE NOCASE", (k.nama,)).fetchone()
            k.id = row["id"] if row else self._connection.execute(
                "INSERT INTO kategori(nama) VALUES (?)", (k.nama,)).lastrowid

    def _pastikanPetugas(self, pt: Petugas) -> None:
        if pt.id is None:
            row = self._connection.execute(
                "SELECT id FROM petugas WHERE username=?", (pt.username,)).fetchone()
            pt.id = row["id"] if row else self._connection.execute(
                "INSERT INTO petugas(nama, username, password_hash) VALUES (?,?,?)",
                (pt.getNama(), pt.username, pt.passwordHash)).lastrowid

    def _insertTanggapan(self, pengaduanId: int, t: Tanggapan) -> None:
        self._pastikanPetugas(t.petugas)
        cur = self._connection.execute(
            "INSERT INTO tanggapan(pengaduan_id, petugas_id, isi, tanggal_dibuat) VALUES (?,?,?,?)",
            (pengaduanId, t.petugas.id, t.getIsi(), t.tanggalDibuat.isoformat()))
        t.id = cur.lastrowid

    def _map(self, r: sqlite3.Row) -> Pengaduan:
        petugas = None
        if r["petugas_id"] is not None:
            petugas = Petugas(r["petugas_nama"], r["petugas_username"], r["petugas_hash"], r["petugas_id"])
        trows = self._connection.execute(
            """SELECT t.id, t.isi, t.tanggal_dibuat, pt.id AS pid, pt.nama, pt.username, pt.password_hash
               FROM tanggapan t JOIN petugas pt ON pt.id = t.petugas_id
               WHERE t.pengaduan_id = ? ORDER BY t.id""", (r["id"],)).fetchall()
        daftar = [Tanggapan(t["isi"], Petugas(t["nama"], t["username"], t["password_hash"], t["pid"]),
                            datetime.fromisoformat(t["tanggal_dibuat"]), t["id"]) for t in trows]
        return Pengaduan(
            lokasi=r["lokasi"], deskripsi=r["deskripsi"],
            kategori=Kategori(r["kategori_nama"], r["kategori_id"]),
            pengadu=Pengadu(r["pengadu_nama"], r["pengadu_kontak"], r["pengadu_id"]),
            foto=r["foto"], kode=r["kode"], status=StatusPengaduan(r["status"]),
            tanggalDibuat=datetime.fromisoformat(r["tanggal_dibuat"]),
            petugas=petugas, id=r["id"], tanggapan=daftar)
