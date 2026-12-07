"""Halaman Premium: status akses, kuota sesi gratis, beli paket, pembayaran via Midtrans."""
import threading
import uuid

import customtkinter as ctk

from core import payment
from data import database
from ui.tema import (AMBER, BIRU, BIRU_MUDA, GARIS, HIJAU, MERAH, TEKS, TEKS_PUDAR,
                     buat_font, buat_kartu, format_waktu, tombol_biru, tombol_garis)

FITUR_GRATIS = [
    "Maksimal 5 sesi monitoring",
    "Deteksi mata, kedip, dan fatigue",
    "Estimasi jarak dan kunci layar otomatis",
    "Kalibrasi jarak tersimpan per akun",
]

FITUR_PREMIUM = [
    "Monitoring tanpa batas sesi",
    "Analisis AI Riwayat & Skor Kebiasaan Layar",
    "Ekspor Laporan Riwayat (CSV / Excel)",
    "Estimasi jarak dan kunci layar otomatis",
    "Pengaturan threshold fleksibel",
]


class HalamanPremium(ctk.CTkScrollableFrame):
    def __init__(self, master, dash):
        super().__init__(master, fg_color="transparent")
        self.dash = dash
        self.f_judul, self.f_besar, _, self.f_tebal, self.f_kecil = buat_font()
        self._buat()

    def _kartu(self):
        k = buat_kartu(self)
        k.pack(fill="x", padx=24, pady=8)
        return k

    def _buat(self):
        ctk.CTkLabel(self, text="Akses Premium", font=self.f_judul, text_color=TEKS
                     ).pack(anchor="w", padx=24, pady=(20, 0))
        ctk.CTkLabel(self, text="Lima sesi monitoring pertama gratis, setelah itu perlu akses premium.",
                     font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=24, pady=(0, 10))
        if not payment.tersedia():
            ctk.CTkLabel(self, text="Pembayaran belum aktif: MIDTRANS_SERVER_KEY belum diatur di .env",
                         font=self.f_kecil, text_color=AMBER).pack(anchor="w", padx=24, pady=(0, 10))

        self.kartu_status = self._kartu()
        self.wadah_paket = ctk.CTkFrame(self, fg_color="transparent")
        self.wadah_paket.pack(fill="x", padx=18, pady=8)
        self.kartu_riwayat = self._kartu()

    def segarkan(self):
        for k in (self.kartu_status, self.wadah_paket, self.kartu_riwayat):
            for w in k.winfo_children():
                w.destroy()

        if self.dash.pengguna is None:
            ctk.CTkLabel(self.kartu_status, text="Masuk dulu untuk melihat status akses premium.",
                         font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=14)
            tombol_biru(self.kartu_status, "Masuk",
                        lambda: self.dash.panel_login.tampilkan(setelah_masuk=self.segarkan)
                       ).pack(anchor="w", padx=18, pady=(0, 14))
            self._isi_paket(premium_aktif=False, sudah_login=False)
            self.kartu_riwayat.pack_forget()
            return

        self.kartu_riwayat.pack(fill="x", padx=24, pady=8)
        info = database.info_premium(self.dash.pengguna["id"])
        self._isi_status(info)
        self._isi_paket(premium_aktif=info["premium_aktif"], sudah_login=True)
        self._isi_riwayat()

    def _isi_status(self, info):
        k = self.kartu_status
        ctk.CTkLabel(k, text="Status akses", font=self.f_tebal, text_color=TEKS
                     ).pack(anchor="w", padx=18, pady=(14, 6))
        if info["premium_aktif"]:
            ctk.CTkLabel(k, text="Premium aktif", font=self.f_besar, text_color=HIJAU
                         ).pack(anchor="w", padx=18)
            ket = "Monitoring tidak dibatasi kuota sesi."
            if info.get("premium_sampai"):
                ket += f" Berlaku sampai {format_waktu(info['premium_sampai'])}."
            ctk.CTkLabel(k, text=ket, font=self.f_kecil,
                         text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(0, 14))
        else:
            warna = MERAH if info["sisa_gratis"] == 0 else TEKS
            ctk.CTkLabel(k, text=f"{info['sisa_gratis']} dari {database.KUOTA_SESI_GRATIS} sesi gratis tersisa",
                         font=self.f_besar, text_color=warna).pack(anchor="w", padx=18)
            progres = ctk.CTkProgressBar(k, width=240, height=10, fg_color=BIRU_MUDA, progress_color=BIRU)
            progres.set(info["sesi_terpakai"] / database.KUOTA_SESI_GRATIS)
            progres.pack(anchor="w", padx=18, pady=(8, 4))
            teks = ("Kuota habis. Beli paket di bawah untuk melanjutkan monitoring."
                    if info["sisa_gratis"] == 0 else
                    "Sudah terpakai " + str(info["sesi_terpakai"]) + " sesi.")
            ctk.CTkLabel(k, text=teks, font=self.f_kecil, text_color=TEKS_PUDAR
                         ).pack(anchor="w", padx=18, pady=(0, 14))

    def _isi_paket(self, premium_aktif=False, sudah_login=True):
        wadah = self.wadah_paket
        paket_list = database.daftar_paket()
        kolom_paket = [
            {
                "judul": "Gratis",
                "harga_teks": "Rp 0",
                "sub": "5 sesi monitoring gratis",
                "unggulan": False,
                "fitur": FITUR_GRATIS,
                "paket_db": None,
            },
            {
                "judul": paket_list[0]["nama"],
                "harga_teks": f"Rp {paket_list[0]['harga']:,}".replace(",", ".") + " / minggu",
                "sub": paket_list[0]["deskripsi"],
                "unggulan": False,
                "fitur": FITUR_PREMIUM,
                "paket_db": paket_list[0],
            },
            {
                "judul": paket_list[1]["nama"],
                "harga_teks": f"Rp {paket_list[1]['harga']:,}".replace(",", ".") + " / bulan",
                "sub": paket_list[1]["deskripsi"],
                "unggulan": True,
                "fitur": FITUR_PREMIUM,
                "paket_db": paket_list[1],
            },
        ]

        paket_aktif = ""
        if sudah_login and premium_aktif:
            riwayat_bayar = database.ambil_pembayaran(self.dash.pengguna["id"], batas=1)
            if riwayat_bayar:
                paket_aktif = riwayat_bayar[0]["paket"]

        for i in range(len(kolom_paket)):
            wadah.grid_columnconfigure(i, weight=1, uniform="paket")

        for i, item in enumerate(kolom_paket):
            border_w = 2 if item["unggulan"] else 1
            border_c = BIRU if item["unggulan"] else GARIS
            kartu = ctk.CTkFrame(
                wadah, fg_color="white", corner_radius=16,
                border_width=border_w, border_color=border_c,
            )
            kartu.grid(row=0, column=i, padx=6, sticky="nsew")

            ctk.CTkLabel(kartu, text=item["judul"], font=self.f_tebal,
                         text_color=BIRU if item["unggulan"] else TEKS_PUDAR
                         ).pack(pady=(18, 2))
            ctk.CTkLabel(kartu, text=item["harga_teks"], font=self.f_besar, text_color=TEKS
                         ).pack(pady=(0, 2))
            ctk.CTkLabel(kartu, text=item["sub"], font=self.f_kecil, text_color=TEKS_PUDAR,
                         wraplength=240, justify="center").pack(padx=14, pady=(0, 14))

            if item["paket_db"] is None:
                teks_btn = "Paket saat ini" if (sudah_login and not premium_aktif) else "Gratis"
                btn = ctk.CTkButton(
                    kartu, text=teks_btn, height=38, corner_radius=19,
                    fg_color=BIRU_MUDA, text_color=TEKS_PUDAR, state="disabled",
                )
                btn.pack(padx=24, pady=(0, 16), fill="x")
            elif not sudah_login:
                btn = tombol_garis(
                    kartu, "Masuk untuk Upgrade",
                    lambda: self.dash.panel_login.tampilkan(setelah_masuk=self.segarkan),
                )
                btn.configure(corner_radius=19, height=38)
                btn.pack(padx=24, pady=(0, 16), fill="x")
            elif premium_aktif and item["judul"] == paket_aktif:
                if item["unggulan"]:
                    btn = tombol_biru(kartu, "Perpanjang", lambda p=item["paket_db"]: PembayaranDialog(self, p))
                    btn.configure(corner_radius=19, height=38)
                else:
                    btn = ctk.CTkButton(
                        kartu, text="Paket saat ini", height=38, corner_radius=19,
                        fg_color=BIRU_MUDA, text_color=HIJAU, state="disabled",
                    )
                btn.pack(padx=24, pady=(0, 16), fill="x")
            elif premium_aktif and not item["unggulan"] and paket_aktif == "1 Bulan":
                btn = ctk.CTkButton(
                    kartu, text="Sudah 1 Bulan", height=38, corner_radius=19,
                    fg_color=BIRU_MUDA, text_color=TEKS_PUDAR, state="disabled",
                )
                btn.pack(padx=24, pady=(0, 16), fill="x")
            else:
                if item["unggulan"]:
                    btn = tombol_biru(kartu, "Upgrade", lambda p=item["paket_db"]: PembayaranDialog(self, p))
                else:
                    btn = tombol_garis(kartu, "Upgrade", lambda p=item["paket_db"]: PembayaranDialog(self, p))
                btn.configure(corner_radius=19, height=38)
                btn.pack(padx=24, pady=(0, 16), fill="x")

            ctk.CTkFrame(kartu, fg_color=GARIS, height=1).pack(fill="x", padx=18, pady=(0, 12))

            for teks_fitur in item["fitur"]:
                baris = ctk.CTkFrame(kartu, fg_color="transparent")
                baris.pack(fill="x", padx=18, pady=4)
                ctk.CTkLabel(baris, text="•", font=self.f_tebal,
                             text_color=BIRU if item["paket_db"] else TEKS_PUDAR, width=16
                             ).pack(side="left", anchor="n")
                ctk.CTkLabel(baris, text=teks_fitur, font=self.f_kecil, text_color=TEKS,
                             wraplength=220, justify="left", anchor="w"
                             ).pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(kartu, text="", font=self.f_kecil).pack(pady=6)

    def _isi_riwayat(self):
        k = self.kartu_riwayat
        ctk.CTkLabel(k, text="Riwayat pembayaran", font=self.f_tebal, text_color=TEKS
                     ).pack(anchor="w", padx=18, pady=(14, 8))
        daftar = database.ambil_pembayaran(self.dash.pengguna["id"])
        if not daftar:
            ctk.CTkLabel(k, text="Belum ada transaksi.", font=self.f_kecil, text_color=TEKS_PUDAR
                         ).pack(anchor="w", padx=18, pady=(0, 14))
            return
        for t in daftar:
            baris = ctk.CTkFrame(k, fg_color="transparent")
            baris.pack(fill="x", padx=18, pady=3)
            ctk.CTkLabel(baris, text=f"{format_waktu(t['waktu'])}  ·  {t['paket']}  ·  {t['metode']}",
                         font=self.f_kecil, text_color=TEKS, anchor="w").pack(side="left")
            ctk.CTkLabel(baris, text=f"Rp {t['harga']:,}".replace(",", "."), font=self.f_kecil,
                         text_color=HIJAU).pack(side="right")
        ctk.CTkLabel(k, text="", font=self.f_kecil).pack(pady=4)


