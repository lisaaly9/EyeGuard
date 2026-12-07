# EyeGuard

Aplikasi desktop Windows untuk memantau kondisi mata dan jarak pengguna ke layar
menggunakan webcam. EyeGuard berjalan di latar belakang lewat system tray, memberi
peringatan, dan dapat mengunci layar otomatis saat pengguna duduk terlalu dekat.

# Video Presentasi
[![Video presentasi EyeGuard](https://img.youtube.com/vi/mNdickXQzMc/hqdefault.jpg)](https://www.youtube.com/watch?v=mNdickXQzMc)

[Tonton video presentasi EyeGuard di YouTube](https://www.youtube.com/watch?v=mNdickXQzMc)

> Indikator kelelahan mata, bukan alat diagnosis medis.

## Fitur Utama

- Registrasi, login, dan logout akun pengguna (password di-hash dengan PBKDF2-SHA256)
- Deteksi wajah, landmark mata, dan iris secara real-time (MediaPipe Face Mesh)
- Status mata terbuka/tertutup dan penghitung kedip (Eye Aspect Ratio / EAR)
- Deteksi arah pandangan mata (Kiri, Tengah, Kanan)
- Estimasi jarak wajah ke layar dengan kalibrasi tersimpan per akun
- Pop-up peringatan dengan suara saat terlalu dekat
- Timer dan kunci layar otomatis Windows
- Indikator fatigue berbasis aturan: Normal, Lelah, Mengantuk
- Dashboard (CustomTkinter) dengan kamera langsung, kartu status, dan grafik kedip
- Berjalan di latar belakang lewat system tray
- Riwayat sesi, grafik, dan detail peringatan terpisah per akun (SQLite)
- Pengaturan threshold yang tersimpan dan langsung berlaku
- Kuota 5 sesi monitoring gratis dan akses Premium (1 Minggu / 1 Bulan) via Midtrans
- Fitur Premium: monitoring tanpa batas sesi, Analisis AI Riwayat & Skor Kebiasaan Layar (siap pakai secara offline), dan Ekspor Laporan CSV

## Teknologi

Python 3.11, OpenCV, MediaPipe, NumPy, CustomTkinter, pystray, Pillow, SQLite, Requests, Midtrans Snap API.

## Cara Menjalankan (Pengembangan)

1. Pasang Python 3.11 (MediaPipe belum cocok dengan Python yang lebih baru).
2. Buka terminal di folder proyek, lalu buat dan aktifkan virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Pasang library:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Jalankan aplikasi:

   ```powershell
   python main.py
   ```

## Pembayaran (Konfigurasi Pengembang)

Bagian ini hanya untuk pengaturan di sisi pengembang (pengguna akhir tidak perlu mengatur file ini).
Buat file `.env` di folder utama proyek berisi Server Key Midtrans:

```env
MIDTRANS_MODE=sandbox
MIDTRANS_SERVER_KEY=SB-Mid-server-xxxxxxxxxxxxxxxx
```

## Cara Memakai

1. Buka aplikasi, lalu klik **Masuk** (atau daftar akun baru terlebih dahulu).
2. Buka halaman **Dashboard** dan tekan **Mulai monitoring** (akun gratis mendapat 5 sesi; akun Premium tanpa batas).
3. Duduk di jarak yang nyaman, lalu tekan **Kalibrasi jarak** (hasil kalibrasi otomatis disimpan untuk akunmu).
4. Nyalakan switch **Kunci layar otomatis** jika ingin layar Windows terkunci saat terlalu dekat melewati batas waktu.
5. Tombol `X` hanya menyembunyikan jendela ke system tray agar monitoring tetap berjalan. Pilih **Keluar** di menu tray untuk menutup aplikasi sepenuhnya.
6. Atur batas sensitivitas di halaman **Pengaturan**, lihat catatan sesi serta gunakan Analisis AI / Ekspor CSV di halaman **Riwayat**, dan kelola paket di halaman **Premium**.

## Struktur Folder

```text
main.py        # Entry point aplikasi
config.py      # Nilai default threshold dan konfigurasi
core/          # Kamera, FaceDetector, EyeAnalyzer, Distance, Gaze, Fatigue, Monitor, ScreenLock, Payment, AI Analyzer
data/          # Database SQLite (database.py, schema.sql)
ui/            # Antarmuka CustomTkinter (Dashboard, Login, Riwayat, Pengaturan, Premium, Popup, Tray)
docs/          # Dokumen SRS, SDD, Draw.io, Black Box, White Box Testing, dan laporan progres
```

## Pengujian Otomatis

Jalankan seluruh test white box dengan perintah:

```powershell
.\.venv\Scripts\python.exe -m pytest docs\white_box_testing -v
```

## Catatan

- Video webcam diproses langsung di memori dan tidak disimpan. Yang disimpan ke database hanya angka ringkasan sesi.
- Hasil deteksi dipengaruhi pencahayaan, posisi wajah, dan kualitas kamera.
