"""Bantuan lokasi: format koordinat & ubah koordinat jadi alamat (pakai internet, opsional)."""
import json
import urllib.parse
import urllib.request


def formatKoordinat(lat: float, lon: float) -> str:
    return f"{lat:.6f}, {lon:.6f}"


def linkPeta(lat: float, lon: float) -> str:
    return f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}"


def cariAlamat(lat: float, lon: float, timeout: float = 6) -> str:
    """Reverse geocoding lewat OpenStreetMap Nominatim. Mengembalikan "" bila gagal / offline."""
    url = "https://nominatim.openstreetmap.org/reverse?" + urllib.parse.urlencode(
        {"format": "jsonv2", "lat": lat, "lon": lon, "zoom": 18, "accept-language": "id"})
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "LaporPack/1.0 (aplikasi pengaduan)"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r).get("display_name", "") or ""
    except Exception:
        return ""


def teksLokasi(alamat: str, lat: float, lon: float) -> str:
    """Teks yang dimasukkan ke kolom Lokasi Kejadian."""
    koordinat = formatKoordinat(lat, lon)
    return f"{alamat} ({koordinat})" if alamat else f"Koordinat {koordinat} - {linkPeta(lat, lon)}"
