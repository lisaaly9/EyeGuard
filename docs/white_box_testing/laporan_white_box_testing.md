# Laporan White Box Testing - EyeGuard

## 1. Pendahuluan
EyeGuard adalah aplikasi desktop Python untuk memantau kondisi mata dan jarak pengguna ke layar menggunakan webcam. Aplikasi ini memiliki modul inti untuk deteksi mata, estimasi jarak, deteksi fatigue, penguncian layar, penyimpanan data SQLite, integrasi pembayaran Midtrans, serta antarmuka desktop berbasis CustomTkinter.

Laporan ini disusun berdasarkan analisis langsung terhadap source code asli proyek EyeGuard pada folder kerja `D:\ITK\Semester 5\IPPL\EyeGuard\eyeguard`. Audit final ini memeriksa ulang folder `white_box_testing`, test case, perhitungan Cyclomatic Complexity, Statement Coverage, Branch Coverage, dan hasil eksekusi pytest terbaru. Source code utama EyeGuard **tidak diubah**; perbaikan dilakukan pada test case dan dokumen laporan.

## 2. Tujuan Pengujian
Tujuan pengujian ini adalah:

1. Mengetahui apakah struktur kode program EyeGuard berjalan dengan benar berdasarkan logika internal program.
2. Memastikan test case white box sesuai dengan implementasi aktual source code.
3. Mengidentifikasi percabangan, kondisi, perulangan, dan fungsi yang berisiko menimbulkan kesalahan.
4. Mengukur cakupan pengujian menggunakan Statement Coverage dan Branch Coverage dari hasil eksekusi nyata.
5. Mendokumentasikan temuan bug, risiko, keterbatasan, dan hasil aktual secara jujur.

## 3. Metode White Box Testing
Metode yang digunakan:

- **Analisis kode statis**: membaca file Python proyek, memetakan fungsi, percabangan, kondisi, perulangan, dan dependensi.
- **Statement Coverage**: diambil dari `coverage.py`/pytest-cov (`num_statements`, `covered_lines`, `missing_lines`, `percent_statements_covered`).
- **Branch Coverage**: diambil dari `coverage.py`/pytest-cov dengan `--cov-branch` (`num_branches`, `covered_branches`, `missing_branches`, `num_partial_branches`, `percent_branches_covered`).
- **Condition/Decision Analysis**: menganalisis kondisi penting pada EAR, smoothing, fatigue, jarak, gaze, screen lock, validasi database, dan pembayaran.
- **Path Testing (terbatas)**: memilih jalur penting pada fungsi bercabang, seperti sukses/gagal validasi, kamera gagal, status fatigue, throttle peringatan, dan status pembayaran.
- **Cyclomatic Complexity (CC)**: dihitung menggunakan **Radon 6.0.1** (`radon cc config.py main.py core data ui -s -j`).

### Metode perhitungan Cyclomatic Complexity
Perhitungan CC menggunakan Radon dengan metrik McCabe cyclomatic complexity. Nilai yang dilaporkan adalah CC Radon untuk blok bertipe `function` dan `method` (kelas tidak dihitung sebagai fungsi). Ambang pengelompokan yang digunakan dalam laporan ini:

- **Rendah/Sederhana**: CC 1-3
- **Menengah**: CC 4-5
- **Tinggi**: CC >= 6

Hasil Radon adalah indikator kompleksitas kontrol alur, bukan bukti formal semua jalur independen telah diuji.

## 4. Lingkup Pengujian
### File Python yang dianalisis
Total 23 file Python proyek (di luar `.venv`):

| Area | File |
|---|---|
| Root | `config.py`, `main.py` |
| Core | `core/__init__.py`, `core/camera.py`, `core/distance.py`, `core/eye_analyzer.py`, `core/face_detector.py`, `core/fatigue.py`, `core/gaze.py`, `core/monitor.py`, `core/payment.py`, `core/screen_lock.py` |
| Data | `data/__init__.py`, `data/database.py` |
| UI | `ui/__init__.py`, `ui/dashboard.py`, `ui/halaman_pengaturan.py`, `ui/halaman_premium.py`, `ui/halaman_riwayat.py`, `ui/panel_login.py`, `ui/popup.py`, `ui/tema.py`, `ui/tray.py` |

### Yang diuji otomatis
- Modul logika inti: `core/camera.py`, `core/distance.py`, `core/eye_analyzer.py`, `core/fatigue.py`, `core/gaze.py`, `core/screen_lock.py`, `core/payment.py`, sebagian `core/monitor.py`.
- Data/validasi: `data/database.py`.
- `config.py` tercakup saat modul terkait diuji.

### Yang tidak diuji otomatis penuh
- **UI CustomTkinter/Tkinter** (`ui/*.py`): membutuhkan event loop GUI dan lingkungan desktop.
- **MediaPipe FaceMesh nyata** (`core/face_detector.py`): membutuhkan runtime model dan frame nyata.
- **Webcam nyata** dan loop thread monitor penuh (`core/monitor.py`): membutuhkan perangkat kamera/integrasi runtime.
- **Kunci layar Windows nyata** (`ScreenLocker.kunci` memanggil `LockWorkStation`): tidak dieksekusi karena efek samping sistem.
- **Midtrans live**: tidak memanggil API eksternal nyata; request di-mock.
- **`main.py`**: tidak diimpor oleh test; pytest-cov memberi warning `Module main was never imported`.

## 5. Analisis Struktur Source Code
### 5.1 Ringkasan Modul

