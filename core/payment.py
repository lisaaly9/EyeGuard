import base64
import os
import webbrowser
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MODE = os.environ.get("MIDTRANS_MODE", "sandbox")  # "sandbox" atau "production"
SERVER_KEY = os.environ.get("MIDTRANS_SERVER_KEY", "")

_DOMAIN = "app.sandbox.midtrans.com" if MODE == "sandbox" else "app.midtrans.com"
_DOMAIN_API = "api.sandbox.midtrans.com" if MODE == "sandbox" else "api.midtrans.com"
BASE_SNAP = f"https://{_DOMAIN}/snap/v1/transactions"
BASE_STATUS = "https://" + _DOMAIN_API + "/v2/{order_id}/status"


def tersedia():
    return bool(SERVER_KEY)


def _header():
    token = base64.b64encode(f"{SERVER_KEY}:".encode()).decode()
    return {"Authorization": f"Basic {token}", "Content-Type": "application/json", "Accept": "application/json"}


# buat transaksi baru ke Midtrans Snap
def buat_transaksi(order_id, harga, nama, email):
    """Mengembalikan (berhasil, redirect_url_atau_pesan_error)."""
    if not SERVER_KEY:
        return False, "Server key Midtrans belum diatur. Lihat README bagian Pembayaran."
    body = {
        "transaction_details": {"order_id": order_id, "gross_amount": int(harga)},
        "customer_details": {"first_name": nama or "Pengguna", "email": email or "pengguna@eyeguard.local"},
        "credit_card": {"secure": True},
    }
    try:
        r = requests.post(BASE_SNAP, json=body, headers=_header(), timeout=10)
    except requests.RequestException as e:
        return False, f"Tidak dapat terhubung ke Midtrans. Cek koneksi internet. ({e})"
    if r.status_code != 201:
        return False, f"Midtrans menolak permintaan ({r.status_code}). Cek Server Key di .env."
    return True, r.json()["redirect_url"]


# cek status pembayaran ke server Midtrans
def cek_status(order_id):
    """Mengembalikan (status_transaksi, metode_pembayaran). status None kalau gagal menghubungi."""
    if not SERVER_KEY:
        return None, None
    try:
        r = requests.get(BASE_STATUS.format(order_id=order_id), headers=_header(), timeout=10)
    except requests.RequestException:
        return None, None
    if r.status_code not in (200, 201):
        return None, None
    data = r.json()
    return data.get("transaction_status"), data.get("payment_type")


def buka_browser(url):
    webbrowser.open(url)