import threading
import customtkinter as ctk
from core import otp_service
from data import database
from ui.tema import BIRU, GARIS, HIJAU, MERAH, TEKS, TEKS_PUDAR, buat_kartu, tombol_biru

SCRIM = "#0B1B3F"


class PanelLogin(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=SCRIM, corner_radius=0)
        self._setelah_masuk = None
        self._mode_daftar = False
        self._menunggu_otp = False
        self._sedang_kirim = False

        f_judul = ctk.CTkFont(size=20, weight="bold")
        f_kecil = ctk.CTkFont(size=12)

        kartu = buat_kartu(self)
        kartu.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkButton(
            kartu, text="✕", width=28, height=28, corner_radius=14,
            fg_color="transparent", text_color=TEKS_PUDAR,
            hover_color=GARIS, command=self.sembunyikan,
        ).place(relx=1.0, x=-10, y=10, anchor="ne")

        self.lbl_judul = ctk.CTkLabel(kartu, text="Masuk ke EyeGuard", font=f_judul, text_color=TEKS)
        self.lbl_judul.pack(pady=(28, 4), padx=60)
        self.lbl_sub = ctk.CTkLabel(
            kartu, text="Masuk dulu sebelum mulai monitoring.", font=f_kecil, text_color=TEKS_PUDAR
        )
        self.lbl_sub.pack(pady=(0, 16))

        self.entri_nama = ctk.CTkEntry(kartu, placeholder_text="Nama lengkap", height=38, width=260)
        self.entri_email = ctk.CTkEntry(kartu, placeholder_text="Email", height=38, width=260)
        self.entri_password = ctk.CTkEntry(kartu, placeholder_text="Password", show="•", height=38, width=260)
        self.entri_otp = ctk.CTkEntry(kartu, placeholder_text="Kode OTP (6 digit)", height=38, width=260)

        self.entri_email.pack(padx=24, pady=5)
        self.entri_password.pack(padx=24, pady=5)

        self.lbl_pesan = ctk.CTkLabel(kartu, text="", font=f_kecil, text_color=MERAH, wraplength=260)
        self.lbl_pesan.pack(pady=(4, 0))

        self.btn_aksi = tombol_biru(kartu, "Masuk", self._submit)
        self.btn_aksi.pack(fill="x", padx=24, pady=(14, 6))

        self.btn_ulang_otp = ctk.CTkButton(
            kartu, text="Kirim ulang kode OTP", fg_color="transparent",
            text_color=BIRU, hover_color="white", height=26, command=self._kirim_otp_async,
        )

        self.btn_ubah_email = ctk.CTkButton(
            kartu, text="Ubah email", fg_color="transparent",
            text_color=TEKS_PUDAR, hover_color="white", height=24, command=self._ubah_email,
        )

        self.btn_ganti = ctk.CTkButton(
            kartu, text="Belum punya akun? Daftar", fg_color="transparent",
            text_color=BIRU, hover_color="white", command=self._ganti_mode,
        )
        self.btn_ganti.pack(pady=(0, 24))

        self.entri_password.bind("<Return>", lambda e: self._submit())
        self.entri_otp.bind("<Return>", lambda e: self._submit())

    def tampilkan(self, setelah_masuk=None):
        self._setelah_masuk = setelah_masuk
        self._reset_tahap_otp()
        if self._mode_daftar:
            self._ganti_mode()
        self.lbl_pesan.configure(text="", text_color=MERAH)
        self.entri_email.delete(0, "end")
        self.entri_password.delete(0, "end")
        self.entri_nama.delete(0, "end")
        self.entri_otp.delete(0, "end")
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()
        self.entri_email.focus_set()

    def sembunyikan(self):
        self._reset_tahap_otp()
        self.place_forget()

    def _reset_tahap_otp(self):
        self._menunggu_otp = False
        self._sedang_kirim = False
        self.entri_otp.pack_forget()
        self.btn_ulang_otp.pack_forget()
        self.btn_ubah_email.pack_forget()
        self.entri_otp.delete(0, "end")
        for entri in (self.entri_nama, self.entri_email, self.entri_password):
            entri.configure(state="normal")
        self.btn_aksi.configure(state="normal")
        self.btn_ubah_email.configure(state="normal")

    def _ubah_email(self):
        if self._sedang_kirim:
            return
        otp_service.reset_otp(self.entri_email.get())
        self._reset_tahap_otp()
        self.btn_aksi.configure(text="Kirim Kode OTP")
        self.lbl_pesan.configure(text="", text_color=MERAH)
        self.entri_email.focus_set()

    def _ganti_mode(self):
        self._reset_tahap_otp()
        self._mode_daftar = not self._mode_daftar
        self.lbl_pesan.configure(text="", text_color=MERAH)
        if self._mode_daftar:
            self.lbl_judul.configure(text="Daftar akun baru")
            self.lbl_sub.configure(text="Kode OTP akan dikirim ke email aktifmu.")
            self.entri_nama.pack(padx=24, pady=5, before=self.entri_email)
            self.btn_aksi.configure(text="Kirim Kode OTP")
            self.btn_ganti.configure(text="Sudah punya akun? Masuk")
        else:
            self.lbl_judul.configure(text="Masuk ke EyeGuard")
            self.lbl_sub.configure(text="Masuk dulu sebelum mulai monitoring.")
            self.entri_nama.pack_forget()
            self.btn_aksi.configure(text="Masuk")
            self.btn_ganti.configure(text="Belum punya akun? Daftar")

    def _kirim_otp_async(self):
        if self._sedang_kirim:
            return
        nama = self.entri_nama.get()
        email = self.entri_email.get()
        password = self.entri_password.get()

        ok, pesan = database.validasi_registrasi(nama, email, password)
        if not ok:
            self.lbl_pesan.configure(text=pesan, text_color=MERAH)
            return
        if database.email_terdaftar(email):
            self.lbl_pesan.configure(text="Email sudah terdaftar.", text_color=MERAH)
            return

        self._sedang_kirim = True
        self.btn_aksi.configure(state="disabled", text="Mengirim OTP...")
        self.btn_ulang_otp.configure(state="disabled")
        self.btn_ubah_email.configure(state="disabled")
        self.lbl_pesan.configure(text="Mengirim kode OTP ke emailmu...", text_color=BIRU)

        def _proses():
            berhasil, info = otp_service.kirim_otp(email, nama)
            self.after(0, lambda: self._selesai_kirim_otp(berhasil, info))

        threading.Thread(target=_proses, daemon=True).start()

    def _selesai_kirim_otp(self, berhasil, info):
        self._sedang_kirim = False
        self.btn_ulang_otp.configure(state="normal")
        self.btn_ubah_email.configure(state="normal")
        if not berhasil:
            self.btn_aksi.configure(
                state="normal",
                text="Verifikasi & Daftar" if self._menunggu_otp else "Kirim Kode OTP",
            )
            self.lbl_pesan.configure(text=info, text_color=MERAH)
            return

        self._menunggu_otp = True
        for entri in (self.entri_nama, self.entri_email, self.entri_password):
            entri.configure(state="disabled")
        self.entri_otp.pack(padx=24, pady=5, after=self.entri_password)
        self.btn_ulang_otp.pack(pady=(0, 2), before=self.btn_ganti)
        self.btn_ubah_email.pack(pady=(0, 4), before=self.btn_ganti)
        self.btn_aksi.configure(state="normal", text="Verifikasi & Daftar")
        self.lbl_pesan.configure(text=info, text_color=HIJAU)
        self.entri_otp.focus_set()

    def _submit(self):
        if self._sedang_kirim:
            return
        email = self.entri_email.get()
        password = self.entri_password.get()
        if self._mode_daftar:
            if not self._menunggu_otp:
                self._kirim_otp_async()
                return
            kode = self.entri_otp.get()
            ok_otp, pesan_otp = otp_service.verifikasi_otp(email, kode)
            if not ok_otp:
                self.lbl_pesan.configure(text=pesan_otp, text_color=MERAH)
                return
            nama = self.entri_nama.get()
            ok, pesan, id_pengguna = database.daftar_pengguna(nama, email, password)
            if not ok:
                self.lbl_pesan.configure(text=pesan, text_color=MERAH)
                return
            pengguna = {"id": id_pengguna, "nama": nama.strip(), "email": email.strip().lower()}
        else:
            ok, pesan, pengguna = database.login_pengguna(email, password)
            if not ok:
                self.lbl_pesan.configure(text=pesan, text_color=MERAH)
                return
        self.sembunyikan()
        self.master._login_berhasil(pengguna, self._setelah_masuk)
