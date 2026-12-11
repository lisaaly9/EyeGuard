import queue
import threading
import time
import tkinter as tk
from tkinter import messagebox
from collections import deque
import customtkinter as ctk
import cv2
from PIL import Image
import config
from core import sound_alert
from data import database
from ui.panel_login import PanelLogin
from ui.halaman_pengaturan import HalamanPengaturan
from ui.halaman_riwayat import HalamanRiwayat
from ui.halaman_premium import HalamanPremium
from ui.popup import PopupPeringatan
from ui.tema import (AMBER, BIRU, BIRU_MUDA, GARIS, HIJAU, KET_FATIGUE, LATAR, MERAH, NAMA_FATIGUE, PESAN_FATIGUE, TEKS, TEKS_PUDAR, WARNA_FATIGUE, buat_font, buat_kartu, format_durasi, format_waktu, susun_grid, tombol_biru, tombol_garis)
from ui.tray import Tray

ctk.set_appearance_mode("light")

LEBAR_KAMERA, TINGGI_KAMERA = 360, 270
LEBAR_GRAFIK, TINGGI_GRAFIK = 300, 110
HALAMAN = ["Beranda", "Dashboard", "Riwayat", "Premium", "Pengaturan"]


class Dashboard(ctk.CTk):
    def __init__(self, monitor):
        super().__init__()
        self.monitor = monitor
        self.pengguna = None
        self.title("EyeGuard")
        self.geometry("1180x820")
        self.minsize(680, 560)
        self.configure(fg_color=LATAR)
        self.after(0, lambda: self.state("zoomed"))

        self.f_judul, self.f_besar, self.f_fatigue, self.f_tebal, self.f_kecil = buat_font()

        self.riwayat_kedip = deque(maxlen=60)   # sampel kedip/menit, 1 per detik
        self._sampel_terakhir = 0.0
        self._pesan_sampai = 0.0
        self._progres_terakhir = None
        self._kamera_hidup = False
        self._sedang_mulai = False
        self._mode_sempit = None
        self._job = None
        self.tombol_nav = {}
        self.halaman = {}
        self.antrian = queue.Queue()
        self.popup = PopupPeringatan(self)
        self._kosong = ctk.CTkImage(
            light_image=Image.new("RGB", (LEBAR_KAMERA, TINGGI_KAMERA), "#0B1B3F"),
            size=(LEBAR_KAMERA, TINGGI_KAMERA),
        )

        self._buat_navbar()
        self.isi = ctk.CTkFrame(self, fg_color="transparent")
        self.isi.pack(fill="both", expand=True)
        self._buat_dashboard()
        self._buat_halaman_lain()
        self.bind("<Configure>", self._atur_responsif)
        self.buka_halaman("Beranda")

        self.protocol("WM_DELETE_WINDOW", self.sembunyikan)
        self.tray = Tray(self.antrian.put)
        self.tray.mulai()
        self.panel_login = PanelLogin(self)
        pengguna_tersimpan = database.ambil_sesi_login()
        if pengguna_tersimpan is not None:
            self._login_berhasil(pengguna_tersimpan, None)
        self._segarkan()

    def _buat_navbar(self):
        bar = ctk.CTkFrame(self, fg_color="white", corner_radius=0, height=58)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        ctk.CTkLabel(bar, text="EyeGuard", text_color=TEKS, font=ctk.CTkFont(size=20, weight="bold")).pack(side="left", padx=(16, 14), pady=12)
        for nama in HALAMAN:
            tombol = ctk.CTkButton(bar, text=nama, width=76, height=34, corner_radius=17, fg_color="transparent", text_color=TEKS_PUDAR, hover_color=BIRU_MUDA, command=lambda n=nama: self.buka_halaman(n))
            tombol.pack(side="left", padx=2)
            self.tombol_nav[nama] = tombol
        self.btn_akun = ctk.CTkButton(bar, text="Masuk", width=68, height=32, corner_radius=16, fg_color="transparent", text_color=BIRU, hover_color=BIRU_MUDA, command=self._klik_akun)
        self.btn_akun.pack(side="right", padx=(0, 12))
        self.lbl_akun = ctk.CTkLabel(bar, text="", text_color=TEKS_PUDAR, font=self.f_kecil)
        self.lbl_akun.pack(side="right", padx=(0, 8))
        ctk.CTkFrame(self, fg_color=GARIS, corner_radius=0, height=1).pack(fill="x")

    def _kartu_status(self, parent, kolom, judul):
        k = buat_kartu(parent)
        k.grid(row=0, column=kolom, padx=6, sticky="nsew")
        ctk.CTkLabel(k, text=judul, font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(14, 0))
        nilai = ctk.CTkLabel(k, text="-", font=self.f_besar, text_color=TEKS)
        nilai.pack(anchor="w", padx=18)
        ket = ctk.CTkLabel(k, text="", font=self.f_kecil, text_color=TEKS_PUDAR)
        ket.pack(anchor="w", padx=18, pady=(0, 14))
        return k, nilai, ket

    def _buat_beranda(self):
        h = ctk.CTkScrollableFrame(self.isi, fg_color="transparent")
        self.halaman["Beranda"] = h

        ctk.CTkLabel(h, text="Selamat datang di EyeGuard", font=self.f_judul, text_color=TEKS).pack(anchor="w", padx=24, pady=(24, 4))
        ctk.CTkLabel(h, text="Pantau kondisi mata, frekuensi kedipan, dan jarak pandangmu terhadap layar secara real-time "
                             "untuk menjaga kenyamanan mata selama beraktivitas di depan komputer.",
                     font=self.f_kecil, text_color=TEKS_PUDAR, wraplength=600, justify="left").pack(anchor="w", padx=24, pady=(0, 16))

        tombol_biru(h, "Mulai monitoring sekarang", self._mulai_dari_beranda).pack(anchor="w", padx=24, pady=(0, 20))

        self._baris_beranda = ctk.CTkFrame(h, fg_color="transparent")
        self._baris_beranda.pack(fill="x", padx=18, pady=6)
        k1, self.rb_sesi = self._kartu_ringkasan(self._baris_beranda, 0, "Total sesi")
        k2, self.rb_waktu = self._kartu_ringkasan(self._baris_beranda, 1, "Total waktu")
        k3, self.rb_kedip = self._kartu_ringkasan(self._baris_beranda, 2, "Rata-rata kedip")
        k4, self.rb_dekat = self._kartu_ringkasan(self._baris_beranda, 3, "Kali terlalu dekat")
        self._kartu_beranda = [k1, k2, k3, k4]
        susun_grid(self._baris_beranda, self._kartu_beranda, 4, "beranda")

        ctk.CTkLabel(h, text="Fitur utama", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=24, pady=(24, 8))
        for teks in (
            "Deteksi wajah, mata, dan arah pandangan lewat webcam (MediaPipe)",
            "Estimasi jarak ke layar dengan kalibrasi otomatis",
            "Peringatan dan kunci layar otomatis saat terlalu dekat",
            "Indikator fatigue dari pola kedipan",
            "Riwayat dan statistik tiap sesi monitoring",
        ):
            ctk.CTkLabel(h, text=f"•  {teks}", font=self.f_kecil, text_color=TEKS_PUDAR, wraplength=580, justify="left").pack(anchor="w", padx=36, pady=2)
        ctk.CTkLabel(h, text="EyeGuard · indikator kelelahan mata, bukan diagnosis medis",font=self.f_kecil, text_color=TEKS_PUDAR).pack(pady=(24, 16))

    def _kartu_ringkasan(self, parent, kolom, judul):
        k = buat_kartu(parent)
        k.grid(row=0, column=kolom, padx=6, sticky="nsew")
        ctk.CTkLabel(k, text=judul, font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(14, 0))
        nilai = ctk.CTkLabel(k, text="-", font=self.f_besar, text_color=TEKS)
        nilai.pack(anchor="w", padx=18, pady=(0, 14))
        return k, nilai

    def segarkan_beranda(self):
        if self.pengguna is None:
            self.rb_sesi.configure(text="0")
            self.rb_waktu.configure(text="0 mnt")
            self.rb_kedip.configure(text="0/mnt")
            self.rb_dekat.configure(text="0")
            return
        r = database.ringkasan_total(self.pengguna["id"])
        self.rb_sesi.configure(text=str(r["jumlah_sesi"]))
        self.rb_waktu.configure(text=f"{int(r['total_durasi'] // 60)} mnt")
        self.rb_kedip.configure(text=f"{r['rata_kedip']:.0f}/mnt")
        self.rb_dekat.configure(text=str(r["total_dekat"]))

    def _mulai_dari_beranda(self):
        self.buka_halaman("Dashboard")
        if not self.monitor.ambil_data()["berjalan"]:
            self._toggle_monitoring()

    def _buat_dashboard(self):
        h = ctk.CTkScrollableFrame(self.isi, fg_color="transparent")
        self.halaman["Dashboard"] = h

        # judul dan tombol
        atas = ctk.CTkFrame(h, fg_color="transparent")
        atas.pack(fill="x", padx=24, pady=(20, 10))
        kiri = ctk.CTkFrame(atas, fg_color="transparent")
        kiri.pack(side="left")
        ctk.CTkLabel(kiri, text="Dashboard Monitoring", font=self.f_judul,text_color=TEKS).pack(anchor="w")
        self.lbl_status = ctk.CTkLabel(kiri, text="", font=self.f_kecil, text_color=TEKS_PUDAR)
        self.lbl_status.pack(anchor="w")
        self.btn_toggle = tombol_biru(atas, "Mulai monitoring", self._toggle_monitoring)
        self.btn_toggle.pack(side="right")
        tombol_garis(atas, "Kalibrasi jarak", self._kalibrasi).pack(side="right", padx=10)

        # kartu status
        self._baris_dash = ctk.CTkFrame(h, fg_color="transparent")
        self._baris_dash.pack(fill="x", padx=18, pady=6)
        ks1, self.k_mata, self.k_mata_ket = self._kartu_status(self._baris_dash, 0, "Status mata")
        ks2, self.k_kedip, self.k_kedip_ket = self._kartu_status(self._baris_dash, 1, "Kedipan")
        ks3, self.k_jarak, self.k_jarak_ket = self._kartu_status(self._baris_dash, 2, "Jarak ke layar")
        ks4, self.k_fatigue, self.k_fatigue_ket = self._kartu_status(self._baris_dash, 3, "Indikator fatigue")
        self._kartu_dash_atas = [ks1, ks2, ks3, ks4]
        susun_grid(self._baris_dash, self._kartu_dash_atas, 4, "kartu")

        # kamera + fatigue
        self._tengah_dash = ctk.CTkFrame(h, fg_color="transparent")
        self._tengah_dash.pack(fill="x", padx=18, pady=6)
        self._tengah_dash.grid_columnconfigure(0, weight=0)
        self._tengah_dash.grid_columnconfigure(1, weight=1)

        kam = buat_kartu(self._tengah_dash)
        kam.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(kam, text="Pemantauan langsung", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 8))
        self.label_kamera = ctk.CTkLabel(kam, text="Monitoring belum berjalan", image=self._kosong, text_color="white", width=LEBAR_KAMERA, height=TINGGI_KAMERA, corner_radius=12)
        self.label_kamera.pack(padx=18, pady=(0, 18))

        fat = buat_kartu(self._tengah_dash)
        fat.grid(row=0, column=1, padx=6, sticky="nsew")
        self._kartu_dash_tengah = [kam, fat]
        ctk.CTkLabel(fat, text="Indikator fatigue", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 0))
        self.lbl_fatigue = ctk.CTkLabel(fat, text="-", font=self.f_fatigue, text_color=TEKS)
        self.lbl_fatigue.pack(pady=(30, 6))
        self.lbl_pesan = ctk.CTkLabel(fat, text="", font=self.f_kecil, text_color=TEKS_PUDAR,wraplength=300, justify="center")
        self.lbl_pesan.pack(padx=18)
        ctk.CTkFrame(fat, fg_color=GARIS, height=1).pack(fill="x", padx=18, pady=(16, 10), side="bottom")
        baris_suara = ctk.CTkFrame(fat, fg_color="transparent")
        baris_suara.pack(fill="x", padx=18, pady=(0, 8), side="bottom")
        teks_suara = ctk.CTkFrame(baris_suara, fg_color="transparent")
        teks_suara.pack(side="left")
        ctk.CTkLabel(teks_suara, text="Suara peringatan", font=self.f_tebal, text_color=TEKS).pack(anchor="w")
        ctk.CTkLabel(teks_suara, text="Putar suara saat terlalu dekat atau lelah", font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w")
        self.switch_suara = ctk.CTkSwitch(baris_suara, text="", width=46, progress_color=BIRU, command=self._ubah_suara)
        self.switch_suara.select()     # awalnya menyala, bisa dimatikan agar hanya popup
        self.switch_suara.pack(side="right")

        baris_kunci = ctk.CTkFrame(fat, fg_color="transparent")
        baris_kunci.pack(fill="x", padx=18, pady=(0, 8), side="bottom")
        teks_kunci = ctk.CTkFrame(baris_kunci, fg_color="transparent")
        teks_kunci.pack(side="left")
        ctk.CTkLabel(teks_kunci, text="Kunci layar otomatis", font=self.f_tebal,text_color=TEKS).pack(anchor="w")
        ctk.CTkLabel(teks_kunci, text="Jika terlalu dekat melewati batas waktu",font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w")
        self.switch_kunci = ctk.CTkSwitch(baris_kunci, text="", width=46, progress_color=BIRU,command=self._ubah_kunci)
        self.switch_kunci.deselect()   # awalnya mati, sama dengan kondisi ScreenLocker
        self.switch_kunci.pack(side="right")

        # grafik, jarak, peringatan
        self._bawah_dash = ctk.CTkFrame(h, fg_color="transparent")
        self._bawah_dash.pack(fill="x", padx=18, pady=6)

        g = buat_kartu(self._bawah_dash)
        g.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(g, text="Kedip per menit", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 0))
        ctk.CTkLabel(g, text="60 detik terakhir, garis putus = batas minimum",font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(0, 8))
        self.canvas = tk.Canvas(g, width=LEBAR_GRAFIK, height=TINGGI_GRAFIK,bg="white", highlightthickness=0)
        self.canvas.pack(padx=18, pady=(0, 14))
        self._gambar_grafik()

        j = buat_kartu(self._bawah_dash)
        j.grid(row=0, column=1, padx=6, sticky="nsew")
        ctk.CTkLabel(j, text="Jarak ke layar", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 8))
        self.lbl_jarak = ctk.CTkLabel(j, text="-", font=self.f_besar, text_color=TEKS)
        self.lbl_jarak.pack()
        self.lbl_rasio = ctk.CTkLabel(j, text="", font=self.f_kecil, text_color=TEKS_PUDAR)
        self.lbl_rasio.pack(pady=(0, 10))
        self.progres_jarak = ctk.CTkProgressBar(j, width=190, height=10, fg_color=BIRU_MUDA,progress_color=BIRU)
        self.progres_jarak.set(0)
        self.progres_jarak.pack()
        self.lbl_sisa = ctk.CTkLabel(j, text="", font=self.f_kecil, text_color=AMBER)
        self.lbl_sisa.pack(pady=(10, 14))

        p = buat_kartu(self._bawah_dash)
        p.grid(row=0, column=2, padx=6, sticky="nsew")
        ctk.CTkLabel(p, text="Peringatan terbaru", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 8))
        self.lbl_peringatan = ctk.CTkLabel(p, text="Belum ada peringatan.", font=self.f_kecil,text_color=TEKS, justify="left", anchor="w",wraplength=260)
        self.lbl_peringatan.pack(anchor="w", padx=18, pady=(0, 14))
        self._kartu_dash_bawah = [g, j, p]
        susun_grid(self._bawah_dash, self._kartu_dash_bawah, 3, "b")
        ctk.CTkLabel(h, text="EyeGuard · indikator kelelahan mata, bukan diagnosis medis",font=self.f_kecil, text_color=TEKS_PUDAR).pack(pady=(10, 16))

    def _atur_responsif(self, event=None):
        """Ubah susunan grid Beranda & Dashboard otomatis saat Full Screen vs Split Screen."""
        if event is not None and event.widget is not self:
            return
        lebar = self.winfo_width()
        if lebar < 200:
            return
        sempit = lebar < 900
        if sempit == self._mode_sempit:
            return
        self._mode_sempit = sempit
        susun_grid(self._baris_beranda, self._kartu_beranda, 2 if sempit else 4, "beranda")
        susun_grid(self._baris_dash, self._kartu_dash_atas, 2 if sempit else 4, "kartu")
        susun_grid(self._bawah_dash, self._kartu_dash_bawah, 1 if sempit else 3, "b")
        # baris tengah: kamera + fatigue
        if sempit:
            susun_grid(self._tengah_dash, self._kartu_dash_tengah, 1, "tengah")
        else:
            self._tengah_dash.grid_columnconfigure(0, weight=0, uniform="")
            self._tengah_dash.grid_columnconfigure(1, weight=1, uniform="")
            self._kartu_dash_tengah[0].grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
            self._kartu_dash_tengah[1].grid(row=0, column=1, padx=6, pady=6, sticky="nsew")

    def _buat_halaman_lain(self):
        self._buat_beranda()
        self.halaman["Riwayat"] = HalamanRiwayat(self.isi, self)
        self.halaman["Pengaturan"] = HalamanPengaturan(self.isi, self.monitor)
        self.halaman["Premium"] = HalamanPremium(self.isi, self)

    def buka_halaman(self, nama):
        for f in self.halaman.values():
            f.pack_forget()
        self.halaman[nama].pack(fill="both", expand=True)
        if nama in ("Riwayat", "Pengaturan", "Premium"):
            self.halaman[nama].segarkan()   # muat ulang data dari database
        elif nama == "Beranda":
            self.segarkan_beranda()
        for n, tombol in self.tombol_nav.items():
            if n == nama:
                tombol.configure(fg_color=BIRU, text_color="white", hover_color=BIRU)
            else:
                tombol.configure(fg_color="transparent", text_color=TEKS_PUDAR,hover_color=BIRU_MUDA)

    # akun
    def _klik_akun(self):
        if self.pengguna is None:
            self.panel_login.tampilkan()
        else:
            self._logout()

    def _butuh_login(self, lanjut):
        if self.pengguna is not None:
            lanjut()
        else:
            if self.state() == "withdrawn":
                self._tampilkan()
            self.panel_login.tampilkan(setelah_masuk=lanjut)

    def _login_berhasil(self, pengguna, lanjut):
        self.pengguna = pengguna
        database.simpan_sesi_login(pengguna["id"])
        self._segarkan_status_premium()
        self.segarkan_beranda()
        self.halaman["Riwayat"].segarkan()
        self.halaman["Premium"].segarkan()
        if lanjut is not None:
            lanjut()

    def _segarkan_status_premium(self):
        if self.pengguna is not None:
            info = database.info_premium(self.pengguna["id"])
            self.pengguna.update(info)
        self._perbarui_navbar_akun()

    def _perbarui_navbar_akun(self):
        if self.pengguna is None:
            self.lbl_akun.configure(text="")
            self.btn_akun.configure(text="Masuk", text_color=BIRU)
        else:
            if self.pengguna.get("premium_aktif"):
                status = "Premium"
            else:
                status = f"{self.pengguna.get('sisa_gratis', database.KUOTA_SESI_GRATIS)}/{database.KUOTA_SESI_GRATIS} gratis"
            self.lbl_akun.configure(text=f"Halo, {self.pengguna['nama'].split()[0]}  ·  {status}")
            self.btn_akun.configure(text="Keluar", text_color=MERAH)

    def _logout(self):
        if not messagebox.askyesno("Konfirmasi Keluar", "Apakah kamu yakin ingin keluar dari akun ini?"):
            return
        if self.monitor.ambil_data()["berjalan"]:
            self.monitor.berhenti()
            self.riwayat_kedip.clear()
            self._gambar_grafik()
        self.pengguna = None
        database.hapus_sesi_login()
        self._perbarui_navbar_akun()
        self.halaman["Premium"].segarkan()
        self.halaman["Riwayat"].segarkan()
        self.segarkan_beranda()
        self._tampil_pesan("Kamu sudah keluar.", TEKS_PUDAR)

    # aksi tombol
    def _toggle_monitoring(self):
        if self._sedang_mulai:
            return
        if self.monitor.ambil_data()["berjalan"]:
            self.monitor.berhenti()
            self.riwayat_kedip.clear()
            self._gambar_grafik()
            return
        self._butuh_login(self._mulai_monitoring_sekarang)

    def _mulai_monitoring_sekarang(self):
        if self._sedang_mulai or self.pengguna is None:
            return
        uid = self.pengguna["id"]
        if not database.boleh_monitoring(uid):
            self._tampil_pesan("Kuota 5 sesi gratis habis. Beli premium untuk melanjutkan.", MERAH)
            self.buka_halaman("Premium")
            return
        self._sedang_mulai = True
        self.btn_toggle.configure(state="disabled", text="Menghubungkan...")
        self._tampil_pesan("Menghubungkan ke kamera...", BIRU)

        def _buka_kamera():
            ok = self.monitor.mulai(pengguna_id=uid)
            self.after(0, lambda: self._selesai_mulai(ok, uid))

        threading.Thread(target=_buka_kamera, daemon=True).start()

    def _selesai_mulai(self, ok, uid):
        self._sedang_mulai = False
        self.btn_toggle.configure(state="normal")
        if not ok:
            self.btn_toggle.configure(text="Mulai monitoring")
            self._tampil_pesan("Gagal memulai monitoring. Pastikan webcam tersedia dan tidak dipakai aplikasi lain.")
            return
        if self.pengguna is not None and self.pengguna["id"] == uid and not self.pengguna.get("premium_aktif"):
            database.pakai_sesi(uid)
            self._segarkan_status_premium()

    def _kalibrasi(self):
        self._butuh_login(self._kalibrasi_sekarang)

    def _kalibrasi_sekarang(self):
        if self.monitor.ambil_data()["berjalan"]:
            self.monitor.kalibrasi()
            self._tampil_pesan("Kalibrasi jarak dimulai. Duduk normal dan hadap layar.", BIRU)
        else:
            self._tampil_pesan("Mulai monitoring dulu, baru kalibrasi jarak")

    def _ubah_kunci(self):
        aktif = bool(self.switch_kunci.get())
        if aktif != self.monitor.kunci.aktif:
            self.monitor.ubah_kunci()

    def _ubah_suara(self):
        sound_alert.set_aktif(bool(self.switch_suara.get()))

    def _tampil_pesan(self, teks, warna=MERAH):
        self._pesan_sampai = time.time() + 4
        self._set(self.lbl_status, teks, warna)

    # jendela dan tray
    def sembunyikan(self):
        self.withdraw()
        self.tray.notifikasi("EyeGuard tetap berjalan di latar belakang.")

    def _tampilkan(self):
        self.deiconify()
        self.lift()
        self.focus_force()

    def _tutup(self):
        if self._job is not None:
            self.after_cancel(self._job)
        self.popup.tutup()
        self.monitor.berhenti()
        self.tray.berhenti()
        self.destroy()

    def _proses_antrian(self):
        while not self.antrian.empty():
            perintah = self.antrian.get_nowait()
            if perintah == "buka":
                self._tampilkan()
            elif perintah == "toggle":
                self._toggle_monitoring()
            elif perintah == "keluar":
                self._tutup()
                return True
        return False

    # perbarui tampilan
    def _set(self, label, teks, warna=None):
        kunci = (teks, warna)
        if getattr(label, "_nilai_terakhir", None) == kunci:
            return
        label._nilai_terakhir = kunci
        if warna:
            label.configure(text=teks, text_color=warna)
        else:
            label.configure(text=teks)

    def _status_jarak(self, d, jalan, ada):
        if not jalan:
            return "-", TEKS, "Belum berjalan", 0
        if not ada:
            return "-", TEKS, "Wajah tidak terdeteksi", 0
        if not d["sudah_kalibrasi"]:
            return "Belum kalibrasi", AMBER, "Tekan Kalibrasi jarak", 0
        progres = min(d["rasio"] / 1.5, 1)
        ket = f"{d['rasio']:.2f}x · batas {config.RASIO_TERLALU_DEKAT:.2f}x"
        if d["terlalu_dekat"]:
            return "Terlalu dekat", MERAH, ket, progres
        return "Normal", HIJAU, ket, progres

    def _segarkan(self):
        if self._proses_antrian():
            return   # aplikasi sudah ditutup lewat menu tray

        d = self.monitor.ambil_data()
        jalan = d["berjalan"]
        ada = jalan and d["wajah"]
        tersembunyi = self.state() == "withdrawn"

        if not tersembunyi:
            self._segarkan_atas(d, jalan, ada)
            self._segarkan_kamera(jalan)
            self._segarkan_bawah(d, jalan, ada)

        self.popup.perbarui(d, ada)
        self._job = self.after(250 if tersembunyi else 40, self._segarkan)

    def _segarkan_atas(self, d, jalan, ada):
        # Status monitoring + tombol
        if time.time() >= self._pesan_sampai:
            if jalan:
                menit, detik = divmod(d["durasi"], 60)
                self._set(self.lbl_status, f"●  Monitoring aktif · berjalan {menit:02d}:{detik:02d}", HIJAU)
            else:
                self._set(self.lbl_status, "●  Monitoring belum berjalan", TEKS_PUDAR)
        if not self._sedang_mulai:
            teks_tombol = "Hentikan monitoring" if jalan else "Mulai monitoring"
            if self.btn_toggle.cget("text") != teks_tombol:
                self.btn_toggle.configure(text=teks_tombol)

        # Kartu mata
        if ada:
            tertutup = d["tertutup"]
            self._set(self.k_mata, "Tertutup" if tertutup else "Terbuka", MERAH if tertutup else HIJAU)
            self._set(self.k_mata_ket, f"EAR {d['ear']:.2f} · Pandangan: {d['arah_pandang']}")
        else:
            self._set(self.k_mata, "-", TEKS)
            self._set(self.k_mata_ket, "Wajah tidak terdeteksi" if jalan else "Belum berjalan")

        # Kartu kedip
        if jalan:
            self._set(self.k_kedip, f"{d['kedip_per_menit']:.0f}", TEKS)
            self._set(self.k_kedip_ket, f"per menit · total {d['kedip']}")
        else:
            self._set(self.k_kedip, "-", TEKS)
            self._set(self.k_kedip_ket, "Belum berjalan")

        # Kartu jarak
        judul, warna, ket, _ = self._status_jarak(d, jalan, ada)
        self._set(self.k_jarak, judul, warna)
        self._set(self.k_jarak_ket, ket)

        # Kartu fatigue
        if jalan:
            status = d["fatigue"]
            self._set(self.k_fatigue, NAMA_FATIGUE.get(status, status), WARNA_FATIGUE.get(status, TEKS_PUDAR))
            self._set(self.k_fatigue_ket, KET_FATIGUE.get(status, ""))
        else:
            self._set(self.k_fatigue, "-", TEKS)
            self._set(self.k_fatigue_ket, "Belum berjalan")

    def _segarkan_kamera(self, jalan):
        frame = self.monitor.ambil_frame() if jalan else None
        if frame is None:
            if self._kamera_hidup:
                self.label_kamera.configure(image=self._kosong, text="Monitoring belum berjalan")
                self._kamera_hidup = False
            return
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        gambar = Image.fromarray(rgb).resize((LEBAR_KAMERA, TINGGI_KAMERA))
        self._gambar = ctk.CTkImage(light_image=gambar, size=(LEBAR_KAMERA, TINGGI_KAMERA))
        self.label_kamera.configure(image=self._gambar, text="")
        self._kamera_hidup = True

    def _segarkan_bawah(self, d, jalan, ada):
        # Panel fatigue besar
        if jalan:
            status = d["fatigue"]
            self._set(self.lbl_fatigue, NAMA_FATIGUE.get(status, status), WARNA_FATIGUE.get(status, TEKS_PUDAR))
            self._set(self.lbl_pesan, PESAN_FATIGUE.get(status, ""))
        else:
            self._set(self.lbl_fatigue, "-", TEKS)
            self._set(self.lbl_pesan, "Mulai monitoring untuk melihat indikator fatigue.")

        # Grafik kedip: 1 sampel per detik
        if ada and time.time() - self._sampel_terakhir >= 1:
            self.riwayat_kedip.append(d["kedip_per_menit"])
            self._sampel_terakhir = time.time()
            self._gambar_grafik()

        # Jarak
        judul, warna, ket, progres = self._status_jarak(d, jalan, ada)
        self._set(self.lbl_jarak, judul, warna)
        self._set(self.lbl_rasio, ket)
        kunci = (round(progres, 2), judul)
        if self._progres_terakhir != kunci:
            self._progres_terakhir = kunci
            self.progres_jarak.configure(progress_color=MERAH if judul == "Terlalu dekat" else BIRU)
            self.progres_jarak.set(progres)
        sisa = d["sisa_kunci"] if ada else None
        self._set(self.lbl_sisa, f"Kunci layar dalam {sisa:.0f} dtk" if sisa is not None else "")

        # Peringatan
        daftar = self.monitor.ambil_peringatan()[-5:]
        teks = "\n".join(f"{jam}   {pesan}" for jam, pesan in reversed(daftar))
        self._set(self.lbl_peringatan, teks or "Belum ada peringatan.")

    def _gambar_grafik(self):
        c = self.canvas
        c.delete("all")
        w, h = LEBAR_GRAFIK, TINGGI_GRAFIK
        nilai = list(self.riwayat_kedip)
        puncak = max(20, max(nilai, default=0) * 1.1)

        def y(v):
            return h - 8 - (v / puncak) * (h - 16)

        batas = y(config.KEDIP_MIN_PER_MENIT)
        c.create_line(0, batas, w, batas, fill=MERAH, dash=(5, 4))
        if len(nilai) >= 2:
            langkah = w / (len(nilai) - 1)
            titik = []
            for i, v in enumerate(nilai):
                titik += [i * langkah, y(v)]
            c.create_line(*titik, fill=BIRU, width=3, smooth=True)