| Modul | Fungsi utama | Percabangan/Kondisi penting | Risiko |
|---|---|---|---|
| `config.py` | Konstanta threshold | Tidak ada percabangan | Nilai salah memengaruhi modul lain |
| `main.py` | Entry point aplikasi | `MULAI_TERSEMBUNYI` | Startup tidak diuji otomatis |
| `core/camera.py` | Buka/ambil/tutup kamera | `cap is None`, hasil read | Ketergantungan kamera |
| `core/face_detector.py` | Deteksi landmark wajah | hasil landmark None | Ketergantungan MediaPipe |
| `core/eye_analyzer.py` | EAR, smoothing, kedip | delta smoothing, threshold tertutup, rentang frame kedip | Smoothing dapat memperpanjang frame tertutup |
| `core/distance.py` | Kalibrasi dan rasio jarak | sudah kalibrasi, rasio >= batas | Tanpa kalibrasi status jarak tidak valid |
| `core/fatigue.py` | Status fatigue | tertutup lama, periode data, kedip/min | Sensitif waktu dan urutan event |
| `core/gaze.py` | Arah pandang | lebar nol, batas bawah/atas | Presisi float pada batas; diuji dengan mock untuk batas tepat |
| `core/screen_lock.py` | Countdown dan lock | aktif, durasi, jeda, dekat/tidak | Pemanggilan LockWorkStation berdampak nyata |
| `core/monitor.py` | Orkestrasi monitoring | kamera gagal, wajah hilang, kalibrasi, dekat, fatigue, throttle, simpan sesi | State bersama/thread, kompleks |
| `core/payment.py` | Midtrans Snap/status | key kosong, HTTP error, exception | Ketergantungan jaringan/API |
| `data/database.py` | SQLite, validasi, akun, premium | validasi, migrasi, hash, kuota, transaksi | Migrasi dan banyak cabang validasi |
| `ui/*.py` | Tampilan dan interaksi | Banyak kondisi UI | Sulit diuji otomatis; ada duplikasi method dashboard |

### 5.2 Temuan Analisis Penting
1. **Duplikasi method di `ui/dashboard.py`**: `_perbarui_navbar_akun` didefinisikan dua kali (baris 276 dan 293). Definisi kedua menimpa yang pertama.
2. **Smoothing EyeAnalyzer memperpanjang frame tertutup pada transisi tertentu**: teramati pada pengujian aktual; 1 frame tertutup fisik dapat menjadi 2 frame tertutup efektif saat transisi ke terbuka karena delta EAR > 0.18.
3. **Redundansi perhitungan di `core/eye_analyzer.py`**: `self.ear` dan `self.tertutup` dihitung sebelum smoothing lalu ditimpa setelah smoothing.
4. **`screen_lock.kunci()` memanggil OS nyata**: tidak aman dijalankan otomatis.
5. **`main.py` belum diuji otomatis**: warning coverage menunjukkan modul tidak pernah diimpor.
6. **UI belum diuji otomatis**: analisis statis saja, belum ada verifikasi interaksi GUI.

## 6. Cyclomatic Complexity
### 6.1 Ringkasan CC (Radon)
Hasil perhitungan Radon 6.0.1 untuk fungsi/method (`config.py`, `main.py`, `core`, `data`, `ui`):

| Kelompok | Kriteria | Jumlah fungsi/method |
|---|---:|---:|
| Rendah/Sederhana | CC 1-3 | 130 |
| Menengah | CC 4-5 | 19 |
| Tinggi | CC >= 6 | 11 |
| **Total fungsi/method dianalisis** | - | **160** |

### 6.2 Fungsi Kompleksitas Tinggi (CC >= 6)
| File | Fungsi/Method | Line | CC | Rank |
|---|---|---:|---:|:---:|
| `ui/dashboard.py` | `Dashboard._segarkan_atas` | 412 | 11 | C |
| `core/fatigue.py` | `FatigueDetector.perbarui` | 14 | 10 | B |
| `ui/dashboard.py` | `Dashboard._segarkan_bawah` | 468 | 10 | B |
| `ui/halaman_riwayat.py` | `HalamanRiwayat._isi_tabel` | 84 | 9 | B |
| `core/monitor.py` | `Monitor._dengan_wajah` | 170 | 8 | B |
| `data/database.py` | `validasi_registrasi` | 203 | 8 | B |
| `ui/halaman_premium.py` | `PembayaranDialog._proses_status` | 211 | 7 | B |
| `ui/popup.py` | `PopupPeringatan.perbarui` | 11 | 7 | B |
| `core/payment.py` | `buat_transaksi` | 32 | 6 | B |
| `core/screen_lock.py` | `ScreenLocker.perbarui` | 17 | 6 | B |
| `ui/dashboard.py` | `Dashboard.buka_halaman` | 237 | 6 | B |

### 6.3 Fungsi Kompleksitas Menengah (CC 4-5)
| File | Fungsi/Method | Line | CC | Rank |
|---|---|---:|---:|:---:|
| `core/eye_analyzer.py` | `EyeAnalyzer.analisis` | 19 | 5 | A |
| `data/database.py` | `validasi_threshold` | 108 | 5 | A |
| `data/database.py` | `login_pengguna` | 232 | 5 | A |
| `ui/dashboard.py` | `Dashboard._proses_antrian` | 359 | 5 | A |
| `ui/dashboard.py` | `Dashboard._status_jarak` | 382 | 5 | A |
| `ui/dashboard.py` | `Dashboard._segarkan` | 395 | 5 | A |
| `ui/halaman_premium.py` | `HalamanPremium.segarkan` | 37 | 5 | A |
| `ui/halaman_riwayat.py` | `HalamanRiwayat._tampil_detail` | 104 | 5 | A |
| `core/monitor.py` | `Monitor._loop` | 133 | 4 | A |
| `core/payment.py` | `cek_status` | 50 | 4 | A |
| `data/database.py` | `buat_tabel` | 34 | 4 | A |
| `data/database.py` | `simpan_threshold` | 122 | 4 | A |
| `data/database.py` | `buat_transaksi_pending` | 276 | 4 | A |
| `ui/dashboard.py` | `Dashboard._mulai_monitoring_sekarang` | 310 | 4 | A |
| `ui/dashboard.py` | `Dashboard._segarkan_kamera` | 455 | 4 | A |
| `ui/halaman_pengaturan.py` | `HalamanPengaturan._simpan` | 106 | 4 | A |
| `ui/halaman_premium.py` | `HalamanPremium._isi_status` | 62 | 4 | A |
| `ui/halaman_riwayat.py` | `HalamanRiwayat._gambar_grafik` | 118 | 4 | A |
| `ui/panel_login.py` | `PanelLogin._submit` | 75 | 4 | A |

