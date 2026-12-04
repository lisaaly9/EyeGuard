"""Test white-box untuk core.payment."""
from unittest.mock import patch, MagicMock
import core.payment as payment


def test_tersedia_false(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "")
    assert payment.tersedia() is False


def test_tersedia_true(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "abc")
    assert payment.tersedia() is True


def test_buat_transaksi_tanpa_key(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "")
    ok, pesan = payment.buat_transaksi("o1", 1000, "A", "a@b.com")
    assert ok is False
    assert "Server key" in pesan


def test_buat_transaksi_berhasil(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    resp = MagicMock()
    resp.status_code = 201
    resp.json.return_value = {"redirect_url": "https://pay.test/redirect"}
    with patch("core.payment.requests.post", return_value=resp) as mock_post:
        ok, url = payment.buat_transaksi("o1", 15000, "Nama", "a@b.com")
    assert ok is True
    assert url == "https://pay.test/redirect"
    mock_post.assert_called_once()


def test_buat_transaksi_ditolak(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    resp = MagicMock()
    resp.status_code = 401
    with patch("core.payment.requests.post", return_value=resp):
        ok, pesan = payment.buat_transaksi("o1", 15000, "Nama", "a@b.com")
    assert ok is False
    assert "401" in pesan


def test_buat_transaksi_exception(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    import requests
    with patch("core.payment.requests.post", side_effect=requests.RequestException("timeout")):
        ok, pesan = payment.buat_transaksi("o1", 15000, "Nama", "a@b.com")
    assert ok is False
    assert "Tidak dapat terhubung ke Midtrans" in pesan


def test_cek_status_tanpa_key(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "")
    status, metode = payment.cek_status("o1")
    assert status is None
    assert metode is None


def test_cek_status_berhasil(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    resp = MagicMock()
    resp.status_code = 200
    resp.json.return_value = {"transaction_status": "settlement", "payment_type": "qris"}
    with patch("core.payment.requests.get", return_value=resp):
        status, metode = payment.cek_status("o1")
    assert status == "settlement"
    assert metode == "qris"


def test_cek_status_gagal_koneksi(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    import requests
    with patch("core.payment.requests.get", side_effect=requests.RequestException("err")):
        status, metode = payment.cek_status("o1")
    assert status is None


def test_cek_status_kode_tidak_ok(monkeypatch):
    monkeypatch.setattr(payment, "SERVER_KEY", "key")
    resp = MagicMock()
    resp.status_code = 404
    with patch("core.payment.requests.get", return_value=resp):
        status, metode = payment.cek_status("o1")
    assert status is None


def test_buka_browser(monkeypatch):
    with patch("core.payment.webbrowser.open") as mock_open:
        payment.buka_browser("https://example.com")
        mock_open.assert_called_once_with("https://example.com")
