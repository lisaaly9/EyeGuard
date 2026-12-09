import csv
import threading
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import config
from core import ai_analyzer
from data import database
from ui.tema import (BIRU, BIRU_MUDA, GARIS, MERAH, NAMA_FATIGUE, TEKS, TEKS_PUDAR, WARNA_FATIGUE, buat_font, buat_kartu, format_durasi, format_waktu, susun_grid, tombol_biru, tombol_garis)

LEBAR_GRAFIK, TINGGI_GRAFIK = 1040, 185
KOLOM = [("Waktu mulai", 3), ("Durasi", 2), ("Kedip/menit", 2), ("Terlalu dekat", 2), ("Fatigue", 2), ("", 1)]

class HalamanRiwayat(ctk.CTkScrollableFrame):
    def __init__(self, master, dash=None):
        super().__init__(master, fg_color="transparent")
        self.dash = dash
        self.f_judul, self.f_besar, self.f_fatigue, self.f_tebal, self.f_kecil = buat_font()
        self.stat = {}
        self._buat()

    def _buat(self):
        ctk.CTkLabel(self, text="Riwayat Monitoring", font=self.f_judul, text_color=TEKS).pack(anchor="w", padx=24, pady=(20, 0))
        ctk.CTkLabel(self, text="Ringkasan semua sesi monitoring yang tersimpan di komputer ini.", font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=24, pady=(0, 10))

        # ringkasan
        self._baris_stat = ctk.CTkFrame(self, fg_color="transparent")
        self._baris_stat.pack(fill="x", padx=18, pady=6)
        daftar = [
            ("sesi", "Total sesi", "Semua sesi tersimpan"),
            ("waktu", "Total waktu", "Akumulasi durasi aktif"),
            ("kedip", "Rata-rata kedip per menit", f"Batas ideal >= {config.KEDIP_MIN_PER_MENIT}/mnt"),
            ("dekat", "Kali terlalu dekat", "Jaga jarak 50-60 cm"),
        ]
        self.stat_sub = {}
        self._kartu_stat = []
        self._mode_stat = None
        self._sesi_terakhir = []
        for i, (kunci, judul, sub) in enumerate(daftar):
            k = buat_kartu(self._baris_stat)
            ctk.CTkLabel(k, text=judul, font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(14, 0))
            nilai = ctk.CTkLabel(k, text="-", font=self.f_besar, text_color=TEKS)
            nilai.pack(anchor="w", padx=18, pady=(2, 0))
            lbl_sub = ctk.CTkLabel(k, text=sub, font=("Segoe UI", 10), text_color="#94A3B8")
            lbl_sub.pack(anchor="w", padx=18, pady=(0, 12))
            self.stat[kunci] = nilai
            self.stat_sub[kunci] = lbl_sub
            self._kartu_stat.append(k)
        susun_grid(self._baris_stat, self._kartu_stat, 4, "stat")
        self._baris_stat.bind("<Configure>", self._atur_responsif)

        # analisis AI & ekspor (fitur premium)
        ai = buat_kartu(self)
        ai.pack(fill="x", padx=24, pady=8)
        atas_ai = ctk.CTkFrame(ai, fg_color="transparent")
        atas_ai.pack(fill="x", padx=18, pady=(14, 8))
        ctk.CTkLabel(atas_ai, text="Analisis AI Kebiasaan Mata",
                     font=self.f_tebal, text_color=TEKS).pack(side="left")
        self.badge_ai = ctk.CTkLabel(
            atas_ai, text="Premium", font=("Segoe UI", 10, "bold"),
            fg_color="#DBEAFE", text_color=BIRU, corner_radius=10, padx=10, pady=3,
        )
        self.badge_ai.pack(side="left", padx=(10, 0))
        tombol_garis(atas_ai, "Ekspor CSV", self._ekspor_csv).pack(side="right")
        self.btn_ai = tombol_biru(atas_ai, "Analisis dengan AI", self._jalankan_ai)
        self.btn_ai.pack(side="right", padx=(0, 8))

        self.lbl_ai = ctk.CTkTextbox(
            ai,
            height=215,
            font=self.f_kecil,
            text_color=TEKS_PUDAR,
            fg_color="#F8FAFC",
            border_width=1,
            border_color="#E2E8F0",
            corner_radius=10,
            wrap="word",
        )
        self.lbl_ai.pack(fill="x", padx=18, pady=(0, 14))
        self._set_teks_ai(
            "Tekan 'Analisis dengan AI' untuk mendapatkan ringkasan kebiasaan layar dan rekomendasi personal.",
            TEKS_PUDAR,
        )

        # grafik
        g = buat_kartu(self)
        g.pack(fill="x", padx=24, pady=8)
        ctk.CTkLabel(g, text="Kedip per menit tiap sesi", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 0))
        ctk.CTkLabel(g, text="10 sesi terakhir  ·  Biru = normal, Merah lembut = di bawah batas minimum", font=self.f_kecil, text_color=TEKS_PUDAR).pack(anchor="w", padx=18, pady=(0, 8))
        self.canvas = tk.Canvas(g, width=LEBAR_GRAFIK, height=TINGGI_GRAFIK, bg="#F8FAFC", highlightthickness=1, highlightbackground="#E2E8F0")
        self.canvas.pack(fill="x", padx=18, pady=(0, 14))
        self.canvas.bind("<Configure>", lambda e: self._gambar_grafik(self._sesi_terakhir))

        # tabel riwayat
        t = buat_kartu(self)
        t.pack(fill="x", padx=24, pady=8)
        ctk.CTkLabel(t, text="Sesi terakhir", font=self.f_tebal, text_color=TEKS).pack(anchor="w", padx=18, pady=(14, 6))
        self.tabel = ctk.CTkFrame(t, fg_color="transparent")
        self.tabel.pack(fill="x", padx=18, pady=(0, 14))

        # detail peringatan
        d = buat_kartu(self)
        d.pack(fill="x", padx=24, pady=8)
        self.lbl_detail_judul = ctk.CTkLabel(d, text="Peringatan sesi", font=self.f_tebal, text_color=TEKS)
        self.lbl_detail_judul.pack(anchor="w", padx=18, pady=(14, 6))
        self.lbl_detail = ctk.CTkLabel(d, text="", font=self.f_kecil, text_color=TEKS, justify="left", anchor="w", wraplength=760)
        self.lbl_detail.pack(anchor="w", padx=18, pady=(0, 14))

        ctk.CTkLabel(self, text="EyeGuard · indikator kelelahan mata, bukan diagnosis medis", font=self.f_kecil, text_color=TEKS_PUDAR).pack(pady=(8, 16))

    # aksi
    def _atur_responsif(self, event=None):
        lebar = event.width if event is not None else self._baris_stat.winfo_width()
        if lebar < 100:
            return
        kolom = 2 if lebar < 820 else 4
        if kolom != self._mode_stat:
            self._mode_stat = kolom
            susun_grid(self._baris_stat, self._kartu_stat, kolom, "stat")

    def _set_teks_ai(self, teks, warna=TEKS):
        self.lbl_ai.configure(state="normal", text_color=warna)
        self.lbl_ai.delete("1.0", "end")
        self.lbl_ai.insert("1.0", teks)
        self.lbl_ai.configure(state="disabled")

    def segarkan(self):
        if self.dash is not None and self.dash.pengguna is None:
            for lbl in self.stat.values():
                lbl.configure(text="-")
            self.canvas.delete("all")
            self.canvas.create_text(
                LEBAR_GRAFIK / 2, TINGGI_GRAFIK / 2,
                text="Masuk dulu untuk melihat riwayat monitoring milikmu",
                fill=TEKS_PUDAR, font=("Segoe UI", 11),
            )
            for w in self.tabel.winfo_children():
                w.destroy()
            ctk.CTkLabel(
                self.tabel, text="Masuk dulu untuk melihat riwayat monitoring milikmu.",
                font=self.f_kecil, text_color=TEKS_PUDAR,
            ).pack(anchor="w", pady=(6, 8))
            tombol_biru(
                self.tabel, "Masuk",
                lambda: self.dash.panel_login.tampilkan(setelah_masuk=self.segarkan),
            ).pack(anchor="w", pady=(0, 6))
            self._tampil_detail(None)
            self.badge_ai.configure(text="Premium")
            self._set_teks_ai(
                "Masuk dulu untuk menggunakan Analisis AI dan Ekspor CSV.",
                TEKS_PUDAR,
            )
            return

        uid = self.dash.pengguna["id"] if self.dash is not None else None
        try:
            total = database.ringkasan_total(uid)
            riwayat = database.ambil_riwayat(20, pengguna_id=uid)
        except Exception:
            self._tampil_error()
            return

        self.stat["sesi"].configure(text=str(total["jumlah_sesi"]), text_color=TEKS)
        self.stat["waktu"].configure(text=format_durasi(total["total_durasi"]), text_color=TEKS)
        self.stat["kedip"].configure(text=f"{total['rata_kedip']:.0f}", text_color=TEKS)
        warna_dekat = MERAH if total["total_dekat"] > 0 else TEKS
        self.stat["dekat"].configure(text=str(total["total_dekat"]), text_color=warna_dekat)
        self.stat_sub["dekat"].configure(
            text="Perlu jaga jarak 50-60 cm" if total["total_dekat"] > 0 else "Jarak pandang aman",
            text_color=MERAH if total["total_dekat"] > 0 else "#94A3B8",
        )
        self.badge_ai.configure(text="Premium")

        self._gambar_grafik(riwayat[:10][::-1])   # urut dari yang paling lama
        self._isi_tabel(riwayat)
        self._tampil_detail(None)
        self._set_teks_ai(
            "Tekan 'Analisis dengan AI' untuk mendapatkan ringkasan kebiasaan layar dan rekomendasi personal.",
            TEKS_PUDAR,
        )

    def _cek_premium(self):
        if self.dash is None or self.dash.pengguna is None:
            if self.dash is not None:
                self.dash.panel_login.tampilkan(setelah_masuk=self.segarkan)
            return False
        info = database.info_premium(self.dash.pengguna["id"])
        if not info["premium_aktif"]:
            self._set_teks_ai(
                "Fitur Analisis AI & Ekspor CSV khusus pengguna Premium. Buka halaman Premium untuk mengaktifkan.",
                MERAH,
            )
            self.dash.buka_halaman("Premium")
            return False
        return True

    def _jalankan_ai(self):
        if not self._cek_premium():
            return
        uid = self.dash.pengguna["id"]
        self.btn_ai.configure(state="disabled", text="Menganalisis...")
        self._set_teks_ai("Sedang menganalisis riwayat monitoringmu...", BIRU)

        def _proses():
            total = database.ringkasan_total(uid)
            riwayat = database.ambil_riwayat(20, pengguna_id=uid)
            sumber, hasil = ai_analyzer.analisis_riwayat(total, riwayat)
            self.after(0, lambda: self._tampil_hasil_ai(sumber, hasil))

        threading.Thread(target=_proses, daemon=True).start()

    def _tampil_hasil_ai(self, sumber, hasil):
        self.btn_ai.configure(state="normal", text="Analisis dengan AI")
        self.badge_ai.configure(text=f"Sumber: {sumber}")
        self._set_teks_ai(f"[{sumber}]\n{hasil}", TEKS)

    def _ekspor_csv(self):
        if not self._cek_premium():
            return
        uid = self.dash.pengguna["id"]
        riwayat = database.ambil_riwayat(200, pengguna_id=uid)
        if not riwayat:
            self._set_teks_ai("Belum ada data riwayat untuk diekspor.", MERAH)
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("File CSV (Excel)", "*.csv")],
            initialfile="riwayat_eyeguard.csv",
            title="Simpan Laporan Riwayat EyeGuard",
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Waktu Mulai", "Waktu Selesai", "Durasi (detik)", "Total Kedip",
                             "Kedip/Menit", "Kali Terlalu Dekat", "Kali Dikunci", "Status Fatigue"])
            for s in riwayat:
                writer.writerow([
                    s["waktu_mulai"], s["waktu_selesai"], s["durasi_detik"], s["total_kedip"],
                    f"{s['kedip_per_menit']:.1f}", s["kali_terlalu_dekat"], s["kali_dikunci"],
                    s["status_fatigue"],
                ])
        self._set_teks_ai(f"Laporan berhasil diekspor ke: {path}", BIRU)

    def _tampil_error(self):
        for lbl in self.stat.values():
            lbl.configure(text="-")
        self.canvas.delete("all")
        for w in self.tabel.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.tabel, text="Data riwayat tidak dapat dimuat. Coba buka halaman ini lagi.", font=self.f_kecil, text_color=MERAH).pack(anchor="w", pady=8)

    def _isi_tabel(self, riwayat):
        for w in self.tabel.winfo_children():
            w.destroy()
        for i, (_, bobot) in enumerate(KOLOM):
            self.tabel.grid_columnconfigure(i, weight=bobot, uniform="kol")
        for i, (judul, _) in enumerate(KOLOM):
            ctk.CTkLabel(self.tabel, text=judul, font=self.f_kecil, text_color=TEKS_PUDAR, anchor="w").grid(row=0, column=i, sticky="w", pady=(0, 6))

        if not riwayat:
            ctk.CTkLabel(self.tabel, text="Belum ada riwayat. Mulai monitoring pertamamu.", font=self.f_kecil, text_color=TEKS_PUDAR ).grid(row=1, column=0, columnspan=len(KOLOM), sticky="w", pady=10)
            return

        for n, s in enumerate(riwayat, start=1):
            status = s["status_fatigue"] or "-"
            sel = [format_waktu(s["waktu_mulai"]), format_durasi(s["durasi_detik"]),f"{s['kedip_per_menit']:.0f}", str(s["kali_terlalu_dekat"]),NAMA_FATIGUE.get(status, status)]
            for i, teks in enumerate(sel):
                warna = WARNA_FATIGUE.get(status, TEKS) if i == 4 else TEKS
                ctk.CTkLabel(self.tabel, text=teks, font=self.f_kecil, text_color=warna,anchor="w").grid(row=n, column=i, sticky="w", pady=4)
            ctk.CTkButton(self.tabel, text="Lihat", width=56, height=28, corner_radius=8,fg_color=BIRU_MUDA, text_color=BIRU, hover_color="#D3E2FF",command=lambda x=s: self._tampil_detail(x)).grid(row=n, column=5, sticky="e", pady=4)

    def _tampil_detail(self, sesi):
        if sesi is None:
            self.lbl_detail_judul.configure(text="Peringatan sesi")
            self.lbl_detail.configure(text="Klik tombol Lihat pada salah satu sesi di atas.")
            return
        try:
            daftar = database.ambil_peringatan(sesi["id"])
        except Exception:
            self.lbl_detail.configure(text="Peringatan sesi ini tidak dapat dimuat.")
            return
        teks = "\n".join(f"{p['waktu']}   {p['pesan']}" for p in daftar)
        self.lbl_detail_judul.configure(text=f"Peringatan sesi {format_waktu(sesi['waktu_mulai'])}")
        self.lbl_detail.configure(text=teks or "Tidak ada peringatan pada sesi ini.")

    def _gambar_grafik(self, sesi):
        self._sesi_terakhir = sesi
        c = self.canvas
        c.delete("all")
        w = max(320, c.winfo_width())
        h = TINGGI_GRAFIK
        if not sesi:
            c.create_text(w / 2, h / 2, text="Belum ada data untuk ditampilkan",fill=TEKS_PUDAR, font=("Segoe UI", 11))
            return

        kiri, kanan, bawah, atas = 18, 18, 28, 22
        nilai = [s["kedip_per_menit"] for s in sesi]
        puncak = max(20, max(nilai) * 1.18)
        tinggi_area = h - bawah - atas

        def y(v):
            return h - bawah - (v / puncak) * tinggi_area

        c.create_line(kiri, h - bawah, w - kanan, h - bawah, fill=GARIS)
        batas = y(config.KEDIP_MIN_PER_MENIT)
        c.create_line(kiri, batas, w - kanan, batas, fill="#94A3B8", dash=(5, 4))
        c.create_text(w - kanan - 4, batas - 8, text=f"Min: {config.KEDIP_MIN_PER_MENIT}/mnt", fill=TEKS_PUDAR, font=("Segoe UI", 8), anchor="e")

        langkah = (w - kiri - kanan) / len(sesi)
        lebar_bar = min(64, langkah * 0.55)
        for i, s in enumerate(sesi):
            tengah = kiri + langkah * (i + 0.5)
            v = s["kedip_per_menit"]
            warna_bar = BIRU if v >= config.KEDIP_MIN_PER_MENIT else "#F87171"
            c.create_rectangle(tengah - lebar_bar / 2, y(v), tengah + lebar_bar / 2, h - bawah, fill=warna_bar, outline="")
            c.create_text(tengah, y(v) - 10, text=f"{v:.0f}", fill=TEKS, font=("Segoe UI", 10, "bold"))
            c.create_text(tengah, h - bawah + 14, text=format_waktu(s["waktu_mulai"])[:5], fill=TEKS_PUDAR, font=("Segoe UI", 9))
