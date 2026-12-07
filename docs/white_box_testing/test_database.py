"""Test white-box untuk data.database."""
import os
import sqlite3
import time
import pytest
import config
from data import database


@pytest.fixture
def db_tmp(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test_eyeguard.db")
    monkeypatch.setattr(database, "PATH_DB", db_path)
    database.buat_tabel()
    # simpan nilai config asli
    asli = {k: getattr(config, k) for k in database.BATAS}
    yield db_path
    # restore config
    for k, v in asli.items():
        setattr(config, k, v)


def test_buat_tabel_membuat_file(db_tmp):
    assert os.path.exists(db_tmp)
    with sqlite3.connect(db_tmp) as k:
        tabel = {r[0] for r in k.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"tbl_threshold", "tbl_monitoring", "tbl_peringatan", "tbl_pengguna", "tbl_pembayaran"} <= tabel


def test_validasi_threshold_valid(db_tmp):
    ok, pesan = database.validasi_threshold({"AMBANG_EAR": 0.25})
    assert ok is True
    assert pesan == ""


def test_validasi_threshold_tidak_angka(db_tmp):
    ok, pesan = database.validasi_threshold({"AMBANG_EAR": "abc"})
    assert ok is False
    assert "angka" in pesan


def test_validasi_threshold_di_luar_batas(db_tmp):
    ok, pesan = database.validasi_threshold({"AMBANG_EAR": 0.9})
    assert ok is False
    assert "antara" in pesan


def test_simpan_dan_ambil_threshold(db_tmp):
    ok, pesan = database.simpan_threshold({"AMBANG_EAR": 0.25, "RASIO_TERLALU_DEKAT": 1.5})
    assert ok is True
    nilai = database.ambil_threshold()
    assert nilai["AMBANG_EAR"] == 0.25
    assert nilai["RASIO_TERLALU_DEKAT"] == 1.5
    assert config.AMBANG_EAR == 0.25


def test_simpan_threshold_tidak_valid(db_tmp):
    nilai_awal = config.AMBANG_EAR
    ok, pesan = database.simpan_threshold({"AMBANG_EAR": 99})
    assert ok is False
    assert "antara" in pesan.lower()
    assert config.AMBANG_EAR == nilai_awal


def test_reset_threshold(db_tmp):
    database.simpan_threshold({"AMBANG_EAR": 0.30})
    database.reset_threshold()
    assert config.AMBANG_EAR == database.DEFAULT["AMBANG_EAR"]
    nilai = database.ambil_threshold()
    assert nilai["AMBANG_EAR"] == database.DEFAULT["AMBANG_EAR"]


def test_muat_ke_config(db_tmp):
    database.simpan_threshold({"AMBANG_EAR": 0.28})
    config.AMBANG_EAR = 0.21
    database.muat_ke_config()
    assert config.AMBANG_EAR == 0.28


def test_simpan_dan_ambil_sesi(db_tmp):
    ringkasan = {
        "waktu_mulai": "2026-01-01 10:00:00",
        "durasi_detik": 120,
        "total_kedip": 30,
        "kedip_per_menit": 15.0,
        "kali_terlalu_dekat": 2,
        "kali_dikunci": 1,
        "status_fatigue": "Normal",
    }
    peringatan = [("10:01:00", "Terlalu dekat"), ("10:02:00", "Lelah")]
    id_sesi = database.simpan_sesi(ringkasan, peringatan)
    assert isinstance(id_sesi, int)
    riwayat = database.ambil_riwayat(10)
    assert len(riwayat) == 1
    assert riwayat[0]["total_kedip"] == 30
    p = database.ambil_peringatan(id_sesi)
    assert len(p) == 2
    assert p[0]["pesan"] == "Terlalu dekat"


def test_ringkasan_total_kosong(db_tmp):
    r = database.ringkasan_total()
    assert r["jumlah_sesi"] == 0
    assert r["total_durasi"] == 0


def test_ringkasan_total_terisi(db_tmp):
    for i in range(2):
        database.simpan_sesi({
            "waktu_mulai": "2026-01-01 10:00:00",
            "durasi_detik": 60,
            "total_kedip": 10,
            "kedip_per_menit": 10.0,
            "kali_terlalu_dekat": 1,
            "kali_dikunci": 0,
            "status_fatigue": "Normal",
        }, [])
    r = database.ringkasan_total()
    assert r["jumlah_sesi"] == 2
    assert r["total_durasi"] == 120
    assert r["total_dekat"] == 2


# --- akun ---
def test_validasi_registrasi_nama_pendek(db_tmp):
    ok, pesan = database.validasi_registrasi("ab", "a@b.com", "123456")
    assert ok is False


def test_validasi_registrasi_email_tidak_valid(db_tmp):
    ok, pesan = database.validasi_registrasi("Nama", "bukan-email", "123456")
    assert ok is False


def test_validasi_registrasi_password_pendek(db_tmp):
    ok, pesan = database.validasi_registrasi("Nama", "a@b.com", "123")
    assert ok is False


def test_daftar_dan_login(db_tmp):
    ok, pesan, uid = database.daftar_pengguna("User Satu", "user@test.com", "rahasia1")
    assert ok is True
    assert isinstance(uid, int)
    ok2, _, pengguna = database.login_pengguna("user@test.com", "rahasia1")
    assert ok2 is True
    assert pengguna["email"] == "user@test.com"


def test_daftar_email_duplikat(db_tmp):
    database.daftar_pengguna("User Satu", "user@test.com", "rahasia1")
    ok, pesan, _ = database.daftar_pengguna("User Dua", "user@test.com", "rahasia2")
    assert ok is False
    assert "terdaftar" in pesan


def test_login_gagal(db_tmp):
    database.daftar_pengguna("User Satu", "user@test.com", "rahasia1")
    ok, pesan, pengguna = database.login_pengguna("user@test.com", "salah")
    assert ok is False
    assert pengguna is None


# --- premium ---
def test_info_premium_default(db_tmp):
    ok, _, uid = database.daftar_pengguna("User", "u@t.com", "123456")
    info = database.info_premium(uid)
    assert info["premium_aktif"] is False
    assert info["sesi_terpakai"] == 0
    assert info["sisa_gratis"] == database.KUOTA_SESI_GRATIS


def test_boleh_monitoring_dan_pakai_sesi(db_tmp):
    ok, _, uid = database.daftar_pengguna("User", "u@t.com", "123456")
    for _ in range(database.KUOTA_SESI_GRATIS):
        assert database.boleh_monitoring(uid) is True
        database.pakai_sesi(uid)
    assert database.boleh_monitoring(uid) is False
    info = database.info_premium(uid)
    assert info["sisa_gratis"] == 0


def test_info_premium_pengguna_tidak_ada(db_tmp):
    info = database.info_premium(99999)
    assert info["premium_aktif"] is False
    assert info["sisa_gratis"] == database.KUOTA_SESI_GRATIS


def test_transaksi_pending_dan_tandai_berhasil(db_tmp):
    ok, _, uid = database.daftar_pengguna("User", "u@t.com", "123456")
    paket = database.buat_transaksi_pending(uid, "bulanan", "order-123")
    assert paket is not None
    trx = database.ambil_transaksi("order-123")
    assert trx["status"] == "pending"
    database.tandai_pembayaran("order-123", "berhasil", "qris")
    trx2 = database.ambil_transaksi("order-123")
    assert trx2["status"] == "berhasil"
    assert trx2["metode"] == "qris"
    info = database.info_premium(uid)
    assert info["premium_aktif"] is True
    daftar = database.ambil_pembayaran(uid)
    assert len(daftar) == 1


def test_transaksi_paket_tidak_dikenal(db_tmp):
    ok, _, uid = database.daftar_pengguna("User", "u@t.com", "123456")
    paket = database.buat_transaksi_pending(uid, "tidak_ada", "order-x")
    assert paket is None


def test_daftar_paket(db_tmp):
    paket = database.daftar_paket()
    assert len(paket) >= 1
    assert all("kode" in p and "harga" in p for p in paket)


def test_riwayat_terpisah_per_pengguna(db_tmp):
    _, _, uid1 = database.daftar_pengguna("User Satu", "u1@test.com", "123456")
    _, _, uid2 = database.daftar_pengguna("User Dua", "u2@test.com", "123456")
    ringkasan = {
        "waktu_mulai": "2026-01-01 10:00:00",
        "durasi_detik": 90,
        "total_kedip": 15,
        "kedip_per_menit": 10.0,
        "kali_terlalu_dekat": 1,
        "kali_dikunci": 0,
        "status_fatigue": "Normal",
    }
    database.simpan_sesi(ringkasan, [], pengguna_id=uid1)
    assert len(database.ambil_riwayat(10, pengguna_id=uid1)) == 1
    assert len(database.ambil_riwayat(10, pengguna_id=uid2)) == 0


def test_premium_kedaluwarsa_otomatis_nonaktif(db_tmp):
    _, _, uid = database.daftar_pengguna("User Exp", "exp@test.com", "123456")
    database.buat_transaksi_pending(uid, "mingguan", "order-exp")
    database.tandai_pembayaran("order-exp", "berhasil", "qris")
    assert database.info_premium(uid)["premium_aktif"] is True
    with sqlite3.connect(db_tmp) as k:
        k.execute(
            "UPDATE tbl_pengguna SET premium_sampai = '2020-01-01 00:00:00' WHERE id = ?",
            (uid,),
        )
    assert database.info_premium(uid)["premium_aktif"] is False


def test_simpan_dan_ambil_kalibrasi_per_akun(db_tmp):
    _, _, uid1 = database.daftar_pengguna("User A", "a@test.com", "123456")
    _, _, uid2 = database.daftar_pengguna("User B", "b@test.com", "123456")
    database.simpan_kalibrasi(uid1, 145.5)
    assert database.ambil_kalibrasi(uid1) == 145.5
    assert database.ambil_kalibrasi(uid2) is None