### 6.4 Catatan CC
- CC dihitung dengan Radon McCabe; nilai di atas adalah hasil aktual per fungsi/method.
- Fungsi UI memiliki beberapa CC tinggi, tetapi pengujian otomatisnya terbatas karena kendala GUI.
- CC tinggi bukan berarti bug, tetapi menunjukkan fungsi tersebut perlu prioritas pengujian jalur/cabang.

## 7. Test Case White Box Testing
### 7.1 Test Case yang Benar-Benar Dijalankan (pytest)

Perintah eksekusi:

```powershell
.\.venv\Scripts\python.exe -m pytest white_box_testing -v --tb=short --cov=core --cov=data --cov=config --cov=main --cov-branch --cov-report=term-missing --cov-report=json:coverage.json
```

Hasil eksekusi terakhir (audit final, 2026-12-03): **94 collected, 94 passed, 0 failed, 0 error, 6.87s**. Warning: `CoverageWarning: Module main was never imported`.

| ID | Nama fungsi/modul | Tujuan pengujian | Kondisi awal | Input pengujian | Alur kode yang diuji | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|---|---|---|
| WB-01 | `camera.Camera.buka` | Memastikan kamera terbuka saat device tersedia | Mock VideoCapture isOpened=True | nomor=0 | Cabang `isOpened()` True | Return `True` dan `cap` terset | Sesuai | PASS |
| WB-02 | `camera.Camera.buka` | Memastikan kamera gagal dibuka | Mock isOpened=False | nomor=0 | Cabang `isOpened()` False | Return `False` | Sesuai | PASS |
| WB-03 | `camera.Camera.ambil_frame` | Menolak ambil frame sebelum kamera dibuka | `cap=None` | - | Cabang `cap is None` | Return `None` | Sesuai | PASS |
| WB-04 | `camera.Camera.ambil_frame` | Menangani kegagalan read frame | Mock read=(False,None) | - | Cabang `berhasil False` | Return `None` | Sesuai | PASS |
| WB-05 | `camera.Camera.ambil_frame` | Mengembalikan frame yang di-flip saat berhasil | Mock read=(True,frame), mock flip | frame dummy | Cabang sukses + `cv2.flip` | Return frame hasil flip | Sesuai | PASS |
| WB-06 | `camera.Camera.tutup` | Melepas kamera aktif | `cap` terisi | - | Cabang `cap is not None` | `release()` dipanggil, `cap=None` | Sesuai | PASS |
| WB-07 | `camera.Camera.tutup` | Aman saat tutup sebelum buka | `cap=None` | - | Cabang `cap is None` | Tidak error, `cap` tetap `None` | Sesuai | PASS |
| WB-08 | `database.buat_tabel` | Membuat tabel SQLite yang dibutuhkan | DB temp kosong | - | DDL create table + migrasi kolom | File DB dan tabel utama ada | Sesuai | PASS |
| WB-09 | `database.validasi_threshold` | Menerima threshold valid | DB temp | AMBANG_EAR=0.25 | Jalur validasi sukses | `(True, "")` | Sesuai | PASS |
| WB-10 | `database.validasi_threshold` | Menolak nilai bukan angka | DB temp | AMBANG_EAR="abc" | Cabang TypeError/ValueError | `False` dan pesan angka | Sesuai | PASS |
| WB-11 | `database.validasi_threshold` | Menolak nilai di luar batas | DB temp | AMBANG_EAR=0.9 | Cabang range gagal | `False` dan pesan batas | Sesuai | PASS |
| WB-12 | `database.simpan_threshold` | Menyimpan threshold valid dan update config | DB temp | AMBANG_EAR=0.25, RASIO=1.5 | Validasi OK, insert/replace, setattr config | `True`, config berubah | Sesuai | PASS |
| WB-13 | `database.simpan_threshold` | Menolak simpan threshold tidak valid | DB temp, nilai awal disimpan | AMBANG_EAR=99 | Validasi gagal, early return | `False`, pesan memuat "antara", config tetap nilai awal | Sesuai | PASS |
| WB-14 | `database.reset_threshold` | Mengembalikan threshold default | Threshold sudah diubah | - | DELETE threshold + restore DEFAULT | Config kembali default | Sesuai | PASS |
| WB-15 | `database.muat_ke_config` | Memuat threshold dari DB ke config | DB berisi threshold tersimpan | - | SELECT + setattr config | Config terupdate dari DB | Sesuai | PASS |
| WB-16 | `database.simpan_sesi/ambil_riwayat/ambil_peringatan` | Menyimpan dan membaca sesi + peringatan | DB temp | 1 ringkasan, 2 peringatan | Insert monitoring, insert peringatan, select | Riwayat dan peringatan terbaca benar | Sesuai | PASS |
| WB-17 | `database.ringkasan_total` | Ringkasan saat DB kosong | DB temp kosong | - | Agregasi COUNT/SUM/AVG | Nilai nol/default | Sesuai | PASS |
| WB-18 | `database.ringkasan_total` | Ringkasan saat ada data | 2 sesi tersimpan | - | Agregasi multi baris | Jumlah, durasi, dekat benar | Sesuai | PASS |
| WB-19 | `database.validasi_registrasi` | Menolak nama terlalu pendek | DB temp | nama "ab" | Cabang panjang nama | `False` | Sesuai | PASS |
| WB-20 | `database.validasi_registrasi` | Menolak format email tidak valid | DB temp | email "bukan-email" | Cabang regex gagal | `False` | Sesuai | PASS |
| WB-21 | `database.validasi_registrasi` | Menolak password terlalu pendek | DB temp | password "123" | Cabang password pendek | `False` | Sesuai | PASS |
| WB-22 | `database.daftar_pengguna/login_pengguna` | Daftar dan login berhasil | DB temp | akun valid | Hash, insert, select, cek password | Login berhasil, data pengguna benar | Sesuai | PASS |
| WB-23 | `database.daftar_pengguna` | Menolak email duplikat | Email sudah terdaftar | email sama | Cabang email existing | `False`, pesan terdaftar | Sesuai | PASS |
| WB-24 | `database.login_pengguna` | Menolak password salah | Akun ada | password salah | `compare_digest` False | `False`, pengguna None | Sesuai | PASS |
| WB-25 | `database.info_premium` | Status default pengguna baru | User baru terdaftar | user id | Select sesi/premium | Premium False, sisa gratis = kuota | Sesuai | PASS |
| WB-26 | `database.boleh_monitoring/pakai_sesi` | Kuota gratis habis setelah batas | User baru | pakai sesi berulang | Increment sesi, cek kuota | Setelah kuota habis tidak boleh monitoring | Sesuai | PASS |
| WB-27 | `database.info_premium` | Pengguna tidak ditemukan | DB temp | id 99999 | Cabang baris None | Default info dikembalikan | Sesuai | PASS |
| WB-28 | `database.buat_transaksi_pending/tandai_pembayaran` | Transaksi berhasil mengaktifkan premium | User baru | paket bulanan, order valid | Insert pending, update berhasil, update premium | Status berhasil, premium aktif, riwayat ada | Sesuai | PASS |
| WB-29 | `database.buat_transaksi_pending` | Paket tidak dikenal ditolak | User baru | kode paket salah | Cabang paket None | Return `None` | Sesuai | PASS |
| WB-30 | `database.daftar_paket` | Daftar paket tersedia | - | - | Return konstanta paket | Paket punya kode dan harga | Sesuai | PASS |
| WB-31 | `distance.hitung_lebar` | Hitung lebar wajah | Estimator baru | titik lebar 100 | `math.dist` | 100.0 | Sesuai | PASS |
| WB-32 | `distance.sudah_kalibrasi/terlalu_dekat` | Belum kalibrasi aman | Estimator baru | - | Cabang belum kalibrasi | False, tidak terlalu dekat | Sesuai | PASS |
| WB-33 | `distance.kalibrasi/analisis` | Rasio normal setelah kalibrasi | Patokan 100 | lebar 100 | Set rasio, cek batas | Rasio 1.0, tidak terlalu dekat | Sesuai | PASS |
| WB-34 | `distance.terlalu_dekat` | Tepat batas dianggap terlalu dekat | Patokan 100 | lebar 125 | Kondisi `rasio >= batas` | `True` | Sesuai | PASS |
| WB-35 | `distance.terlalu_dekat` | Di atas batas terlalu dekat | Patokan 100 | lebar 130 | Kondisi `>` batas | `True` | Sesuai | PASS |
| WB-36 | `distance.terlalu_dekat` | Di bawah batas aman | Patokan 100 | lebar 124 | Kondisi `<` batas | `False` | Sesuai | PASS |
| WB-37 | `distance.analisis` | Analisis tanpa kalibrasi tidak set rasio | Belum kalibrasi | lebar 150 | Cabang belum kalibrasi | `lebar_sekarang` terisi, `rasio` 0.0 | Sesuai | PASS |
| WB-38 | `eye_analyzer.hitung_ear` | Hitung EAR normal | Titik dummy EAR 0.3 | titik | Rumus EAR | ~0.3 | Sesuai | PASS |
| WB-39 | `eye_analyzer.hitung_ear` | Hitung EAR tertutup | Titik dummy EAR 0.0 | titik | Rumus EAR | ~0.0 | Sesuai | PASS |
| WB-40 | `eye_analyzer.analisis` | Mata terbuka terdeteksi benar | EyeAnalyzer baru | EAR 0.3 | Jalur terbuka | `tertutup False`, kedip 0 | Sesuai | PASS |
| WB-41 | `eye_analyzer.analisis` | Mata tertutup terdeteksi benar | EyeAnalyzer baru | EAR 0.1 | Jalur tertutup | `tertutup True`, `frame_tertutup` 1 | Sesuai | PASS |
| WB-42 | `eye_analyzer.analisis` | Kedip normal terhitung saat transisi tertutup->terbuka | ear_lalu terinisialisasi, delta <=0.18 | 2 frame tertutup 0.20 lalu 1 frame terbuka 0.30 | Hitung EAR, cek threshold, increment/reset frame | Kedip 1 saat frame terbuka | Sesuai | PASS |
| WB-43 | `eye_analyzer.analisis` | Kedip terlalu pendek tidak dihitung | ear_lalu terinisialisasi, delta <=0.18 | 1 frame tertutup 0.20 lalu terbuka 0.30 | frame_tertutup < MIN saat buka | Kedip 0 | Sesuai | PASS |
| WB-44 | `eye_analyzer.analisis` | Kedip terlalu panjang tidak dihitung | ear_lalu terinisialisasi, delta <=0.18 | MAX+1 frame tertutup lalu terbuka | frame_tertutup > MAX saat buka | Kedip 0 | Sesuai | PASS |
| WB-45 | `eye_analyzer.reset_frame` | Reset frame dan smoothing | Ada frame tertutup | - | Set frame_tertutup=0, _ear_lalu=None | State reset | Sesuai | PASS |
| WB-46 | `eye_analyzer.analisis` | Smoothing lompatan EAR besar | ear_lalu 0.30 | EAR 0.0, delta 0.3>0.18 | Cabang smoothing, ear_min dan ear_baru dihaluskan | EAR menjadi 0.15, tertutup True | Sesuai | PASS |
| WB-47 | `eye_analyzer.analisis` | Smoothing dapat memperpanjang frame tertutup (temuan perilaku) | _ear_lalu 0.10 dari frame tertutup | tertutup 0.10 lalu terbuka 0.30 dua kali | Smoothing transisi tertutup->terbuka, ear_min masih < ambang | Frame transisi masih tertutup; kedip terhitung setelah frame terbuka berikutnya | Sesuai | PASS |
| WB-48 | `fatigue.FatigueDetector.__init__` | Status awal mengumpulkan data | Objek baru | - | Inisialisasi | Status "Mengumpulkan data...", kedip 0 | Sesuai | PASS |
| WB-49 | `fatigue.perbarui` | Mengantuk saat mata tertutup lama | Waktu dimock | tertutup > DURASI_MENGANTUK | Cabang lama_tertutup > ambang | Status Mengantuk | Sesuai | PASS |
| WB-50 | `fatigue.reset` | Reset mulai tertutup | mulai_tertutup terisi | - | Set None | `mulai_tertutup None` | Sesuai | PASS |
| WB-51 | `fatigue.perbarui` | Normal setelah data cukup dan kedip cukup | Waktu dimock melewati periode data | kedipan bertahap | Cabang Normal | Status Normal | Sesuai | PASS |
| WB-52 | `fatigue.perbarui` | Lelah saat kedip rendah setelah periode data | Waktu dimock melewati periode data | jumlah_kedip 0 | Cabang Lelah | Status Lelah | Sesuai | PASS |
| WB-53 | `fatigue.perbarui` | Kedip lama di luar jendela dibuang | Waktu dimock | kedip lama, waktu maju > JENDELA | popleft deque | Kedip lama terhapus | Sesuai | PASS |
| WB-54 | `gaze._rasio` | Rasio iris normal | Titik dummy | iris tengah | Rumus rasio | 0.5 | Sesuai | PASS |
| WB-55 | `gaze._rasio` | Lebar mata nol aman | x_a==x_b | titik lebar 0 | Cabang lebar==0 | Return 0.5 | Sesuai | PASS |
| WB-56 | `gaze.deteksi_arah` | Arah tengah | Iris tengah | titik (50,50) | Cabang Tengah | "Tengah" | Sesuai | PASS |
| WB-57 | `gaze.deteksi_arah` | Arah kiri | Iris condong kiri | titik (20,80) | rasio < BATAS_BAWAH | "Kiri" | Sesuai | PASS |
| WB-58 | `gaze.deteksi_arah` | Arah kanan | Iris condong kanan | titik (80,20) | rasio > BATAS_ATAS | "Kanan" | Sesuai | PASS |
| WB-59 | `gaze.deteksi_arah` | Batas bawah tepat tidak dianggap kiri | avg == BATAS_BAWAH | titik (42,58) | Kondisi `< BATAS_BAWAH` False | "Tengah" | Sesuai | PASS |
| WB-60 | `gaze.deteksi_arah` | Di bawah batas atas masih tengah | avg 0.57 | titik (57,43) | Kondisi `> BATAS_ATAS` False | "Tengah" | Sesuai | PASS |
| WB-61 | `gaze.deteksi_arah` | Tepat batas atas menghasilkan nilai sama dengan BATAS_ATAS | Mock `_rasio` | side_effect [0.5,0.34]; r_kiri=0.5, r_kanan_raw=0.34, r_kanan=0.66, avg=0.58 | Kondisi `rasio > BATAS_ATAS` pada nilai tepat batas | `rasio == BATAS_ATAS` dan hasil "Tengah" (deterministik) | Sesuai | PASS |
| WB-62 | `gaze.deteksi_arah` | Di atas batas atas terdeteksi kanan | avg 0.6 | titik (60,40) | Kondisi `> BATAS_ATAS` True | "Kanan" | Sesuai | PASS |
| WB-63 | `monitor._data_kosong` | Struktur data awal monitor | Monitor baru | - | Return dict default | Field default benar | Sesuai | PASS |
| WB-64 | `monitor.ambil_data` | Ambil data mengembalikan salinan | Monitor baru | ubah salinan dict | `dict(self._data)` | Data internal tidak berubah | Sesuai | PASS |
| WB-65 | `monitor.ambil_frame` | Frame None saat belum ada | Monitor baru | - | Cabang `_frame is None` | `None` | Sesuai | PASS |
| WB-66 | `monitor.ambil_peringatan` | Peringatan kosong | Monitor baru | - | Copy list | List kosong | Sesuai | PASS |
| WB-67 | `monitor.ubah_kunci` | Toggle status kunci | Monitor baru | - | Delegasi ke `ScreenLocker.ubah_aktif` | Status berubah | Sesuai | PASS |
| WB-68 | `monitor.mulai` | Gagal mulai saat kamera gagal dibuka | Mock camera.buka False | - | Cabang buka gagal, catat peringatan | `False`, peringatan kamera ada | Sesuai | PASS |
| WB-69 | `monitor.mulai` | Sudah berjalan tidak membuka kamera lagi | `_jalan=True` | - | Early return | `True`, `buka()` tidak dipanggil | Sesuai | PASS |
| WB-70 | `monitor._catat` | Throttle peringatan sama <10 detik | Waktu dimock | pesan sama 2x | Cabang throttle | Hanya 1 peringatan | Sesuai | PASS |
| WB-71 | `monitor._catat` | Peringatan sama dicatat setelah 10 detik | Waktu dimock maju | pesan sama setelah 11 detik | Cabang lewat throttle | 2 peringatan | Sesuai | PASS |
| WB-72 | `monitor._catat` | Batas maksimum peringatan | Waktu dimock | >MAKS_PERINGATAN pesan | Potong list ke MAKS | Panjang == MAKS_PERINGATAN | Sesuai | PASS |
| WB-73 | `monitor._tanpa_wajah` | Reset state saat wajah hilang | State wajah/dekat/tertutup aktif | - | Reset analyzer, kunci, fatigue, data | Wajah False, jarak reset, arah "-" | Sesuai | PASS |
| WB-74 | `monitor._dengan_wajah` | Kalibrasi dijalankan saat diminta | `_minta_kalibrasi=True`, dependensi mock | frame/titik | Cabang kalibrasi | `kalibrasi()` dipanggil, flag False, peringatan tercatat | Sesuai | PASS |
| WB-75 | `monitor._simpan_sesi` | Durasi pendek tidak disimpan | durasi < 5 detik | - | Early return | `database.simpan_sesi` tidak dipanggil | Sesuai | PASS |
| WB-76 | `payment.tersedia` | Server key kosong | SERVER_KEY kosong | - | Cek bool | `False` | Sesuai | PASS |
| WB-77 | `payment.tersedia` | Server key ada | SERVER_KEY terisi | - | Cek bool | `True` | Sesuai | PASS |
| WB-78 | `payment.buat_transaksi` | Tolak tanpa server key | SERVER_KEY kosong | order | Cabang key kosong | `False`, pesan server key | Sesuai | PASS |
| WB-79 | `payment.buat_transaksi` | Transaksi berhasil | Mock post 201 | order valid | Cabang sukses | `True`, redirect_url | Sesuai | PASS |
| WB-80 | `payment.buat_transaksi` | Transaksi ditolak Midtrans | Mock post 401 | order | Cabang status !=201 | `False`, pesan status | Sesuai | PASS |
| WB-81 | `payment.buat_transaksi` | Exception koneksi | Mock RequestException | order | Cabang except | `False`, pesan memuat "Tidak dapat terhubung ke Midtrans" | Sesuai | PASS |
| WB-82 | `payment.cek_status` | Tanpa server key | SERVER_KEY kosong | order_id | Cabang key kosong | `(None, None)` | Sesuai | PASS |
| WB-83 | `payment.cek_status` | Cek status berhasil | Mock get 200 settlement/qris | order_id | Cabang sukses | Status dan metode terbaca | Sesuai | PASS |
| WB-84 | `payment.cek_status` | Exception koneksi cek status | Mock RequestException | order_id | Cabang except | `(None, None)` | Sesuai | PASS |
| WB-85 | `payment.cek_status` | Kode HTTP tidak OK | Mock get 404 | order_id | Cabang status tidak valid | `(None, None)` | Sesuai | PASS |
| WB-86 | `payment.buka_browser` | Membuka URL di browser | Mock webbrowser | URL | Panggil `webbrowser.open` | Dipanggil sekali dengan URL | Sesuai | PASS |
| WB-87 | `screen_lock.ScreenLocker` | State awal | Objek baru | - | Inisialisasi | aktif False, timer/sisa None | Sesuai | PASS |
| WB-88 | `screen_lock.ubah_aktif` | Toggle aktif menonaktifkan timer | Objek baru | ubah_aktif 2x | Toggle dan reset | State sesuai | Sesuai | PASS |
| WB-89 | `screen_lock.perbarui` | Tidak dekat mereset timer | mulai_dekat terisi | terlalu_dekat False | Cabang reset | `False`, timer/sisa None | Sesuai | PASS |
| WB-90 | `screen_lock.perbarui` | Dekat tapi kunci tidak aktif | aktif False, waktu dimock | terlalu_dekat True | Cabang aktif False | `False`, sisa terhitung | Sesuai | PASS |
| WB-91 | `screen_lock.perbarui` | Aktif tapi belum cukup lama | aktif True, waktu dimock | terlalu_dekat True, belum durasi | Cabang belum lama | `False` | Sesuai | PASS |
| WB-92 | `screen_lock.perbarui` | Aktif dan cukup lama memicu kunci | aktif True, kunci dimock | terlalu_dekat True, durasi cukup | Cabang kunci | `True`, kunci dipanggil, timer reset | Sesuai | PASS |
| WB-93 | `screen_lock.perbarui` | Jeda setelah kunci mencegah kunci ulang | Sudah pernah kunci, waktu dimock | masih dalam jeda | Cabang `sudah_jeda False` | `False`, tidak kunci ulang | Sesuai | PASS |
| WB-94 | `screen_lock.reset` | Reset manual timer | mulai_dekat/sisa terisi | - | Reset atribut | mulai_dekat/sisa None | Sesuai | PASS |

