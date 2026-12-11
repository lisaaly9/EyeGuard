import hashlib
import hmac
import os
import re
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
import config

PATH_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eyeguard.db")
PATH_SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")

BATAS = {
    "AMBANG_EAR": (0.10, 0.35, "Ambang EAR"),
    "RASIO_TERLALU_DEKAT": (1.05, 2.0, "Rasio terlalu dekat"),
    "DURASI_KUNCI_DETIK": (5, 300, "Durasi sebelum kunci layar"),
    "KEDIP_MIN_PER_MENIT": (3, 20, "Kedip minimum per menit"),
    "DURASI_MENGANTUK": (0.5, 5.0, "Durasi mata tertutup (mengantuk)"),
}

DEFAULT = {nama: getattr(config, nama) for nama in BATAS}


# koneksi & inisialisasi database
@contextmanager
def _db():
    k = sqlite3.connect(PATH_DB)
    k.row_factory = sqlite3.Row
    try:
        yield k
        k.commit()
    finally:
        k.close()


def buat_tabel():
    with open(PATH_SCHEMA, "r", encoding="utf-8") as f:
        skema = f.read()
    with _db() as k:
        k.executescript(skema)
        for sql in (
            "ALTER TABLE tbl_pengguna ADD COLUMN sesi_terpakai INTEGER NOT NULL DEFAULT 0",
            "ALTER TABLE tbl_pengguna ADD COLUMN premium_aktif INTEGER NOT NULL DEFAULT 0",
            "ALTER TABLE tbl_pengguna ADD COLUMN premium_sampai TEXT",
            "ALTER TABLE tbl_pengguna ADD COLUMN lebar_patokan REAL",
            "ALTER TABLE tbl_monitoring ADD COLUMN pengguna_id INTEGER",
            "ALTER TABLE tbl_pembayaran ADD COLUMN order_id TEXT",
        ):
            try:
                k.execute(sql)
            except sqlite3.OperationalError:
                pass


# --- threshold ---
# pengaturan threshold monitoring
def muat_ke_config():
    with _db() as k:
        for baris in k.execute("SELECT nama, nilai FROM tbl_threshold"):
            nama = baris["nama"]
            if nama in BATAS:
                setattr(config, nama, type(DEFAULT[nama])(baris["nilai"]))


def ambil_threshold():
    return {nama: getattr(config, nama) for nama in BATAS}


def validasi_threshold(nilai):
    for nama, v in nilai.items():
        if nama not in BATAS:
            continue
        minimum, maksimum, label = BATAS[nama]
        try:
            v = float(v)
        except (TypeError, ValueError):
            return False, f"{label} harus berupa angka."
        if not (minimum <= v <= maksimum):
            return False, f"{label} harus antara {minimum} dan {maksimum}."
    return True, ""


def simpan_threshold(nilai):
    ok, pesan = validasi_threshold(nilai)
    if not ok:
        return False, pesan
    with _db() as k:
        for nama, v in nilai.items():
            if nama not in BATAS:
                continue
            v = type(DEFAULT[nama])(float(v))
            k.execute("INSERT OR REPLACE INTO tbl_threshold (nama, nilai) VALUES (?, ?)", (nama, v))
            setattr(config, nama, v)
    return True, "Threshold berhasil disimpan."


def reset_threshold():
    with _db() as k:
        k.execute("DELETE FROM tbl_threshold")
    for nama, v in DEFAULT.items():
        setattr(config, nama, v)


# kalibrasi jarak per akun
def simpan_kalibrasi(pengguna_id, lebar):
    with _db() as k:
        k.execute(
            "UPDATE tbl_pengguna SET lebar_patokan = ? WHERE id = ?",
            (float(lebar), pengguna_id),
        )


def ambil_kalibrasi(pengguna_id):
    with _db() as k:
        b = k.execute(
            "SELECT lebar_patokan FROM tbl_pengguna WHERE id = ?",
            (pengguna_id,),
        ).fetchone()
    if b and b["lebar_patokan"] is not None:
        return float(b["lebar_patokan"])
    return None


