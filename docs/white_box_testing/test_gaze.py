"""Test white-box untuk core.gaze."""
from unittest.mock import patch

from core.gaze import deteksi_arah, _rasio, BATAS_BAWAH, BATAS_ATAS, IRIS_KANAN_TENGAH, IRIS_KIRI_TENGAH
from core.face_detector import MATA_KIRI, MATA_KANAN


def buat_titik_gaze(x_iris_kiri, x_iris_kanan):
    """Buat titik dengan mata kiri/kanan pada x 0-100, iris di posisi tertentu."""
    titik = [(0, 0)] * 500
    # MATA_KIRI = [362, 385, 387, 263, 373, 380], mata[0]=362, mata[3]=263
    titik[MATA_KIRI[0]] = (0, 0)
    titik[MATA_KIRI[3]] = (100, 0)
    titik[IRIS_KIRI_TENGAH] = (x_iris_kiri, 0)
    # MATA_KANAN = [33, 160, 158, 133, 153, 144], mata[0]=33, mata[3]=133
    titik[MATA_KANAN[0]] = (0, 0)
    titik[MATA_KANAN[3]] = (100, 0)
    titik[IRIS_KANAN_TENGAH] = (x_iris_kanan, 0)
    return titik


def test_rasio_normal():
    titik = buat_titik_gaze(50, 50)
    r = _rasio(titik, MATA_KIRI, IRIS_KIRI_TENGAH)
    assert abs(r - 0.5) < 1e-9


def test_rasio_lebar_nol():
    titik = [(0, 0)] * 500
    titik[MATA_KIRI[0]] = (50, 0)
    titik[MATA_KIRI[3]] = (50, 0)  # lebar 0
    titik[IRIS_KIRI_TENGAH] = (50, 0)
    r = _rasio(titik, MATA_KIRI, IRIS_KIRI_TENGAH)
    assert r == 0.5


def test_arah_tengah():
    # iris di tengah -> rasio 0.5, r_kanan = 1-0.5 = 0.5, rata2 0.5
    titik = buat_titik_gaze(50, 50)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Tengah"


def test_arah_kiri():
    # iris kiri dekat sisi kiri: r_kiri kecil, r_kanan = 1 - r_kanan_raw
    # untuk "Kiri", rasio gabungan < BATAS_BAWAH (0.42)
    # set iris_kiri=20 -> r_kiri=0.2; iris_kanan=80 -> r_kanan_raw=0.8, r_kanan=0.2; avg=0.2
    titik = buat_titik_gaze(20, 80)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Kiri"


def test_arah_kanan():
    # iris kanan -> avg > BATAS_ATAS (0.58)
    # iris_kiri=80 -> r_kiri=0.8; iris_kanan=20 -> r_kanan_raw=0.2, r_kanan=0.8; avg=0.8
    titik = buat_titik_gaze(80, 20)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Kanan"


def test_arah_batas_bawah_tepat():
    # Tepat di BATAS_BAWAH: kondisi implementasi adalah rasio < BATAS_BAWAH.
    # r_kiri=0.42, r_kanan_raw=0.58, r_kanan=0.42, avg=0.42 -> tidak < 0.42.
    titik = buat_titik_gaze(42, 58)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Tengah"


def test_arah_batas_atas_di_bawah():
    # Di bawah BATAS_ATAS: avg 0.57, kondisi rasio > 0.58 False -> Tengah.
    titik = buat_titik_gaze(57, 43)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Tengah"


def test_arah_batas_atas_tepat():
    # Mock _rasio agar rasio gabungan benar-benar sama dengan BATAS_ATAS (0.58).
    # Dipilih nilai yang menghasilkan float exact: r_kiri=0.5, r_kanan_raw=0.34,
    # r_kanan=1-0.34=0.66, avg=(0.5+0.66)/2=0.58.
    titik = [(0, 0)] * 500
    with patch("core.gaze._rasio", side_effect=[0.5, 0.34]) as mock_rasio:
        hasil = deteksi_arah(titik, MATA_KIRI, MATA_KANAN)
    rasio = (0.5 + (1 - 0.34)) / 2
    assert rasio == BATAS_ATAS
    assert mock_rasio.call_count == 2
    assert hasil == "Tengah"


def test_arah_batas_atas_di_atas():
    # Di atas BATAS_ATAS: avg 0.6 > 0.58 -> Kanan.
    titik = buat_titik_gaze(60, 40)
    assert deteksi_arah(titik, MATA_KIRI, MATA_KANAN) == "Kanan"