class PembayaranDialog(ctk.CTkToplevel):
    def __init__(self, halaman, paket):
        super().__init__(halaman)
        self.halaman = halaman
        self.dash = halaman.dash
        self.paket = paket
        self.order_id = f"eyeguard-{self.dash.pengguna['id']}-{paket['kode']}-{uuid.uuid4().hex[:8]}"
        self.redirect_url = None
        self._job_poll = None
        self._aktif = True
        self._sedang_cek = False

        self.title("Pembayaran")
        self.geometry("420x440")
        self.minsize(420, 420)
        self.configure(fg_color="white")
        self.grab_set()
        self._posisikan_tengah()
        self.protocol("WM_DELETE_WINDOW", self._tutup)

        self.isi = ctk.CTkFrame(self, fg_color="transparent")
        self.isi.pack(fill="both", expand=True, padx=24, pady=20)
        self._mulai()

    def _posisikan_tengah(self):
        self.update_idletasks()
        induk = self.dash
        x = induk.winfo_x() + (induk.winfo_width() - 420) // 2
        y = induk.winfo_y() + (induk.winfo_height() - 440) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _bersihkan(self):
        for w in self.isi.winfo_children():
            w.destroy()

    def _header_harga(self):
        ctk.CTkLabel(self.isi, text=f"Bayar {self.paket['nama']}", font=self.halaman.f_tebal,
                     text_color=TEKS).pack(pady=(4, 2))
        ctk.CTkLabel(self.isi, text=f"Rp {self.paket['harga']:,}".replace(",", "."),
                     font=self.halaman.f_besar, text_color=BIRU).pack(pady=(0, 16))

    def _mulai(self):
        self._bersihkan()
        self._header_harga()
        ctk.CTkLabel(self.isi, text="Menghubungkan ke Midtrans...", font=self.halaman.f_kecil,
                     text_color=TEKS_PUDAR).pack(pady=20)

        uid = self.dash.pengguna["id"]
        nama = self.dash.pengguna["nama"]
        email = self.dash.pengguna.get("email", "")
        database.buat_transaksi_pending(uid, self.paket["kode"], self.order_id)

        def _proses():
            ok, hasil = payment.buat_transaksi(self.order_id, self.paket["harga"], nama, email)
            if self._aktif:
                self.after(0, lambda: self._selesai_mulai(ok, hasil))

        threading.Thread(target=_proses, daemon=True).start()

    def _selesai_mulai(self, ok, hasil):
        if not self._aktif:
            return
        if not ok:
            self._bersihkan()
            self._header_harga()
            ctk.CTkLabel(self.isi, text=hasil, font=self.halaman.f_kecil, text_color=MERAH,
                         wraplength=340, justify="center").pack(pady=10)
            tombol_garis(self.isi, "Tutup", self._tutup).pack(fill="x", pady=(10, 0))
            return

        self.redirect_url = hasil
        payment.buka_browser(self.redirect_url)
        self._tampil_menunggu()
        self._poll()

    def _tampil_menunggu(self):
        self._bersihkan()
        self._header_harga()
        ctk.CTkLabel(self.isi, text="Selesaikan pembayaran di tab browser yang baru terbuka.",
                     font=self.halaman.f_kecil, text_color=TEKS_PUDAR, wraplength=340, justify="center"
                     ).pack(pady=(0, 6))
        ctk.CTkLabel(self.isi, text="Pilih QRIS, Virtual Account, atau metode lain di halaman itu.",
                     font=self.halaman.f_kecil, text_color=TEKS_PUDAR, wraplength=340, justify="center"
                     ).pack(pady=(0, 16))
        self.lbl_status = ctk.CTkLabel(self.isi, text="Menunggu pembayaran...", font=self.halaman.f_tebal,
                                       text_color=AMBER)
        self.lbl_status.pack(pady=(0, 16))
        tombol_garis(self.isi, "Buka halaman pembayaran lagi",
                    lambda: payment.buka_browser(self.redirect_url)).pack(fill="x", pady=(0, 8))
        tombol_biru(self.isi, "Cek status sekarang", self._cek_sekali).pack(fill="x", pady=(0, 8))
        tombol_garis(self.isi, "Batalkan", self._tutup).pack(fill="x")

    def _cek_async(self, lanjut_poll=False):
        if not self._aktif or self._sedang_cek:
            return
        self._sedang_cek = True

        def _proses():
            status, metode = payment.cek_status(self.order_id)
            if self._aktif:
                self.after(0, lambda: self._selesai_cek(status, metode, lanjut_poll))

        threading.Thread(target=_proses, daemon=True).start()

    def _selesai_cek(self, status, metode, lanjut_poll):
        self._sedang_cek = False
        if not self._aktif:
            return
        if status is not None and self._proses_status(status, metode):
            return
        if lanjut_poll and self._aktif:
            self._job_poll = self.after(4000, self._poll)

    def _cek_sekali(self):
        self._cek_async(lanjut_poll=False)

    def _poll(self):
        self._cek_async(lanjut_poll=True)

    def _proses_status(self, status, metode):
        if status in ("settlement", "capture"):
            database.tandai_pembayaran(self.order_id, "berhasil", metode or "-")
            self._tutup(batal_polling=True)
            self.dash._tampil_pesan(f"Pembayaran {self.paket['nama']} berhasil. Akses premium aktif.", HIJAU)
            self.halaman.segarkan()
            self.dash._segarkan_status_premium()
            return True
        if status in ("expire", "cancel", "deny"):
            database.tandai_pembayaran(self.order_id, "kedaluwarsa", metode or "-")
            if hasattr(self, "lbl_status"):
                self.lbl_status.configure(text="Pembayaran dibatalkan/kedaluwarsa.", text_color=MERAH)
            return True
        if hasattr(self, "lbl_status"):
            self.lbl_status.configure(text="Menunggu pembayaran...", text_color=AMBER)
        return False

    def _tutup(self, batal_polling=False):
        self._aktif = False
        if self._job_poll is not None:
            self.after_cancel(self._job_poll)
        self.destroy()