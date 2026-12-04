"""Test white-box untuk core.fatigue."""
import time
import config
from core.fatigue import FatigueDetector


def test_awal_mengumpulkan_data():
    f = FatigueDetector()
    assert f.status == "Mengumpulkan data..."
    assert f.kedip_per_menit == 0.0


def test_mengantuk_saat_tertutup_lama(monkeypatch):
    f = FatigueDetector()
    base = 1000.0
    monkeypatch.setattr(time, "time", lambda: base)
    f.mulai = base
    f.perbarui(tertutup=False, jumlah_kedip=0)
    # mata tertutup, mulai_tertutup diset
    monkeypatch.setattr(time, "time", lambda: base + 0.5)
    f.perbarui(tertutup=True, jumlah_kedip=0)
    # setelah lebih dari DURASI_MENGANTUK
    monkeypatch.setattr(time, "time", lambda: base + 0.5 + config.DURASI_MENGANTUK + 0.1)
    f.perbarui(tertutup=True, jumlah_kedip=0)
    assert f.status == "Mengantuk"


def test_reset_menghapus_mulai_tertutup():
    f = FatigueDetector()
    f.mulai_tertutup = 123.0
    f.reset()
    assert f.mulai_tertutup is None


def test_status_normal_setelah_periode_data(monkeypatch):
    f = FatigueDetector()
    base = 2000.0
    monkeypatch.setattr(time, "time", lambda: base)
    f.mulai = base
    # simulasi kedipan cukup: tambahkan kedipan secara bertahap
    # setelah DURASI_DATA_FATIGUE, dengan kedip >= KEDIP_MIN_PER_MENIT
    jumlah = 0
    for i in range(1, 40):
        t = base + i
        monkeypatch.setattr(time, "time", lambda t=t: t)
        if i % 3 == 0:
            jumlah += 1
        f.perbarui(tertutup=False, jumlah_kedip=jumlah)
    # pada t=base+39, lama_data >= 30, kedip_per_menit harus cukup tinggi
    assert f.status == "Normal"


def test_status_lelah_kedip_rendah(monkeypatch):
    f = FatigueDetector()
    base = 3000.0
    monkeypatch.setattr(time, "time", lambda: base)
    f.mulai = base
    # lewati periode pengumpulan data tanpa kedipan
    monkeypatch.setattr(time, "time", lambda: base + config.DURASI_DATA_FATIGUE + 1)
    f.perbarui(tertutup=False, jumlah_kedip=0)
    assert f.status == "Lelah"


def test_kedipan_dihitung_dalam_jendela(monkeypatch):
    f = FatigueDetector()
    base = 4000.0
    monkeypatch.setattr(time, "time", lambda: base)
    f.mulai = base
    # tambah kedipan di awal
    monkeypatch.setattr(time, "time", lambda: base + 1)
    f.perbarui(tertutup=False, jumlah_kedip=1)
    assert len(f.waktu_kedip) == 1
    # maju melebihi JENDELA_KEDIP, kedipan lama harus dibuang
    monkeypatch.setattr(time, "time", lambda: base + config.JENDELA_KEDIP + 5)
    f.perbarui(tertutup=False, jumlah_kedip=1)
    assert len(f.waktu_kedip) == 0
