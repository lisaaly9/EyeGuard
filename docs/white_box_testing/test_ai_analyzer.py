"""Test white-box untuk core.ai_analyzer."""
from core import ai_analyzer


def test_hitung_skor_kosong():
    skor, label = ai_analyzer.hitung_skor({}, [])
    assert skor == 0
    assert label == "Belum ada data"


def test_hitung_skor_normal():
    ringkasan = {"rata_kedip": 15.0, "total_dekat": 0}
    riwayat = [{"kali_terlalu_dekat": 0, "status_fatigue": "Normal"}]
    skor, label = ai_analyzer.hitung_skor(ringkasan, riwayat)
    assert skor == 100
    assert label == "Sangat Baik"


def test_analisis_riwayat_offline_lokal(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setattr(ai_analyzer, "GEMINI_API_KEY", "")
    ringkasan = {"jumlah_sesi": 1, "rata_kedip": 6.0, "total_dekat": 2}
    riwayat = [{"kali_terlalu_dekat": 2, "status_fatigue": "Lelah"}]
    sumber, hasil = ai_analyzer.analisis_riwayat(ringkasan, riwayat)
    assert sumber == "Analisis Lokal"
    assert "Skor Kebiasaan Layar" in hasil