Catatan: test yang menggunakan `unittest.mock`/`monkeypatch` adalah pengujian dengan simulasi dependensi (kamera, waktu, HTTP, browser, OS lock), bukan pengujian perangkat/perilaku eksternal nyata.

### 7.2 Test Case yang Direncanakan tetapi Tidak Dijalankan Otomatis

| ID | Nama fungsi/modul | Tujuan pengujian | Kondisi awal | Input pengujian | Alur kode yang diuji | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|---|---|---|
| WB-P01 | `face_detector.FaceDetector.deteksi` | Deteksi wajah nyata dari frame webcam | MediaPipe dan webcam aktif | Frame wajah nyata | `process` + konversi landmark | Landmark dikembalikan | Belum dijalankan (butuh kamera/model runtime nyata) | TIDAK DIJALANKAN |
| WB-P02 | `monitor.Monitor._loop` | Loop monitoring end-to-end | Kamera, wajah, thread aktif | Frame berurutan | loop deteksi, update state, simpan sesi | Data terupdate dan sesi tersimpan | Belum dijalankan otomatis penuh (butuh integrasi runtime) | TIDAK DIJALANKAN |
| WB-P03 | `screen_lock.ScreenLocker.kunci` | Kunci layar Windows nyata | Windows aktif, izin user | kondisi lock | `ctypes.windll.user32.LockWorkStation()` | Workstation terkunci | Tidak dijalankan (efek samping sistem) | TIDAK DIJALANKAN |
| WB-P04 | `ui.dashboard` dan modul UI lain | Interaksi GUI | Display GUI aktif | klik tombol/navigasi/form | event handler CustomTkinter/Tkinter | UI merespons sesuai | Belum dijalankan otomatis (kendala GUI) | TIDAK DIJALANKAN |
| WB-P05 | `payment` integrasi Midtrans live | Transaksi/status live | Server key valid, internet | order nyata | HTTP ke Midtrans | Redirect/status sesuai | Belum dijalankan (butuh kredensial/jaringan eksternal) | TIDAK DIJALANKAN |
| WB-P06 | `main.main` | Alur startup aplikasi | Environment GUI lengkap | menjalankan `main()` | buat tabel, muat config, init monitor/dashboard | Aplikasi berjalan | Belum dijalankan otomatis (entry point GUI; coverage warning modul tidak diimpor) | TIDAK DIJALANKAN |

