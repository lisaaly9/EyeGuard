import os
import secrets
import smtplib
import time
from email.message import EmailMessage

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MASA_BERLAKU_DETIK = 300  # 5 menit
_penyimpanan = {}


# ambil akun gmail pengirim dari .env
def _kredensial():
    email = os.environ.get("SMTP_EMAIL", "").strip()
    password = os.environ.get("SMTP_PASSWORD", "").replace(" ", "").strip()
    return email, password


def tersedia():
    email, password = _kredensial()
    return bool(email and password)


# buat & kirim kode OTP 6 digit ke email user via Gmail SMTP
def kirim_otp(email_tujuan, nama=""):
    pengirim, sandi = _kredensial()
    if not pengirim or not sandi:
        return False, "Konfigurasi SMTP_EMAIL / SMTP_PASSWORD di file .env belum diisi."

    tujuan = email_tujuan.strip().lower()
    kode = f"{secrets.randbelow(900000) + 100000}"
    _penyimpanan[tujuan] = {
        "kode": kode,
        "kadaluarsa": time.time() + MASA_BERLAKU_DETIK,
    }

    sapaan = nama.strip() or "Pengguna"
    msg = EmailMessage()
    msg["Subject"] = f"Kode Verifikasi EyeGuard: {kode}"
    msg["From"] = f"EyeGuard <{pengirim}>"
    msg["To"] = tujuan
    msg.set_content(
        f"Halo {sapaan},\n\n"
        f"Kode verifikasi (OTP) pendaftaran akun EyeGuard kamu adalah:\n\n"
        f"    {kode}\n\n"
        f"Kode ini berlaku selama 5 menit. Jangan bagikan kode ini kepada siapa pun.\n\n"
        f"Salam,\nTim EyeGuard"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(pengirim, sandi)
            server.send_message(msg)
        return True, f"Kode OTP sudah dikirim ke {tujuan}. Cek inbox atau folder Spam."
    except smtplib.SMTPAuthenticationError:
        _penyimpanan.pop(tujuan, None)
        return False, "Login Gmail SMTP gagal. Periksa SMTP_EMAIL dan App Password 16 huruf di .env."
    except Exception:
        _penyimpanan.pop(tujuan, None)
        return False, "Gagal mengirim email OTP. Periksa koneksi internetmu lalu coba lagi."


# cek kecocokan & masa berlaku kode OTP
def verifikasi_otp(email_tujuan, kode_input):
    tujuan = email_tujuan.strip().lower()
    data = _penyimpanan.get(tujuan)
    if not data:
        return False, "Kode OTP belum dikirim atau sudah kedaluwarsa. Kirim ulang OTP."
    if time.time() > data["kadaluarsa"]:
        _penyimpanan.pop(tujuan, None)
        return False, "Kode OTP sudah kedaluwarsa (lebih dari 5 menit). Kirim ulang OTP."
    if kode_input.strip() != data["kode"]:
        return False, "Kode OTP salah. Periksa kembali kode 6 digit di emailmu."
    _penyimpanan.pop(tujuan, None)
    return True, "Kode OTP terverifikasi."


def reset_otp(email_tujuan):
    _penyimpanan.pop(email_tujuan.strip().lower(), None)
