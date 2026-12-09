"""Test white-box untuk core.eye_analyzer."""
import math
import config
from core.eye_analyzer import EyeAnalyzer, hitung_ear
from core.face_detector import MATA_KIRI, MATA_KANAN


def buat_titik(ear_target=0.3):
    """Buat daftar titik dummy 468 elemen. Indeks mata diisi agar EAR ~ ear_target.
    EAR = (dist(p2,p6)+dist(p3,p5)) / (2*dist(p1,p4))
    Lebar horizontal = 100, sehingga tinggi vertikal tiap pasang = ear_target * 100.
    """
    titik = [(0, 0)] * 500
    tinggi = ear_target * 100.0  # dist(p2,p6) = dist(p3,p5) = tinggi
    # mata kiri: [362, 385, 387, 263, 373, 380] -> p1,p2,p3,p4,p5,p6
    p1 = (0.0, 0.0)
    p2 = (10.0, 0.0)
    p3 = (90.0, 0.0)
    p4 = (100.0, 0.0)
    p5 = (90.0, tinggi)
    p6 = (10.0, tinggi)
    for idx, val in zip(MATA_KIRI, [p1, p2, p3, p4, p5, p6]):
        titik[idx] = val
    for idx, val in zip(MATA_KANAN, [p1, p2, p3, p4, p5, p6]):
        titik[idx] = val
    return titik


def test_hitung_ear_normal():
    titik = buat_titik(0.3)
    ear = hitung_ear(titik, MATA_KIRI)
    assert math.isclose(ear, 0.3, rel_tol=1e-6)


def test_hitung_ear_tertutup():
    titik = buat_titik(0.0)
    ear = hitung_ear(titik, MATA_KIRI)
    assert math.isclose(ear, 0.0, abs_tol=1e-9)


def test_analisis_mata_terbuka():
    ea = EyeAnalyzer()
    titik = buat_titik(0.3)
    ea.analisis(titik, MATA_KIRI, MATA_KANAN)
    assert ea.tertutup is False
    assert math.isclose(ea.ear, 0.3, rel_tol=1e-6)
    assert ea.jumlah_kedip == 0
    assert ea.frame_tertutup == 0


def test_analisis_mata_tertutup():
    ea = EyeAnalyzer()
    titik = buat_titik(0.1)  # di bawah AMBANG_EAR default 0.21
    ea.analisis(titik, MATA_KIRI, MATA_KANAN)
    assert ea.tertutup is True
    assert ea.frame_tertutup == 1


def test_kedip_terhitung_saat_buka():
    ea = EyeAnalyzer()
    # Gunakan EAR 0.20 (tertutup) dan 0.30 (terbuka) agar delta <= 0.18
    # sehingga smoothing tidak mengubah hasil dan urutan mudah diverifikasi.
    tertutup = buat_titik(0.15)
    terbuka = buat_titik(0.30)

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)  # inisialisasi ear_lalu
    for _ in range(config.FRAME_MIN_KEDIP):
        ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)
    assert ea.tertutup is True
    assert ea.frame_tertutup == config.FRAME_MIN_KEDIP
    assert ea.jumlah_kedip == 0

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)  # transisi tertutup -> terbuka
    assert ea.tertutup is False
    assert ea.jumlah_kedip == 1
    assert ea.frame_tertutup == 0


def test_kedip_tidak_terhitung_terlalu_pendek():
    ea = EyeAnalyzer()
    # Delta EAR kecil (0.10) agar smoothing tidak membuat frame tertutup ekstra.
    tertutup = buat_titik(0.15)
    terbuka = buat_titik(0.30)

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)  # inisialisasi ear_lalu
    ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)  # 1 frame tertutup
    assert ea.frame_tertutup == 1

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)  # langsung terbuka
    assert ea.tertutup is False
    assert ea.jumlah_kedip == 0
    assert ea.frame_tertutup == 0


def test_kedip_tidak_terhitung_terlalu_panjang():
    ea = EyeAnalyzer()
    tertutup = buat_titik(0.15)
    terbuka = buat_titik(0.30)

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)  # inisialisasi ear_lalu
    for _ in range(config.FRAME_MAX_KEDIP + 1):
        ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)
    assert ea.frame_tertutup == config.FRAME_MAX_KEDIP + 1

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)
    assert ea.tertutup is False
    assert ea.jumlah_kedip == 0
    assert ea.frame_tertutup == 0


def test_reset_frame():
    ea = EyeAnalyzer()
    tertutup = buat_titik(0.1)
    ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)
    ea.reset_frame()
    assert ea.frame_tertutup == 0
    assert ea._ear_lalu is None


def test_smoothing_lompatan_ear():
    ea = EyeAnalyzer()
    terbuka = buat_titik(0.3)
    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)
    ear_pertama = ea.ear
    assert math.isclose(ear_pertama, 0.3, rel_tol=1e-6)

    # Lompatan besar ke 0.0 (delta 0.3 > 0.18) harus dihaluskan.
    tertutup = buat_titik(0.0)
    ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)
    # ear_baru = (0.0 + 0.3) / 2 = 0.15, ear_min = min(0.0, 0.15) = 0.0
    # Implementasi menyimpan ear_baru yang sudah dihaluskan.
    assert math.isclose(ea.ear, 0.15, rel_tol=1e-6)
    assert ea.tertutup is True


def test_smoothing_dapat_memperpanjang_frame_tertutup():
    """Temuan perilaku: saat transisi dari tertutup ke terbuka, lompatan EAR > 0.18
    dihaluskan. Nilai ear_min hasil smoothing bisa masih di bawah AMBANG_EAR,
    sehingga mata masih dianggap tertutup satu frame tambahan."""
    ea = EyeAnalyzer()
    tertutup = buat_titik(0.05)
    terbuka = buat_titik(0.27)

    ea.analisis(tertutup, MATA_KIRI, MATA_KANAN)  # frame 1: tertutup, _ear_lalu=0.05
    assert ea.tertutup is True
    assert ea.frame_tertutup == 1

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)   # delta 0.22>0.18, smoothing aktif
    # ear_baru=(0.27+0.05)/2=0.16, ear_min=min(0.27,0.16)=0.16 -> masih < 0.17
    assert ea.tertutup is True
    assert ea.frame_tertutup == 2
    assert ea.jumlah_kedip == 0

    ea.analisis(terbuka, MATA_KIRI, MATA_KANAN)   # delta 0.10<=0.18, tidak smoothing
    assert ea.tertutup is False
    assert ea.jumlah_kedip == 1
    assert ea.frame_tertutup == 0
