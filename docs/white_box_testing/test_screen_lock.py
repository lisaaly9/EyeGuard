"""Test white-box untuk core.screen_lock."""
import time
import config
from core.screen_lock import ScreenLocker


def test_awal():
    s = ScreenLocker()
    assert s.aktif is False
    assert s.mulai_dekat is None
    assert s.sisa is None


def test_ubah_aktif():
    s = ScreenLocker()
    s.ubah_aktif()
    assert s.aktif is True
    s.mulai_dekat = 1.0
    s.sisa = 5.0
    s.ubah_aktif()
    assert s.aktif is False
    assert s.mulai_dekat is None
    assert s.sisa is None


def test_tidak_dekat_reset():
    s = ScreenLocker()
    s.mulai_dekat = 100.0
    s.sisa = 3.0
    hasil = s.perbarui(terlalu_dekat=False)
    assert hasil is False
    assert s.mulai_dekat is None
    assert s.sisa is None


def test_dekat_tapi_tidak_aktif(monkeypatch):
    s = ScreenLocker()
    s.aktif = False
    base = 5000.0
    monkeypatch.setattr(time, "time", lambda: base)
    hasil = s.perbarui(terlalu_dekat=True)
    assert hasil is False
    assert s.mulai_dekat == base
    assert s.sisa == config.DURASI_KUNCI_DETIK


def test_dekat_aktif_belum_cukup_lama(monkeypatch):
    s = ScreenLocker()
    s.aktif = True
    base = 6000.0
    monkeypatch.setattr(time, "time", lambda: base)
    s.perbarui(True)
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_KUNCI_DETIK - 1)
    hasil = s.perbarui(True)
    assert hasil is False
    assert s.sisa is not None and s.sisa > 0


def test_dekat_aktif_kunci_terpanggil(monkeypatch):
    s = ScreenLocker()
    s.aktif = True
    panggilan = {"n": 0}
    monkeypatch.setattr(s, "kunci", lambda: panggilan.__setitem__("n", panggilan["n"] + 1))
    base = 7000.0
    monkeypatch.setattr(time, "time", lambda: base)
    s.perbarui(True)
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_KUNCI_DETIK)
    hasil = s.perbarui(True)
    assert hasil is True
    assert panggilan["n"] == 1
    assert s.mulai_dekat is None
    assert s.sisa is None


def test_jeda_setelah_kunci(monkeypatch):
    s = ScreenLocker()
    s.aktif = True
    panggilan = {"n": 0}
    monkeypatch.setattr(s, "kunci", lambda: panggilan.__setitem__("n", panggilan["n"] + 1))
    base = 8000.0
    monkeypatch.setattr(time, "time", lambda: base)
    s.perbarui(True)
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_KUNCI_DETIK)
    s.perbarui(True)  # kunci pertama
    # masih dalam jeda
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_KUNCI_DETIK + 1)
    s.perbarui(True)
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_KUNCI_DETIK + 5)
    hasil = s.perbarui(True)
    assert hasil is False
    assert panggilan["n"] == 1


def test_reset():
    s = ScreenLocker()
    s.mulai_dekat = 10.0
    s.sisa = 2.0
    s.reset()
    assert s.mulai_dekat is None
    assert s.sisa is None
