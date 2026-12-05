import os
import sys
import unittest
from typing import cast

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lapor_pack import PengaduanController, PengaduanDAO, buatKoneksi
from lapor_pack.exceptions import (
    AutentikasiError,
    PengaduanTidakDitemukanError,
    StatusTidakValidError,
    ValidasiError,
)
from lapor_pack.models import (
    Kategori,
    Pengadu,
    Petugas,
    StatusPengaduan,
    User,
    buatHash,
)


class TestLaporPack(unittest.TestCase):
    def setUp(self):
        self.ctrl = PengaduanController(PengaduanDAO(buatKoneksi(":memory:")))
        self.petugas = Petugas("Budi", "budi", buatHash("rahasia123"))
        self.pengadu = Pengadu("Siti", "0812")
        self.data = {"lokasi": "Jl. A", "deskripsi": "Jalan berlubang", "kategori": Kategori("Jalan Rusak")}

    def test_user_abstract(self):
        with self.assertRaises(TypeError):
            User("x")

    def test_buat_dan_cari(self):
        p = self.ctrl.buatPengaduan(self.pengadu, self.data)
        hasil = self.ctrl.cariPengaduan(p.kode.lower())  # tidak sensitif huruf
        self.assertEqual(hasil.status, StatusPengaduan.MENUNGGU_VERIFIKASI)
        self.assertEqual(hasil.getDetail()["kategori"], "Jalan Rusak")
        self.assertEqual(len(self.ctrl.daftarPengaduan()), 1)

    def test_validasi(self):
        with self.assertRaises(ValidasiError):
            self.ctrl.buatPengaduan(self.pengadu, {**self.data, "lokasi": " "})
        with self.assertRaises(ValidasiError):
            self.ctrl.buatPengaduan(self.pengadu, {**self.data, "kategori": None})

    def test_tidak_ditemukan(self):
        with self.assertRaises(PengaduanTidakDitemukanError):
            self.ctrl.cariPengaduan("LP-XXXX")

    def test_alur_status(self):
        p = self.ctrl.buatPengaduan(self.pengadu, self.data)
        with self.assertRaises(StatusTidakValidError):
            self.ctrl.ubahStatus(p.kode, StatusPengaduan.SELESAI)
        self.ctrl.verifikasiPengaduan(p.kode)
        self.assertEqual(self.ctrl.cariPengaduan(p.kode).status, StatusPengaduan.DIPROSES)
        with self.assertRaises(StatusTidakValidError):
            self.ctrl.verifikasiPengaduan(p.kode)
        self.ctrl.ubahStatus(p.kode, StatusPengaduan.SELESAI)
        with self.assertRaises(StatusTidakValidError):
            self.ctrl.ubahStatus(p.kode, StatusPengaduan.DIPROSES)

    def test_tolak(self):
        p = self.ctrl.buatPengaduan(self.pengadu, self.data)
        self.ctrl.ubahStatus(p.kode, StatusPengaduan.DITOLAK)
        self.assertEqual(self.ctrl.cariPengaduan(p.kode).status, StatusPengaduan.DITOLAK)

    def test_tanggapan_dan_hak_akses(self):
        p = self.ctrl.buatPengaduan(self.pengadu, self.data)
        self.ctrl.tambahTanggapan(p.kode, "Segera ditangani", self.petugas)
        hasil = self.ctrl.cariPengaduan(p.kode)
        self.assertEqual([t.getIsi() for t in hasil.daftarTanggapan], ["Segera ditangani"])
        penanggungJawab = hasil.petugas
        if penanggungJawab is None:
            self.fail("Petugas penanggap pertama harus tercatat.")
        self.assertEqual(penanggungJawab.username, "budi")  # petugas penanggap pertama = yang menangani
        with self.assertRaises(AutentikasiError):
            self.ctrl.tambahTanggapan(p.kode, "hack", cast(Petugas, self.pengadu))
        with self.assertRaises(ValidasiError):
            self.ctrl.tambahTanggapan(p.kode, "  ", self.petugas)

    def test_petugas_pertama_tidak_tertimpa(self):
        lain = Petugas("Citra", "citra", buatHash("rahasia456"))
        p = self.ctrl.buatPengaduan(self.pengadu, self.data)
        self.ctrl.tambahTanggapan(p.kode, "Pertama", self.petugas)
        self.ctrl.tambahTanggapan(p.kode, "Kedua", lain)
        hasil = self.ctrl.cariPengaduan(p.kode)
        penanggungJawab = hasil.petugas
        if penanggungJawab is None:
            self.fail("Petugas penanggap pertama harus tercatat.")
        self.assertEqual(penanggungJawab.username, "budi")
        self.assertEqual(len(hasil.daftarTanggapan), 2)

    def test_login(self):
        self.assertTrue(self.petugas.login("budi", "rahasia123"))
        self.assertFalse(self.petugas.login("budi", "salah"))
        self.assertFalse(self.petugas.login("tidakada", "rahasia123"))
        self.assertNotIn("rahasia123", self.petugas.passwordHash)

    def test_model_petugas(self):
        p = self.pengadu.buatPengaduan(self.data)
        self.petugas.verifikasi(p)
        self.assertEqual(p.status, StatusPengaduan.DIPROSES)
        self.assertIs(p.petugas, self.petugas)
        self.petugas.ubahStatus(p, StatusPengaduan.SELESAI)
        self.assertEqual(p.status, StatusPengaduan.SELESAI)
        with self.assertRaises(StatusTidakValidError):
            self.petugas.verifikasi(p)

    def test_kode_unik_dan_kontak_opsional(self):
        a = self.ctrl.buatPengaduan(self.pengadu, self.data)
        b = self.ctrl.buatPengaduan(Pengadu("Tono", ""), self.data)
        self.assertNotEqual(a.kode, b.kode)
        self.assertEqual(Pengadu("Tono", "").kontak, "-")


if __name__ == "__main__":
    unittest.main()
