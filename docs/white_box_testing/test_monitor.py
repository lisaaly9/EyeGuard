"""Test white-box untuk core.monitor (bagian yang bisa diuji tanpa kamera nyata)."""
import time
from unittest.mock import MagicMock, patch
from core.monitor import Monitor, MAKS_PERINGATAN


def buat_monitor():
    m = Monitor()
    # hindari akses hardware
    m.kamera = MagicMock()
    m.kamera.buka.return_value = False
    m.kamera.ambil_frame.return_value = None
    return m


def test_data_kosong():
    m = buat_monitor()
    d = m._data_kosong()
    assert d["berjalan"] is False
    assert d["wajah"] is False
    assert d["kedip"] == 0
    assert d["fatigue"] == "Mengumpulkan data..."


def test_ambil_data_mengembalikan_salinan():
    m = buat_monitor()
    d1 = m.ambil_data()
    d1["berjalan"] = True
    d2 = m.ambil_data()
    assert d2["berjalan"] is False


def test_ambil_frame_none():
    m = buat_monitor()
    assert m.ambil_frame() is None


def test_ambil_peringatan_kosong():
    m = buat_monitor()
    assert m.ambil_peringatan() == []


def test_ubah_kunci():
    m = buat_monitor()
    awal = m.kunci.aktif
    hasil = m.ubah_kunci()
    assert hasil is (not awal)
    assert m.kunci.aktif is hasil


def test_mulai_gagal_kamera():
    m = buat_monitor()
    m.kamera.buka.return_value = False
    ok = m.mulai()
    assert ok is False
    peringatan = m.ambil_peringatan()
    assert any("Kamera" in p[1] for p in peringatan)


def test_mulai_sudah_berjalan():
    m = buat_monitor()
    m._jalan = True
    m.kamera.buka.return_value = True
    ok = m.mulai()
    assert ok is True
    m.kamera.buka.assert_not_called()
    m._jalan = False


def test_catat_throttle(monkeypatch):
    m = buat_monitor()
    base = 10000.0
    monkeypatch.setattr(time, "time", lambda: base)
    monkeypatch.setattr(time, "strftime", lambda fmt: "12:00")
    m._catat("pesan sama")
    m._catat("pesan sama")
    peringatan = m.ambil_peringatan()
    assert len(peringatan) == 1


def test_catat_setelah_10_detik(monkeypatch):
    m = buat_monitor()
    times = {"t": 11000.0}
    monkeypatch.setattr(time, "time", lambda: times["t"])
    monkeypatch.setattr(time, "strftime", lambda fmt: "12:00")
    m._catat("pesan")
    times["t"] = 11011.0
    m._catat("pesan")
    assert len(m.ambil_peringatan()) == 2


def test_catat_batas_maks(monkeypatch):
    m = buat_monitor()
    for i in range(MAKS_PERINGATAN + 5):
        monkeypatch.setattr(time, "time", lambda i=i: 12000.0 + i * 20)
        monkeypatch.setattr(time, "strftime", lambda fmt, i=i: f"12:{i:02d}")
        m._catat(f"pesan {i}")
    assert len(m.ambil_peringatan()) == MAKS_PERINGATAN


def test_tanpa_wajah_reset_state():
    m = buat_monitor()
    m._dekat_lalu = True
    m.analisis.frame_tertutup = 5
    m.kunci.mulai_dekat = 1.0
    m.fatigue.mulai_tertutup = 1.0
    with m._gembok:
        m._data["wajah"] = True
        m._data["terlalu_dekat"] = True
    m._tanpa_wajah()
    d = m.ambil_data()
    assert d["wajah"] is False
    assert d["terlalu_dekat"] is False
    assert d["sisa_kunci"] is None
    assert d["arah_pandang"] == "-"
    assert m._dekat_lalu is False


def test_dengan_wajah_minta_kalibrasi(monkeypatch):
    m = buat_monitor()
    m._minta_kalibrasi = True
    titik = [(0, 0)] * 500
    # mock komponen internal
    m.analisis = MagicMock()
    m.analisis.tertutup = False
    m.analisis.jumlah_kedip = 0
    m.analisis.ear = 0.3
    m.jarak = MagicMock()
    m.jarak.terlalu_dekat.return_value = False
    m.jarak.rasio = 1.0
    m.jarak.sudah_kalibrasi.return_value = True
    m.kunci = MagicMock()
    m.kunci.perbarui.return_value = False
    m.kunci.sisa = None
    m.kunci.aktif = False
    m.fatigue = MagicMock()
    m.fatigue.status = "Normal"
    m.fatigue.kedip_per_menit = 12.0
    monkeypatch.setattr("core.monitor.deteksi_arah", lambda *a: "Tengah")
    monkeypatch.setattr("core.monitor.cv2.circle", lambda *a, **k: None)
    frame = MagicMock()
    m._dengan_wajah(frame, titik)
    m.jarak.kalibrasi.assert_called_once_with(titik)
    assert m._minta_kalibrasi is False
    assert any("Kalibrasi" in p[1] for p in m.ambil_peringatan())


def test_simpan_sesi_durasi_pendek(monkeypatch):
    m = buat_monitor()
    monkeypatch.setattr(time, "time", lambda: m.waktu_mulai + 2)
    with patch("core.monitor.database.simpan_sesi") as mock_simpan:
        m._simpan_sesi()
        mock_simpan.assert_not_called()


def test_mulai_gagal_kamera_sibuk_tidak_kirim_frame():
    m = buat_monitor()
    m.kamera.buka.return_value = True
    m.kamera.ambil_frame.return_value = None
    assert m.mulai(pengguna_id=7) is False
    m.kamera.tutup.assert_called_once()