## 8. Hasil Pengujian
### 8.1 Ringkasan Eksekusi Terakhir
- Tanggal eksekusi: 2026-12-03 (waktu lokal lingkungan eksekusi).
- Perintah: `.\.venv\Scripts\python.exe -m pytest white_box_testing -v --tb=short --cov=core --cov=data --cov=config --cov=main --cov-branch --cov-report=term-missing --cov-report=json:coverage.json`
- Collected: **94**
- Passed: **94**
- Failed: **0**
- Error: **0**
- Durasi: **6.87s**
- Warning: `CoverageWarning: Module main was never imported. (module-not-imported)`

### 8.2 Catatan Audit Final
- WB-61 diperbaiki agar benar-benar menguji nilai tepat batas atas. Test menggunakan mock `_rasio` dengan `side_effect=[0.5, 0.34]` sehingga `rasio == BATAS_ATAS == 0.58` secara deterministik, dan hasil yang diharapkan adalah `"Tengah"` sesuai implementasi `rasio > BATAS_ATAS`.
- Batas atas di bawah (`57,43`) dan di atas (`60,40`) tetap diuji dengan hasil deterministik.
- Assertion longgar yang ditemukan sebelumnya diperbaiki (`test_simpan_threshold_tidak_valid`, `test_buat_transaksi_exception`).
- Temuan perilaku EyeAnalyzer (smoothing memperpanjang frame tertutup pada transisi tertentu) tetap didokumentasikan sebagai temuan, bukan diubah pada source code utama.