# riwayat sesi monitoring (per akun)
def simpan_sesi(ringkasan, peringatan, pengguna_id=None):
    with _db() as k:
        cur = k.execute(
            """INSERT INTO tbl_monitoring
               (pengguna_id, waktu_mulai, waktu_selesai, durasi_detik, total_kedip, kedip_per_menit,
                kali_terlalu_dekat, kali_dikunci, status_fatigue)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (pengguna_id, ringkasan["waktu_mulai"], time.strftime("%Y-%m-%d %H:%M:%S"),
             ringkasan["durasi_detik"], ringkasan["total_kedip"], ringkasan["kedip_per_menit"],
             ringkasan["kali_terlalu_dekat"], ringkasan["kali_dikunci"],
             ringkasan["status_fatigue"]),
        )
        id_sesi = cur.lastrowid
        k.executemany(
            "INSERT INTO tbl_peringatan (id_monitoring, waktu, pesan) VALUES (?, ?, ?)",
            [(id_sesi, waktu, pesan) for waktu, pesan in peringatan],
        )
    return id_sesi


def ambil_riwayat(batas=50, pengguna_id=None):
    with _db() as k:
        if pengguna_id is not None:
            return [dict(b) for b in k.execute(
                "SELECT * FROM tbl_monitoring WHERE pengguna_id = ? ORDER BY id DESC LIMIT ?",
                (pengguna_id, batas))]
        return [dict(b) for b in k.execute(
            "SELECT * FROM tbl_monitoring ORDER BY id DESC LIMIT ?", (batas,))]


def ambil_peringatan(id_sesi):
    with _db() as k:
        return [dict(b) for b in k.execute(
            "SELECT waktu, pesan FROM tbl_peringatan WHERE id_monitoring = ? ORDER BY id",
            (id_sesi,))]


def ringkasan_total(pengguna_id=None):
    with _db() as k:
        if pengguna_id is not None:
            b = k.execute(
                """SELECT COUNT(*) AS jumlah_sesi,
                          COALESCE(SUM(durasi_detik), 0) AS total_durasi,
                          COALESCE(AVG(kedip_per_menit), 0) AS rata_kedip,
                          COALESCE(SUM(kali_terlalu_dekat), 0) AS total_dekat
                   FROM tbl_monitoring WHERE pengguna_id = ?""",
                (pengguna_id,),
            ).fetchone()
        else:
            b = k.execute(
                """SELECT COUNT(*) AS jumlah_sesi,
                          COALESCE(SUM(durasi_detik), 0) AS total_durasi,
                          COALESCE(AVG(kedip_per_menit), 0) AS rata_kedip,
                          COALESCE(SUM(kali_terlalu_dekat), 0) AS total_dekat
                   FROM tbl_monitoring"""
            ).fetchone()
    return dict(b)


# --- akun pengguna ---
# autentikasi & akun pengguna (registrasi, login, hash password)
def _hash_password(password, garam=None):
    garam = garam or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), garam.encode("utf-8"), 100_000).hex()
    return f"{garam}${digest}"


def _cek_password(password, tersimpan):
    try:
        garam, _ = tersimpan.split("$", 1)
    except ValueError:
        return False
    return hmac.compare_digest(_hash_password(password, garam), tersimpan)


def validasi_registrasi(nama, email, password):
    nama = (nama or "").strip()
    email = (email or "").strip().lower()
    if len(nama) < 3:
        return False, "Nama minimal 3 karakter."
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Format email tidak valid."
    if len(password or "") < 6:
        return False, "Password minimal 6 karakter."
    with _db() as k:
        ada = k.execute("SELECT 1 FROM tbl_pengguna WHERE email = ?", (email,)).fetchone()
    if ada:
        return False, "Email sudah terdaftar."
    return True, ""


def email_terdaftar(email):
    with _db() as k:
        row = k.execute(
            "SELECT 1 FROM tbl_pengguna WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        return row is not None


def daftar_pengguna(nama, email, password):
    ok, pesan = validasi_registrasi(nama, email, password)
    if not ok:
        return False, pesan, None
    nama, email = nama.strip(), email.strip().lower()
    with _db() as k:
        cur = k.execute(
            "INSERT INTO tbl_pengguna (nama, email, password_hash, dibuat_pada) VALUES (?, ?, ?, ?)",
            (nama, email, _hash_password(password), time.strftime("%Y-%m-%d %H:%M:%S")),
        )
    return True, "Registrasi berhasil.", cur.lastrowid


def login_pengguna(email, password):
    email = (email or "").strip().lower()
    with _db() as k:
        baris = k.execute("SELECT * FROM tbl_pengguna WHERE email = ?", (email,)).fetchone()
    if baris is None or not _cek_password(password or "", baris["password_hash"]):
        return False, "Email atau password salah.", None
    return True, "", dict(baris)


# auto-login (simpan sesi akun terakhir di perangkat ini)
def _path_sesi():
    return os.path.join(os.path.dirname(PATH_DB), "sesi_login.txt")


def simpan_sesi_login(pengguna_id):
    try:
        with open(_path_sesi(), "w", encoding="utf-8") as f:
            f.write(str(int(pengguna_id)))
    except Exception:
        pass


def hapus_sesi_login():
    try:
        path = _path_sesi()
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


def ambil_sesi_login():
    try:
        path = _path_sesi()
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as f:
            uid = int(f.read().strip())
        with _db() as k:
            baris = k.execute("SELECT * FROM tbl_pengguna WHERE id = ?", (uid,)).fetchone()
        return dict(baris) if baris is not None else None
    except Exception:
        return None

# --- akses premium ---
KUOTA_SESI_GRATIS = 5

PAKET_PREMIUM = [
    {"kode": "mingguan", "nama": "1 Minggu", "harga": 15000, "durasi_hari": 7,
     "deskripsi": "Akses premium selama 7 hari"},
    {"kode": "bulanan", "nama": "1 Bulan", "harga": 45000, "durasi_hari": 30,
     "deskripsi": "Akses premium selama 30 hari, paling hemat"},
]


def daftar_paket():
    return PAKET_PREMIUM


# status kuota gratis & masa aktif premium (auto-expired)
def info_premium(pengguna_id):
    with _db() as k:
        b = k.execute(
            "SELECT sesi_terpakai, premium_aktif, premium_sampai FROM tbl_pengguna WHERE id = ?",
            (pengguna_id,),
        ).fetchone()
        if b is None:
            return {"sesi_terpakai": 0, "premium_aktif": False,
                    "sisa_gratis": KUOTA_SESI_GRATIS, "premium_sampai": None}
        sesi = b["sesi_terpakai"]
        premium = bool(b["premium_aktif"])
        sampai = b["premium_sampai"]
        if premium and sampai:
            try:
                if datetime.now() > datetime.strptime(sampai, "%Y-%m-%d %H:%M:%S"):
                    premium = False
                    k.execute("UPDATE tbl_pengguna SET premium_aktif = 0 WHERE id = ?", (pengguna_id,))
            except ValueError:
                pass
    return {"sesi_terpakai": sesi, "premium_aktif": premium,
            "sisa_gratis": max(0, KUOTA_SESI_GRATIS - sesi), "premium_sampai": sampai}


def boleh_monitoring(pengguna_id):
    info = info_premium(pengguna_id)
    return info["premium_aktif"] or info["sesi_terpakai"] < KUOTA_SESI_GRATIS


def pakai_sesi(pengguna_id):
    """Dipanggil tiap kali monitoring BERHASIL dimulai, kalau pengguna belum premium."""
    with _db() as k:
        k.execute("UPDATE tbl_pengguna SET sesi_terpakai = sesi_terpakai + 1 WHERE id = ?", (pengguna_id,))


# transaksi pembayaran Midtrans & akumulasi masa aktif
def buat_transaksi_pending(pengguna_id, kode_paket, order_id):
    paket = next((p for p in PAKET_PREMIUM if p["kode"] == kode_paket), None)
    if paket is None:
        return None
    with _db() as k:
        k.execute(
            "INSERT INTO tbl_pembayaran (pengguna_id, paket, harga, metode, status, waktu, order_id) "
            "VALUES (?, ?, ?, '', 'pending', ?, ?)",
            (pengguna_id, paket["nama"], paket["harga"], time.strftime("%Y-%m-%d %H:%M:%S"), order_id),
        )
    return paket


def ambil_transaksi(order_id):
    with _db() as k:
        b = k.execute("SELECT * FROM tbl_pembayaran WHERE order_id = ?", (order_id,)).fetchone()
    return dict(b) if b else None


def tandai_pembayaran(order_id, status, metode=""):
    with _db() as k:
        k.execute("UPDATE tbl_pembayaran SET status = ?, metode = ? WHERE order_id = ?",
                  (status, metode, order_id))
        if status == "berhasil":
            trx = k.execute("SELECT pengguna_id, paket FROM tbl_pembayaran WHERE order_id = ?",
                            (order_id,)).fetchone()
            if trx:
                paket = next((p for p in PAKET_PREMIUM if p["nama"] == trx["paket"]), None)
                durasi_hari = paket["durasi_hari"] if paket else 30
                sekarang = datetime.now()
                row = k.execute(
                    "SELECT premium_sampai FROM tbl_pengguna WHERE id = ?",
                    (trx["pengguna_id"],),
                ).fetchone()
                awal = sekarang
                if row and row["premium_sampai"]:
                    try:
                        lama = datetime.strptime(row["premium_sampai"], "%Y-%m-%d %H:%M:%S")
                        if lama > sekarang:
                            awal = lama
                    except ValueError:
                        pass
                sampai = (awal + timedelta(days=durasi_hari)).strftime("%Y-%m-%d %H:%M:%S")
                k.execute(
                    "UPDATE tbl_pengguna SET premium_aktif = 1, premium_sampai = ? WHERE id = ?",
                    (sampai, trx["pengguna_id"]),
                )


def ambil_pembayaran(pengguna_id, batas=20):
    with _db() as k:
        return [dict(b) for b in k.execute(
            "SELECT * FROM tbl_pembayaran WHERE pengguna_id = ? AND status = 'berhasil' "
            "ORDER BY id DESC LIMIT ?", (pengguna_id, batas))]