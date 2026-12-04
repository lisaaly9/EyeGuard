"""Test white-box untuk core.distance."""
import math
import config
from core.distance import DistanceEstimator


def buat_titik_dengan_lebar(lebar):
    """Buat titik dummy dimana jarak TITIK_WAJAH_KIRI(234)-KANAN(454) = lebar."""
    titik = [(0, 0)] * 500
    titik[config.TITIK_WAJAH_KIRI] = (0, 0)
    titik[config.TITIK_WAJAH_KANAN] = (lebar, 0)
    return titik


def test_hitung_lebar():
    d = DistanceEstimator()
    titik = buat_titik_dengan_lebar(100)
    assert math.isclose(d.hitung_lebar(titik), 100.0)


def test_belum_kalibrasi():
    d = DistanceEstimator()
    assert d.sudah_kalibrasi() is False
    assert d.terlalu_dekat() is False


def test_kalibrasi_dan_analisis_normal():
    d = DistanceEstimator()
    patokan = buat_titik_dengan_lebar(100)
    d.kalibrasi(patokan)
    assert d.sudah_kalibrasi() is True
    d.analisis(buat_titik_dengan_lebar(100))
    assert math.isclose(d.rasio, 1.0)
    assert d.terlalu_dekat() is False


def test_terlalu_dekat():
    d = DistanceEstimator()
    d.kalibrasi(buat_titik_dengan_lebar(100))
    # rasio 1.25 = tepat batas -> terlalu dekat (>=)
    d.analisis(buat_titik_dengan_lebar(125))
    assert math.isclose(d.rasio, 1.25)
    assert d.terlalu_dekat() is True


def test_lebih_dari_batas():
    d = DistanceEstimator()
    d.kalibrasi(buat_titik_dengan_lebar(100))
    d.analisis(buat_titik_dengan_lebar(130))
    assert d.terlalu_dekat() is True


def test_di_bawah_batas():
    d = DistanceEstimator()
    d.kalibrasi(buat_titik_dengan_lebar(100))
    d.analisis(buat_titik_dengan_lebar(124))
    assert d.terlalu_dekat() is False


def test_analisis_tanpa_kalibrasi_tidak_set_rasio():
    d = DistanceEstimator()
    d.analisis(buat_titik_dengan_lebar(150))
    assert d.lebar_sekarang == 150
    assert d.rasio == 0.0
    assert d.terlalu_dekat() is False