## 9. Hasil Statement Coverage dan Branch Coverage
### 9.1 Statement Coverage (coverage.py / coverage.json)

Rumus:

`Statement Coverage = (Statement Tercakup / Total Statement) × 100%`

Hasil total dari `coverage.json`:

- Statement tercakup (`covered_lines`): **495**
- Total statement (`num_statements`): **569**
- Statement belum tercakup (`missing_lines`): **74**
- Perhitungan: **(495 / 569) × 100% = 86.9947%**
- Persentase statement coverage (coverage.py): **87%** (`percent_statements_covered_display`)

| File | Stmts | Miss | Covered | Stmt Cover |
|---|---:|---:|---:|---:|
| `config.py` | 15 | 0 | 15 | 100% |
| `core/__init__.py` | 0 | 0 | 0 | 100% |
| `core/camera.py` | 20 | 0 | 20 | 100% |
| `core/distance.py` | 19 | 0 | 19 | 100% |
| `core/eye_analyzer.py` | 35 | 0 | 35 | 100% |
| `core/face_detector.py` | 17 | 9 | 8 | 47% |
| `core/fatigue.py` | 36 | 0 | 36 | 100% |
| `core/gaze.py` | 21 | 0 | 21 | 100% |
| `core/monitor.py` | 154 | 52 | 102 | 66% |
| `core/payment.py` | 44 | 2 | 42 | 95% |
| `core/screen_lock.py` | 38 | 1 | 37 | 97% |
| `data/__init__.py` | 0 | 0 | 0 | 100% |
| `data/database.py` | 170 | 10 | 160 | 94% |
| **TOTAL** | **569** | **74** | **495** | **87%** |

### 9.2 Branch Coverage (coverage.py / coverage.json, branch aktif)

Hasil total dari `coverage.json`:

- Total branch (`num_branches`): **118**
- Branch tercakup (`covered_branches`): **97**
- Branch belum tercakup (`missing_branches`): **21**
- Branch sebagian (`num_partial_branches`): **11**
- Perhitungan: **(97 / 118) × 100% = 82.2034%**
- Persentase branch coverage (coverage.py): **82%** (`percent_branches_covered_display`)

| File | Branch | BrPart | Covered | Missing | Branch Cover |
|---|---:|---:|---:|---:|---:|
| `config.py` | 0 | 0 | 0 | 0 | 100% |
| `core/__init__.py` | 0 | 0 | 0 | 0 | 100% |
| `core/camera.py` | 6 | 0 | 6 | 0 | 100% |
| `core/distance.py` | 2 | 0 | 2 | 0 | 100% |
| `core/eye_analyzer.py` | 6 | 0 | 6 | 0 | 100% |
| `core/face_detector.py` | 2 | 0 | 0 | 2 | 0% |
| `core/fatigue.py` | 16 | 0 | 16 | 0 | 100% |
| `core/gaze.py` | 6 | 0 | 6 | 0 | 100% |
| `core/monitor.py` | 26 | 6 | 12 | 14 | 46% |
| `core/payment.py` | 8 | 0 | 8 | 0 | 100% |
| `core/screen_lock.py` | 8 | 0 | 8 | 0 | 100% |
| `data/__init__.py` | 0 | 0 | 0 | 0 | 100% |
| `data/database.py` | 38 | 5 | 33 | 5 | 87% |
| **TOTAL** | **118** | **11** | **97** | **21** | **82%** |

### 9.3 Catatan Coverage
- **Statement Coverage dan Branch Coverage dipisahkan** karena nilainya berbeda dan dihitung dari metrik berbeda pada `coverage.py`.
- **Persentase total coverage pytest-cov/coverage.py (combined)** pada run ini adalah 86%, tetapi angka ini **tidak disamakan** dengan statement coverage murni (87%) atau branch coverage murni (82%).
- `main.py` dimasukkan dalam cakupan (`--cov=main`) tetapi tidak diimpor, sehingga muncul warning dan tidak ada baris `main.py` dalam tabel coverage.
- Modul UI tidak dimasukkan ke coverage otomatis; keterbatasan ini tetap dicatat.

## 10. Temuan Kesalahan atau Bug
| ID | Kategori | Lokasi | Bukti/Observasi | Dampak | Status |
|---|---|---|---|---|---|
| BUG-01 | Bug/Code smell | `ui/dashboard.py` baris 276 dan 293 | Dua definisi `_perbarui_navbar_akun`; definisi kedua menimpa pertama | Logika status premium pada definisi pertama tidak efektif | Temuan, belum diperbaiki (perlu persetujuan sebelum ubah source utama) |
| BUG-02 | Potensi bug perilaku | `core/eye_analyzer.py` smoothing/transisi | WB-47 menunjukkan 1 frame tertutup fisik dapat menjadi 2 frame tertutup efektif saat transisi ke terbuka karena delta EAR > 0.18 | Kedipan bisa terhitung lebih panjang/berbeda dari ekspektasi sederhana | Temuan, didokumentasikan oleh test |
| RISK-01 | Risiko | `core/eye_analyzer.py` | `self.ear` dan `self.tertutup` dihitung lalu ditimpa setelah smoothing | Kode sulit dipelihara, rawan salah tafsir | Risiko |
| RISK-02 | Risiko | `core/monitor.py` | State bersama thread/UI; lock hanya pada sebagian data | Potensi race condition/inconsistency | Risiko |
| RISK-03 | Risiko pengujian | `core/screen_lock.py` baris 44 | `LockWorkStation()` adalah efek samping OS nyata | Tidak aman diuji otomatis | Keterbatasan |
| RISK-04 | Keterbatasan cakupan | `ui/*.py`, `main.py`, `core/face_detector.py`, loop `core/monitor.py` | Tidak diuji otomatis penuh | Belum bisa dinyatakan seluruh aplikasi terverifikasi | Keterbatasan |

## 11. Kesimpulan
Berdasarkan audit final white box testing EyeGuard, test otomatis telah diperiksa dan diperbaiki agar lebih sesuai dengan implementasi aktual. Hasil eksekusi terakhir menunjukkan **94 collected, 94 passed, 0 failed, 0 error** dengan durasi **6.87s**. Statement coverage murni adalah **495/569 (87%)**, sedangkan branch coverage adalah **97/118 (82%)** dengan **11 partial branch**; persentase combined coverage.py adalah 86% dan tidak disamakan dengan statement coverage murni.

Hasil ini **tidak berarti seluruh aplikasi EyeGuard sudah teruji**. Modul UI, `main.py`, loop integrasi monitor, deteksi MediaPipe nyata, kamera nyata, lock layar Windows nyata, dan integrasi Midtrans live belum terverifikasi otomatis. Temuan utama yang perlu diperhatikan adalah duplikasi method di `ui/dashboard.py` dan perilaku smoothing `EyeAnalyzer` yang dapat memperpanjang frame tertutup pada kondisi transisi tertentu.

---

## 12. Pembaruan Pasca-Perbaikan (2026-12-05)

Setelah dilakukan perbaikan bug Prioritas 1 dan Prioritas 2 pada source code utama serta penambahan 7 test case baru (`WB-95` s.d. `WB-101`), pengujian otomatis dijalankan ulang:

- **Perintah:** `.\.venv\Scripts\python.exe -m pytest docs\white_box_testing -q --cov=core --cov=data --cov=config --cov-branch --cov-report=term-missing`
- **Hasil Eksekusi:** **101 collected, 101 passed, 0 failed, 0 error** (durasi **7.75s**).
- **Cakupan Gabungan (core, data, config):** **672 statements (103 miss), 164 branches (22 partial), combined 83%**.

### Tambahan Test Case (`WB-95` s.d. `WB-101`)
| ID | Modul / Fungsi | Tujuan Pengujian | Status |
|---|---|---|---|
| WB-95 | `database.simpan_sesi` / `ambil_riwayat` | Memastikan riwayat monitoring terpisah per akun (`pengguna_id`) | PASS |
| WB-96 | `database.info_premium` | Memastikan akses Premium otomatis nonaktif saat tanggal `premium_sampai` lewat | PASS |
| WB-97 | `database.simpan_kalibrasi` / `ambil_kalibrasi` | Memastikan patokan kalibrasi jarak tersimpan terpisah per akun | PASS |
| WB-98 | `monitor.Monitor.mulai` | Memastikan kamera sibuk (tidak mengirim gambar) langsung ditutup & ditolak | PASS |
| WB-99 | `ai_analyzer.hitung_skor` | Memastikan skor 0 dan label "Belum ada data" saat riwayat kosong | PASS |
| WB-100 | `ai_analyzer.hitung_skor` | Memastikan skor 100 ("Sangat Baik") pada kondisi riwayat normal | PASS |
| WB-101 | `ai_analyzer.analisis_riwayat` | Memastikan mode Analisis Lokal (offline) berjalan tanpa API key | PASS |

### Status Perbaikan Temuan Sebelumnya
- **BUG-01 (`ui/dashboard.py` duplikasi `_perbarui_navbar_akun`):** **SUDAH DIPERBAIKI** (definisi duplikat dihapus).
- **RISK-01 (`core/eye_analyzer.py` redundansi baris 24-25 + risiko bagi nol):** **SUDAH DIPERBAIKI** (baris mubazir dihapus dan ditambah penjagaan `if lebar == 0`).
- **Path `conftest.py`:** **SUDAH DIPERBAIKI** agar menunjuk langsung ke root proyek `eyeguard/`.
