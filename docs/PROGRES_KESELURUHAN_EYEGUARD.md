# LAPORAN AUDIT PROGRES KESELURUHAN PROYEK EYEGUARD

> **Catatan Cara Membaca Laporan Ini:**
> Laporan ini ditulis dengan bahasa sehari-hari yang sangat sederhana — seolah-olah kita sedang bercerita kepada anak umur 5 tahun atau seseorang yang baru pertama kali belajar membuat aplikasi. Setiap istilah komputer yang rumit akan langsung dijelaskan artinya dengan contoh di kehidupan nyata, tanpa menghilangkan satu pun fakta penting dari hasil pemeriksaan langsung terhadap seluruh file proyek EyeGuard.
>
> **Status Audit:** Hanya pemeriksaan (tidak ada kode sumber yang diubah, dihapus, atau ditambah selama audit ini).
> **Lokasi Proyek:** `D:\ITK\Semester 5\IPPL\EyeGuard\eyeguard`

---

## Ringkasan Singkat (Buat yang Mau Cepat Tahu Kondisi Sekarang)

Bayangkan **EyeGuard** itu seperti **kakak pengawas yang baik hati** yang duduk di samping layar komputermu. Tugasnya sederhana: dia mengintip lewat kamera laptop (webcam) untuk menjaga matamu. Kalau matamu jarang berkedip, dia bilang *"Eh, matamu mulai capek!"*. Kalau matamu merem kelamaan, dia bilang *"Wah, kamu ngantuk!"*. Kalau mukamu terlalu dekat dengan layar, dia memunculkan kotak merah sambil berbunyi *"Mundur sedikit ya!"*, dan kalau kamu bandel tetap terlalu dekat, dia bisa mengunci layar komputer Windows-mu otomatis!

**Kondisi proyek EyeGuard saat ini secara jujur:**
- **Inti aplikasinya SUDAH JADI dan BISA JALAN** di komputer pengembang (Windows). Fitur kamera, deteksi wajah, hitung kedipan, ukur jarak, peringatan merah, kunci layar, login/daftar, bayar premium pakai Midtrans (mode latihan/sandbox), simpan riwayat, dan jalan di belakang layar (*system tray*) semuanya sudah dibuat kodenya dan sebagian besar sudah diuji langsung.
- **Belum 100% siap dibagikan ke orang awam.** Kenapa? Karena:
  1. Masih ada **beberapa bug (kesalahan kode) nyata** yang ditemukan — misalnya: **riwayat sesi semua akun masih tercampur jadi satu** (akun baru bisa melihat riwayat akun lama!), tulisan status Premium/kuota di pojok atas **tidak muncul** karena ada dua fungsi bernama sama yang saling menimpa, dan kalau kamera sedang dipakai aplikasi lain (misalnya Zoom) aplikasi bisa jadi **lag/tersendat**.
  2. Paket Premium yang dijual bertuliskan "1 Minggu" dan "1 Bulan", tapi di buku catatan (database) **belum ada tanggal kedaluwarsa** — jadi sekali bayar, aktif selamanya.
  3. **Belum ada file installer** (seperti file `.exe` yang tinggal klik dua kali). Sekarang orang masih harus menginstal Python 3.11 dan mengetik perintah di layar hitam (terminal) untuk menjalankannya.

---

## 1. Ringkasan Proyek EyeGuard

- **Nama Aplikasi:** EyeGuard (Sistem Aplikasi Pemantauan Kondisi Mata)
- **Jenis Aplikasi:** Aplikasi desktop khusus untuk komputer **Windows** (karena memakai fitur kamera DirectShow Windows, bunyi `winsound`, dan kunci layar `LockWorkStation` milik Windows).
- **Masalah yang Diselesaikan:** Banyak orang (termasuk anak-anak saat bermain atau belajar di depan laptop) sering duduk terlalu dekat dengan layar atau menatap layar terlalu lama sampai lupa berkedip, sehingga mata jadi cepat lelah dan tidak sehat.
- **Solusi EyeGuard:** Memakai kamera laptop untuk melihat posisi wajah dan mata secara langsung (video **tidak direkam/disimpan** demi privasi), lalu memberi tahu kondisi mata, memperingatkan jika terlalu dekat, mengunci layar jika perlu, dan mencatat ringkasan sesinya.
- **Batasan Penting:** EyeGuard hanyalah **penunjuk/indikator kelelahan mata**, **bukan alat dokter** untuk mendiagnosis penyakit mata.

---

## 2. Kondisi Proyek Saat Ini (Tabel Status Keseluruhan)

Berikut adalah rapor kondisi 9 bagian besar proyek EyeGuard berdasarkan pemeriksaan langsung seluruh kode, database, hasil uji, dan dokumen.

> **Arti Status:**
> - **SELESAI:** Sudah dibuat lengkap dan ada bukti nyata bahwa bagian ini berjalan/tersedia.
> - **SEBAGIAN SELESAI:** Bagian utamanya sudah ada dan bisa dipakai, tetapi masih ada kekurangan, bug, atau bagian yang belum lengkap.
> - **DALAM PROSES:** Sedang dikerjakan, baru sebagian kecil.
> - **BELUM DIKERJAKAN:** Belum ada wujud implementasinya sama sekali.
> - **PERLU VERIFIKASI:** Tidak bisa dipastikan hanya dari membaca file, harus dites langsung di komputer.

| No. | Bagian Proyek | Status | Bukti / Temuan Nyata | Kekurangan Utama |
|---|---|---|---|---|
| 1 | **Analisis & Perancangan Sistem** | **SEBAGIAN SELESAI** | Dokumen `SRS` (22 hal.), `SDD` (28 hal.), dan file diagram `IPPL_EyeGuard.drawio` (5 halaman: DFD, Use Case, Flowchart, Activity, Sequence) sudah tersedia di folder `docs/`. | Ada salah ketik/sisa copy-paste di SRS (`FR-23` masih ada kalimat "barang masuk, keluar, stok akhir"; typo NIM di sampul SRS `11231041` vs `11241041`; typo `NFR-02`). SDD merancang 9 tabel, tapi aplikasi cuma pakai 5 tabel. Belum ada diagram ERD, Class Diagram, dan diagram Arsitektur Sistem. |
| 2 | **Implementasi Fitur Utama** | **SEBAGIAN SELESAI** | Seluruh 14+ fitur utama sudah ada kodenya di `core/`, `data/`, dan `ui/` (deteksi wajah, mata/EAR, kedip, fatigue, jarak, arah pandang, popup, kunci layar, kalibrasi, riwayat, pengaturan, login/daftar, premium/Midtrans, system tray). | Riwayat tidak dipisah per akun; paket Premium tidak punya masa berlaku (7/30 hari); kalibrasi jarak hilang saat aplikasi ditutup; tombol Logout langsung keluar tanpa konfirmasi dan tidak menghentikan monitoring; `AUTO_MULAI` di `config.py` tidak pernah dipakai. |
| 3 | **AI dan Computer Vision** | **SELESAI** | Menggunakan OpenCV (`cv2`) untuk kamera dan **MediaPipe Face Mesh** (`mediapipe==0.10.14`) untuk mendeteksi 478 titik wajah & iris mata secara nyata. Perhitungan EAR, kedip, jarak, arah pandang, dan fatigue berjalan dengan rumus matematika & aturan batas (*threshold*). | Tidak ada model Machine Learning yang dilatih sendiri (berbeda dengan rencana awal di SDD yang menyebut "Classification Model" & "dataset"). Ada kode berulang di `eye_analyzer.py`, potensi pembagian dengan nol jika lebar mata/wajah 0, dan efek *smoothing* memperpanjang 1 frame kedip tertutup jadi 2 frame. |
| 4 | **Database & Pengelolaan Data** | **SEBAGIAN SELESAI** | Menggunakan SQLite (`data/eyeguard.db`) dengan 5 tabel nyata (`tbl_pengguna`, `tbl_threshold`, `tbl_monitoring`, `tbl_peringatan`, `tbl_pembayaran`) yang sudah terisi data uji (13 sesi, 69 peringatan, 3 akun, 3 pembayaran). Password sudah diamankan pakai *hashing* PBKDF2-SHA256 + *salt*. | `tbl_monitoring` tidak punya kolom `pengguna_id` (riwayat semua orang tercampur); `tbl_pengguna` tidak punya kolom tanggal habis Premium; `PRAGMA foreign_keys = ON` belum diaktifkan; fungsi `buat_tabel()` membuka koneksi database bertumpuk di dalam koneksi lain (rawan *database locked*). |
| 5 | **Antarmuka (UI/UX)** | **SEBAGIAN SELESAI** | Tampilan desktop modern berbasis CustomTkinter dengan tema biru-putih yang rapi (`ui/tema.py`), 5 menu navigasi (Beranda, Dashboard, Riwayat, Premium, Pengaturan), popup merah + suara, panel login, dan ikon System Tray. Hampir semua tombol benar-benar berfungsi. | Ada bug duplikasi fungsi `_perbarui_navbar_akun` di `ui/dashboard.py` sehingga info sisa kuota/Premium di pojok kanan atas tidak muncul; pengecekan pembayaran Midtrans membekukan layar (*freeze*) jika internet lambat; tombol "Masuk" di halaman Premium tidak otomatis menyegarkan halaman setelah login; menu tray saat jendela tersembunyi & belum login tidak memunculkan jendela login. |
| 6 | **Integrasi Sistem** | **SEBAGIAN SELESAI** | Alur `Camera → FaceDetector → EyeAnalyzer / DistanceEstimator / Gaze → FatigueDetector / ScreenLocker → Monitor → Database & Dashboard` sudah tersambung nyata lewat *thread* latar belakang dan *lock* pengaman. Midtrans Sandbox juga sudah terhubung dan terbukti berhasil di uji Black Box. | Integrasi `Akun Pengguna ↔ Riwayat Monitoring` terputus (tidak tahu sesi milik siapa). Integrasi `Logout ↔ Monitoring & Halaman Premium` belum tersambung. Integrasi saat kamera dipakai aplikasi lain menyebabkan *lag* (terbukti gagal di Black Box `UC04-02`). |
| 7 | **Pengujian Aplikasi** | **SEBAGIAN SELESAI** | **White Box Testing** sangat rapi: 94 test case (`WB-01` s.d. `WB-94`) semuanya **94 PASSED** saat dijalankan ulang (87% Statement Coverage, 82% Branch Coverage, 86% Combined, CC Radon lengkap). **Black Box Testing** juga sudah dilakukan langsung: 44 skenario (40 Berhasil, 3 Gagal, 1 Kosong). | 3 kasus Black Box masih **GAGAL** (`UC04-02`, `UC11-01`, `UC11-03`) dan 1 kasus (`UC03-01` Logout) belum diisi hasilnya. Folder `tests/` masih kosong (test ditaruh di `docs/white_box_testing/`). Belum ada pengujian otomatis untuk UI, `main.py`, kamera nyata, pengujian performa (CPU/RAM/FPS), dan pengujian keamanan. |
| 8 | **Deployment & Kesiapan Distribusi** | **BELUM DIKERJAKAN** *(untuk distribusi)* / **SEBAGIAN SELESAI** *(untuk jalan di komputer sendiri)* | Di komputer pengembang (`.venv` Python 3.11.9), semua library terpasang dan aplikasi bisa dijalankan lewat `python main.py`. `requirements.txt` dan `.env` sudah ada. | Belum ada pembuat installer (`.exe` / PyInstaller / Inno Setup). Belum ada file `.env.example` untuk panduan. `README.md` tidak menjelaskan cara pasang Midtrans padahal pesan error di `payment.py` menyuruh melihat README bagian Pembayaran. Mode pembayaran masih `sandbox` (simulasi), bukan `production`. |
| 9 | **Dokumentasi Proyek** | **SEBAGIAN SELESAI** | Sudah ada `README.md` (termasuk link video presentasi YouTube), `SRS`, `SDD`, `IPPL_EyeGuard.drawio`, `Black Box EyeGuard.xlsx`, dan `laporan_white_box_testing.md`. | `README.md` belum sinkron dengan kondisi terbaru (masih bilang monitoring langsung jalan saat dibuka, belum menjelaskan Login, Premium, dan Midtrans). Folder `docs/screenshots/` masih kosong. Belum ada panduan instalasi untuk pengguna awam, panduan penggunaan lengkap, dan dokumentasi API Midtrans. |

---

## 3. Struktur dan Arsitektur Aplikasi

Bayangkan proyek EyeGuard itu seperti sebuah **rumah yang punya 4 kamar rapi**, ditambah 1 lemari buku di luar:

```
eyeguard/
├── main.py                <-- Pintu utama (tombol ON untuk menyalakan seluruh rumah)
├── config.py              <-- Papan aturan angka (berapa lama boleh merem, batas dekat, dll.)
├── requirements.txt       <-- Daftar belanjaan (alat-alat Python yang harus dipasang)
├── .env                   <-- Amplop rahasia berisi kunci pembayaran Midtrans (tidak diunggah ke Git)
├── README.md              <-- Brosur perkenalan aplikasi
│
├── core/                  <-- KAMAR OTAK & MATA (semua kerja pintar ada di sini)
│   ├── camera.py          <-- Tukang foto (menyalakan webcam dan mengambil gambar)
│   ├── face_detector.py   <-- Pencari titik wajah (pakai AI MediaPipe)
│   ├── eye_analyzer.py    <-- Penjaga mata (ukur mata melek/merem & hitung kedipan)
│   ├── fatigue.py         <-- Pengukur rasa capek & ngantuk
│   ├── distance.py        <-- Penggaris jarak wajah ke layar
│   ├── gaze.py            <-- Pengintip arah lirikan mata (kiri/tengah/kanan)
│   ├── screen_lock.py     <-- Satpam pengunci layar Windows
│   ├── monitor.py         <-- Mandor/ketua yang menyuruh semua pekerja di atas bekerja bareng
│   └── payment.py         <-- Kurir pembayaran ke layanan Midtrans
│
├── data/                  <-- KAMAR BUKU CATATAN (penyimpanan data)
│   ├── database.py        <-- Penulis & pembaca buku catatan (SQLite)
│   └── eyeguard.db        <-- Buku catatannya sendiri (file database nyata)
│
├── ui/                    <-- KAMAR TAMPILAN (yang dilihat dan diklik pengguna)
│   ├── dashboard.py       <-- Ruangan utama + menu navigasi + tampilan kamera & kartu status
│   ├── panel_login.py     <-- Pintu masuk (layar Login dan Daftar akun)
│   ├── halaman_pengaturan.py <-- Papan geser untuk mengubah aturan batas (slider)
│   ├── halaman_riwayat.py <-- Album catatan sesi masa lalu + grafik batang
│   ├── halaman_premium.py <-- Loket pembelian paket Premium + jendela bayar
│   ├── popup.py           <-- Kotak merah peringatan yang muncul di pojok layar + bunyi bip
│   ├── tray.py            <-- Ikon mata kecil di pojok kanan bawah Windows (System Tray)
│   └── tema.py            <-- Kotak cat warna biru-putih dan huruf agar semua halaman seragam
│
├── tests/                 <-- (Saat ini masih kosong, hanya ada file penanda .gitkeep)
└── docs/                  <-- LEMARI DOKUMEN (SRS, SDD, Draw.io, Black Box, White Box)
    └── white_box_testing/ <-- Berisi 9 file pengujian otomatis (94 test case) & laporannya
```

**Bagaimana cara kerja arsitekturnya secara sederhana?**
EyeGuard memakai pola **3 lapis** (seperti restoran):
1. **Ruang Makan (`ui/`)**: Tempat pengguna melihat layar dan menekan tombol.
2. **Dapur (`core/`)**: Tempat kamera dan otak aplikasi memasak gambar menjadi angka status mata, jarak, dan kelelahan. Dapur ini bekerja di jalur terpisah (*background thread*) supaya layar tidak macet saat kamera sibuk mengambil gambar.
3. **Gudang Catatan (`data/`)**: Tempat menyimpan akun, riwayat sesi, pengaturan, dan pembayaran ke dalam file `eyeguard.db`.

---

## 4. Progres Analisis dan Perancangan Sistem

Sebelum membangun rumah, arsitek harus menggambar denahnya dulu. Di EyeGuard, denah ini sudah dibuat dan disimpan di folder `docs/`:

- **Sudah Tersedia:**
  1. **SRS (`11241041_SRS_Lisa Sapitri_EyeGuard (2).pdf`, 22 halaman):** Sudah lengkap memuat latar belakang/tujuan, batasan produk, daftar istilah, karakteristik pengguna (Pengguna Umum & Premium), lingkungan operasi Windows, **30 Kebutuhan Fungsional (`FR-01` s.d. `FR-30`)**, **8 Kebutuhan Non-Fungsional (`NFR-01` s.d. `NFR-08`)**, **Use Case Diagram**, dan **14 Use Case Description (`UC-01` s.d. `UC-14`)**.
  2. **SDD (`11241041_SDD_Lisa Sapitri_EyeGuard (2).pdf`, 28 halaman):** Memuat rancangan lingkungan, daftar 9 tabel database, **Activity Diagram** untuk semua fitur, **Sequence Diagram (`SD-01` s.d. `SD-11`)**, serta **DFD Level 0, Level 1, dan Level 2**.
  3. **File Sumber Diagram (`IPPL_EyeGuard.drawio`):** Berisi 5 tab diagram asli (`DFD`, `Use Case`, `flowchart`, `Activity Diagram`, `Sequence Diagrm`) yang masih bisa diedit ulang.

- **Belum Tersedia / Masih Salah di Dokumen:**
  1. **Ada teks nyasar di SRS `FR-23` (halaman 8):** Tertulis *"Sistem harus dapat menghasilkan laporan per kategori yang mengelompokkan data barang masuk, keluar, dan stok akhir. Sistem harus dapat menyimpan data hasil sesi monitoring pengguna."* — ini jelas sisa salinan dari proyek lain (aplikasi gudang/stok barang) yang lupa dihapus.
  2. **Salah ketik kecil di SRS:** Sampul SRS tertulis NIM `11231041` (padahal di nama file dan SDD tertulis `11241041`). Di `NFR-02` tertulis *"respon antarmuka yang wajah"* (seharusnya *"wajar"*).
  3. **Denah tidak cocok dengan bangunan asli:**
     - SDD merancang **9 tabel** (termasuk `tbl_fitur_mata`, `tbl_hasil_klasifikasi`, `tbl_riwayat`, `tbl_premium`), padahal aplikasi aslinya disederhanakan menjadi **5 tabel**.
     - SDD Bab 1.2 menulis *"DFD dari Level 0 hingga Level 5"*, padahal di dalamnya hanya ada sampai **Level 2**.
     - SDD menggambar komponen *"Classification Model"* (model AI prediksi kelelahan), padahal aplikasi aslinya memakai **aturan angka (threshold)**, bukan model klasifikasi yang dilatih.
  4. **Diagram yang belum dibuat:** Belum ditemukan **ERD** (gambar hubungan antar tabel database), **Class Diagram**, dan **Diagram Arsitektur Sistem** di dalam SDD.

---

## 5. Progres Implementasi Fitur Utama

Mari kita periksa satu per satu fitur yang ada di EyeGuard — bukan cuma melihat nama filenya, tapi benar-benar melihat isi kodenya!

### 1. Deteksi Wajah dan Titik Wajah (Facial Landmark)
- **Tujuan:** Mencari di mana letak wajah dan mata kita di dalam gambar kamera.
- **File:** `core/face_detector.py`
- **Cara Kerja:** Kamera mengambil foto, lalu warnanya diubah dari BGR (biru-hijau-merah) ke RGB (merah-hijau-biru). Foto dikirim ke **MediaPipe Face Mesh**, yang langsung menandai **478 titik** di seluruh wajah (termasuk mata kiri, mata kanan, pipi kiri, pipi kanan, dan bola mata/iris). Titik-titik itu diubah menjadi koordinat piksel `(x, y)`.
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, di Black Box (`UC04-01`, `UC07-06` berhasil). Di White Box otomatis belum diuji dengan gambar kamera nyata (coverage 47%).
- **Kekurangan:** Hanya mendeteksi 1 wajah (`max_num_faces=1`). Jika ada orang lain lewat di belakang atau ruangan gelap, deteksi bisa hilang/pindah.

### 2. Deteksi Mata Terbuka/Tertutup dan Perhitungan EAR
- **Tujuan:** Mengetahui apakah matamu sedang melek atau merem.
- **File:** `core/eye_analyzer.py`
- **Cara Kerja:** Bayangkan `EyeAnalyzer` itu seperti **penjaga yang memegang penggaris kecil di sekitar matamu**. Dia mengambil 6 titik di pinggir mata kiri dan 6 titik di pinggir mata kanan, lalu membagi **tinggi bukaan mata** dengan **lebar mata**. Hasilnya disebut **EAR (*Eye Aspect Ratio*)**.
  - Kalau matamu terbuka lebar, angka EAR sekitar `0.25 – 0.32`.
  - Kalau matamu tertutup, angka EAR turun di bawah batas (`AMBANG_EAR = 0.21`).
  - Ada juga *penghalus angka (smoothing)*: kalau angkanya tiba-tiba melompat lebih dari `0.18` dalam sekejap (misalnya kamera goyang), dia merata-ratakan angka baru dengan angka sebelumnya supaya tidak kaget.
- **Status:** **SELESAI** (dengan catatan kecil pada kode)
- **Sudah Diuji?** Ya! 100% Statement & Branch Coverage di White Box (`WB-38` s.d. `WB-47`) dan berhasil di Black Box (`UC07-01`, `UC07-02`).
- **Kekurangan / Masalah:**
  1. Di baris 24–25 ada kode yang **mubazir** (menghitung `self.ear` dan `self.tertutup`, tapi 6 baris kemudian langsung ditimpa ulang!).
  2. Jika lebar mata kebetulan terbaca `0`, rumus `tinggi / lebar` bisa menyebabkan error `ZeroDivisionError`.
  3. Efek *smoothing* bisa membuat **1 frame mata tertutup** terbaca seolah-olah **2 frame tertutup** saat mata membuka kembali (terbukti di `WB-47`).

### 3. Penghitung Kedipan Mata
- **Tujuan:** Menghitung berapa kali matamu berkedip normal (bukan cuma merem lama).
- **File:** `core/eye_analyzer.py`
- **Cara Kerja:** Setiap kali mata tertutup, penjaga mata menghitung `1, 2, 3...` berapa gambar (*frame*) matamu tertutup. Begitu matamu terbuka lagi, dia cek: *"Eh, tadi meremnya antara 2 sampai 10 frame nggak?"* (`FRAME_MIN_KEDIP = 2`, `FRAME_MAX_KEDIP = 10`). Kalau iya, itu dihitung **1 kedipan**! Kalau cuma 1 frame (mungkin kamera error), tidak dihitung. Kalau lebih dari 10 frame (itu merem/tidur, bukan berkedip), tidak dihitung kedipan.
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, White Box (`WB-42` s.d. `WB-44`) dan Black Box (`UC07-03`).
- **Kekurangan:** Karena patokannya jumlah *frame* (bukan detik), di laptop yang lambat (FPS rendah) kedipan cepat mungkin cuma 1 frame dan tidak terhitung; di laptop sangat cepat (FPS tinggi) kedipan biasa bisa lebih dari 10 frame.

### 4. Deteksi Kelelahan Mata (Fatigue) & Mengantuk
- **Tujuan:** Memberi tanda apakah matamu masih **Normal**, sudah **Lelah**, atau **Mengantuk**.
- **File:** `core/fatigue.py`
- **Cara Kerja:** `FatigueDetector` itu seperti **pengawas jam pasir**:
  - **30 detik pertama:** Dia bilang *"Mengumpulkan data..."* karena belum cukup tahu kebiasaan kedipmu.
  - **Kalau matamu merem terus lebih dari 1,5 detik:** Dia langsung teriak status **"Mengantuk"** (warna merah) — bahkan sebelum 30 detik!
  - **Setelah 30 detik:** Dia menghitung berapa kali kamu berkedip dalam 1 menit terakhir (*jendela 60 detik*). Kalau kedipanmu kurang dari **8 kali per menit** (artinya kamu melotot terus lupa berkedip), statusmu jadi **"Lelah"** (warna oranye/amber).
  - **Selain itu:** Statusmu **"Normal"** (warna hijau).
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, 100% Statement & Branch Coverage (`WB-48` s.d. `WB-53`) dan Black Box (`UC09-01` s.d. `UC09-03`).
- **Kekurangan:** Ini adalah aturan angka sederhana (*rule-based*), bukan AI pintar yang bisa membedakan orang merem karena mengantuk vs sedang menunduk membaca buku di meja.

### 5. Estimasi Jarak Wajah ke Layar & Kalibrasi
- **Tujuan:** Mengetahui apakah mukamu terlalu dekat dengan layar laptop.
- **File:** `core/distance.py`
- **Cara Kerja:** `DistanceEstimator` tidak pakai meteran sungguhan, melainkan trik pintar: **makin dekat mukamu ke kamera, makin besar ukuran wajahmu di foto!**
  1. Saat kamu duduk di jarak yang nyaman, kamu tekan tombol **Kalibrasi jarak**. Dia mengukur jarak dari pipi kiri (titik 234) ke pipi kanan (titik 454) dan menyimpannya sebagai `lebar_patokan`.
  2. Setelah itu, setiap detik dia membandingkan `lebar_sekarang / lebar_patokan`.
  3. Kalau hasilnya **1.25 kali lebih besar** (`RASIO_TERLALU_DEKAT = 1.25`) atau lebih, berarti mukamu sudah terlalu dekat dengan layar!
- **Status:** **SEBAGIAN SELESAI**
- **Sudah Diuji?** Ya, 100% White Box (`WB-31` s.d. `WB-37`) dan Black Box (`UC05-01`, `UC08-01`, `UC08-02`).
- **Kekurangan:** Nilai `lebar_patokan` hanya disimpan di ingatan sementara (RAM), **tidak disimpan ke database**. Jadi setiap kali aplikasi ditutup dan dibuka lagi, kamu harus kalibrasi ulang dari nol. Juga belum ada penjagaan kalau `lebar_patokan == 0`.

### 6. Deteksi Arah Pandangan Mata (Gaze)
- **Tujuan:** Mengetahui apakah bola matamu sedang melirik ke **Kiri**, **Tengah**, atau **Kanan**.
- **File:** `core/gaze.py`
- **Cara Kerja:** Melihat posisi titik tengah bola mata hitam (*iris*, titik 468 & 473) dibandingkan sudut kiri dan sudut kanan mata. Hasilnya berupa angka antara `0.0` sampai `1.0`. Kalau di bawah `0.42` → **"Kiri"**, kalau di atas `0.58` → **"Kanan"**, di antaranya → **"Tengah"**.
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, 100% White Box (`WB-54` s.d. `WB-62`) dan Black Box (`UC07-04`, `UC07-05`).
- **Kekurangan:** Hanya mendeteksi kiri/tengah/kanan (belum atas/bawah), dan hasilnya saat ini hanya ditampilkan sebagai tulisan kecil di kartu mata (belum ikut dipakai menghitung kelelahan atau disimpan ke riwayat).

### 7. Peringatan (Popup Merah + Suara + Daftar Peringatan)
- **Tujuan:** Langsung menegur pengguna saat terlalu dekat, bahkan saat jendela EyeGuard sedang disembunyikan.
- **File:** `ui/popup.py`, `core/monitor.py`
- **Cara Kerja:** Saat `terlalu_dekat == True`, muncul kotak merah melayang di pojok kanan bawah layar (selalu di paling depan/*topmost*) bertuliskan *"Terlalu dekat dengan layar! Mundur sedikit ya."* disertai bunyi *bip* Windows (`winsound.MessageBeep()`) dan hitung mundur jika kunci layar aktif. Kejadian ini juga dicatat ke daftar peringatan (maksimal 1 catatan per 10 detik untuk pesan yang sama agar tidak spam).
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, di Black Box (`UC10-01`, `SYS-02`) dan bagian pencatatannya di White Box (`WB-70` s.d. `WB-72`).
- **Kekurangan:** Peringatan popup hanya muncul untuk kondisi **terlalu dekat**, belum ada popup untuk kondisi **Lelah/Mengantuk** (untuk fatigue hanya tercatat di panel daftar peringatan Dashboard).

### 8. Penguncian Layar Otomatis (Screen Lock)
- **Tujuan:** Mengunci layar Windows secara otomatis kalau pengguna (misalnya anak-anak) tetap membandel duduk terlalu dekat.
- **File:** `core/screen_lock.py`
- **Cara Kerja:** Kalau sakelar **Kunci layar otomatis** dinyalakan dan kamu terlalu dekat terus-menerus selama `10 detik` (`DURASI_KUNCI_DETIK`), satpam ini memanggil perintah bawaan Windows `LockWorkStation()`. Setelah mengunci, dia istirahat selama `15 detik` (`JEDA_SETELAH_KUNCI`) agar layar tidak langsung terkunci lagi begitu baru dibuka.
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, White Box logikanya 97% statement / 100% branch (`WB-87` s.d. `WB-94`) dan Black Box nyata (`UC08-03`, `UC08-04`, `UC08-05` berhasil).
- **Kekurangan:** Hanya berfungsi di Windows (tidak bisa di Mac/Linux).

### 9. Pengaturan Threshold & Reset Default
- **Tujuan:** Memungkinkan pengguna menggeser sendiri batas-batas sensitivitas aplikasi (5 pengaturan: Ambang EAR, Rasio terlalu dekat, Durasi kunci, Kedip minimum, Durasi mengantuk).
- **File:** `ui/halaman_pengaturan.py`, `data/database.py`
- **Cara Kerja:** Pengguna menggeser *slider*, menekan **Simpan** → nilai divalidasi (harus angka dan di dalam batas aman) → disimpan ke `tbl_threshold` di SQLite → langsung mengubah nilai di `config` tanpa perlu restart aplikasi! Ada juga tombol **Kembalikan default**.
- **Status:** **SELESAI**
- **Sudah Diuji?** Ya, White Box (`WB-09` s.d. `WB-15`) dan Black Box (`UC05-02`, `UC05-03`).
- **Kekurangan:** Pengaturan berlaku umum untuk satu komputer, belum dipisah per akun pengguna.

### 10. Riwayat Monitoring & Statistik
- **Tujuan:** Menyimpan ringkasan setiap sesi (durasi, total kedip, kedip/menit, berapa kali terlalu dekat, berapa kali dikunci, status fatigue) dan daftar peringatannya, lalu menampilkannya dalam bentuk kartu statistik, grafik batang 10 sesi terakhir, dan tabel.
- **File:** `ui/halaman_riwayat.py`, `core/monitor.py`, `data/database.py`
- **Cara Kerja:** Saat monitoring dihentikan (dan durasinya minimal 5 detik), `Monitor._simpan_sesi()` menyimpan ringkasan ke `tbl_monitoring` dan peringatan ke `tbl_peringatan`. Halaman Riwayat membaca data itu dari SQLite.
- **Status:** **SEBAGIAN SELESAI** *(ada bug nyata!)*
- **Sudah Diuji?** Ya, di White Box (`WB-16` s.d. `WB-18`) lulus, tapi di Black Box (`UC11-01` dan `UC11-03`) **GAGAL**!
- **Kekurangan / Masalah:** **Data riwayat belum dipisahkan berdasarkan akun pengguna.** Akun A dan Akun B sama-sama melihat seluruh riwayat di komputer itu. Selain itu, kalau komputer tiba-tiba mati/crash saat monitoring berjalan, sesi belum sempat tersimpan karena penyimpanan baru terjadi saat monitoring berhenti.

### 11. Login, Registrasi, dan Logout
- **Tujuan:** Memastikan pengguna punya akun sendiri untuk melacak kuota 5 sesi gratis dan status Premium.
- **File:** `ui/panel_login.py`, `ui/dashboard.py`, `data/database.py`
- **Cara Kerja:** Pengguna mengisi Nama (min 3 huruf), Email (harus format valid & belum dipakai), dan Password (min 6 karakter). Password tidak disimpan polos, melainkan diacak (*hash*) pakai PBKDF2-SHA256 + garam acak (*salt*) 100.000 putaran! Saat login, password yang diketik diacak ulang dan dicocokkan dengan aman (`hmac.compare_digest`).
- **Status:** **SEBAGIAN SELESAI**
- **Sudah Diuji?** Ya, White Box (`WB-19` s.d. `WB-24`) dan Black Box (`UC01-01` s.d. `UC02-03` berhasil; `UC03-01` Logout masih kosong).
- **Kekurangan / Masalah:**
  1. Saat klik **Keluar (Logout)**, tidak ada kotak konfirmasi (padahal SRS `UC-03` memintanya), **monitoring yang sedang berjalan tidak ikut berhenti**, dan halaman Premium tidak ikut disegarkan.
  2. Login hanya diingat selama aplikasi terbuka (tidak ada fitur "Ingat saya").

### 12. Fitur Premium, Kuota Gratis, dan Pembayaran Midtrans
- **Tujuan:** Memberi 5 sesi monitoring gratis. Kalau sudah habis 5 kali, pengguna harus membeli paket Premium (1 Minggu Rp 15.000 atau 1 Bulan Rp 45.000) lewat Midtrans (QRIS/Virtual Account/dll).
- **File:** `ui/halaman_premium.py`, `core/payment.py`, `data/database.py`
- **Cara Kerja:** Setiap kali pengguna gratis menekan *Mulai monitoring* dan berhasil, `sesi_terpakai` bertambah 1. Saat sudah 5, aplikasi menolak memulai monitoring dan mengarahkan ke halaman Premium. Jika pengguna klik **Beli**, aplikasi membuat catatan `pending` di database, menghubungi **Midtrans Snap API** lewat internet, membuka halaman bayar di browser, lalu setiap 4 detik aplikasi bertanya ke Midtrans (*polling*): *"Sudah dibayar belum?"*. Begitu jawabannya `settlement` atau `capture`, database menandai `premium_aktif = 1`.
- **Status:** **SEBAGIAN SELESAI**
- **Sudah Diuji?** Ya! White Box (`WB-25` s.d. `WB-30`, `WB-76` s.d. `WB-86`) dan Black Box (`UC12-01` s.d. `UC14-03` semuanya **Berhasil** pakai Midtrans Sandbox!).
- **Kekurangan / Masalah:**
  1. **Tidak ada tanggal kedaluwarsa Premium!** Paket 1 Minggu dan 1 Bulan sama-sama hanya mengubah `premium_aktif = 1` selamanya.
  2. **Layar bisa macet (*freeze*) saat cek pembayaran** karena panggilan internet ke Midtrans dijalankan di jalur utama tampilan (GUI thread) setiap 4 detik.
  3. Di halaman Premium, kalau belum login lalu klik tombol "Masuk", setelah login halamannya tidak otomatis berubah.
  4. Masih memakai mode **Sandbox** (simulasi latihan), belum siap transaksi uang sungguhan (*Production*).

### 13. System Tray (Berjalan di Latar Belakang)
- **Tujuan:** Saat tombol `X` di pojok kanan atas aplikasi diklik, aplikasi tidak mati, melainkan bersembunyi menjadi ikon mata kecil di pojok kanan bawah Windows (seperti aplikasi antivirus atau VPN) agar tetap menjaga matamu.
- **File:** `ui/tray.py`, `ui/dashboard.py`
- **Cara Kerja:** Menggambar ikon mata biru-putih memakai Pillow, menaruhnya di taskbar Windows memakai `pystray`, dan menyediakan 3 menu klik kanan: *Buka dashboard*, *Mulai / hentikan monitoring*, dan *Keluar*.
- **Status:** **SELESAI** (dengan 1 bug kecil)
- **Sudah Diuji?** Ya, di Black Box (`SYS-01`, `SYS-02`, `SYS-03` semua **Berhasil**).
- **Kekurangan:** Jika jendela sedang tersembunyi, pengguna belum login, lalu mengklik *"Mulai / hentikan monitoring"* dari menu tray, jendela tidak ikut dimunculkan sehingga panel login tersembunyi dan seolah-olah tidak terjadi apa-apa.

---

## 6. Progres Artificial Intelligence (AI) dan Computer Vision

Bagian ini sangat penting supaya kita jujur dan tidak salah paham soal **"Mana yang benar-benar AI, dan mana yang cuma hitung-hitungan matematika biasa?"**

Bayangkan EyeGuard seperti **dua orang teman yang bekerja sama**:
- **Teman Pertama (Si Pintar / AI):** Namanya **MediaPipe Face Mesh** (buatan Google, versi `0.10.14`).
- **Teman Kedua (Si Tukang Hitung / Matematika Biasa):** Yaitu file `eye_analyzer.py`, `distance.py`, `gaze.py`, dan `fatigue.py` buatan pengembang EyeGuard.

### Bagian mana yang BENAR-BENAR AI / Computer Vision?
1. **OpenCV (`cv2`):** Bagian *Computer Vision* dasar untuk menyalakan webcam, membalik gambar seperti cermin (`cv2.flip`), mengubah warna gambar (BGR ke RGB), dan menggambar titik hijau di sekitar mata.
2. **MediaPipe Face Mesh (`core/face_detector.py`):** Inilah **satu-satunya bagian AI (Deep Learning)** di EyeGuard! MediaPipe adalah **model AI siap pakai (*pre-trained model*)** yang sudah dilatih oleh Google menggunakan jutaan foto wajah. Karena itulah, saat kita memberi foto dari webcam, MediaPipe langsung bisa menebak dengan akurat di mana letak **478 titik wajah** termasuk sudut mata dan bagian tengah bola mata (*iris*, karena `refine_landmarks=True`).

> **Penting (Fakta Jujur):** Di proyek EyeGuard **TIDAK ADA proses pelatihan model Machine Learning sendiri** (tidak ada dataset pelatihan, tidak ada file `.h5`/`.pkl`/`.pt`, dan tidak ada skrip training). Semua kepintaran deteksi wajah berasal dari model bawaan MediaPipe.

### Bagian mana yang hanya Perhitungan Matematika & Aturan Batas (Threshold)?
Setelah Si Pintar (MediaPipe) memberikan 478 titik koordinat `(x, y)`, semua keputusan selanjutnya murni **matematika SD/SMP dan aturan `if-else`**:

1. **Rumus Mata Melek/Merem (`core/eye_analyzer.py`):**
   ```python
   def hitung_ear(titik, indeks):
       p1, p2, p3, p4, p5, p6 = [titik[i] for i in indeks]
       tinggi = math.dist(p2, p6) + math.dist(p3, p5)
       lebar = 2 * math.dist(p1, p4)
       return tinggi / lebar
   ```
   *Artinya buat anak 5 tahun:* Bayangkan matamu berbentuk seperti biji almond. `tinggi` mengukur seberapa lebar kelopak atas dan bawah terbuka. `lebar` mengukur jarak ujung kiri ke ujung kanan mata. Kalau `tinggi` dibagi `lebar` angkanya kecil (di bawah `0.21`), berarti matamu sedang merem!

2. **Rumus Jarak ke Layar (`core/distance.py`):**
   Hanya mengukur jarak garis lurus (`math.dist`) dari pipi kiri (titik 234) ke pipi kanan (titik 454), lalu dibagi lebar saat kalibrasi. Jika `rasio >= 1.25`, maka terlalu dekat.

3. **Rumus Arah Pandangan (`core/gaze.py`):**
   Menghitung di mana letak titik hitam bola mata (iris 468 & 473) di antara sudut kiri dan sudut kanan mata. Jika `< 0.42` berarti melirik kiri, `> 0.58` berarti kanan, selain itu tengah.

4. **Aturan Kelelahan / Fatigue (`core/fatigue.py`):**
   Murni aturan jam dan penghitung:
   - Merem `> 1.5 detik` → **"Mengantuk"**
   - Baru jalan `< 30 detik` → **"Mengumpulkan data..."**
   - Kedip `< 8 kali/menit` → **"Lelah"**
   - Selain itu → **"Normal"**

### Ringkasan Parameter (Threshold) Bawaan (`config.py`)
| Parameter | Nilai Bawaan | Artinya |
|---|---|---|
| `AMBANG_EAR` | `0.21` | Di bawah angka ini mata dianggap tertutup |
| `FRAME_MIN_KEDIP` / `MAX` | `2` s.d. `10` frame | Rentang lama tutup mata agar dihitung sebagai 1 kedipan |
| `RASIO_TERLALU_DEKAT` | `1.25` | Wajah 1,25x lebih lebar dari saat kalibrasi = terlalu dekat |
| `DURASI_KUNCI_DETIK` | `10` detik | Lama terlalu dekat sebelum layar dikunci |
| `JEDA_SETELAH_KUNCI` | `15` detik | Waktu istirahat setelah layar dikunci |
| `DURASI_DATA_FATIGUE` | `30` detik | Waktu tunggu awal sebelum menilai Lelah/Normal |
| `KEDIP_MIN_PER_MENIT` | `8` kedip/menit | Di bawah ini dianggap mata Lelah |
| `DURASI_MENGANTUK` | `1.5` detik | Mata merem lebih lama dari ini = Mengantuk |

---

## 7. Progres Database dan Pengelolaan Data

Bayangkan **Database** itu seperti **buku catatan tebal milik EyeGuard** yang bernama `data/eyeguard.db` (menggunakan **SQLite**, yaitu buku catatan yang tersimpan langsung jadi satu file di komputermu tanpa butuh server tambahan). Jadi walaupun aplikasi ditutup, catatannya tidak hilang.

### Struktur 5 Tabel yang Benar-Benar Ada di `eyeguard.db`
Hasil pemeriksaan langsung ke file `data/eyeguard.db` saat ini:

| Nama Tabel | Isinya (Analogi Buku Catatan) | Jumlah Data Saat Ini | Catatan Penting |
|---|---|---:|---|
| `tbl_pengguna` | Daftar nama, email, password acak, `sesi_terpakai`, `premium_aktif` | 3 baris | Sudah pakai *hashing* PBKDF2-SHA256 + *salt* (bagus & aman!). **Kurang:** belum ada kolom `premium_sampai` (tanggal habis masa berlaku). |
| `tbl_threshold` | Pengaturan batas yang diubah pengguna di halaman Pengaturan | 0 baris | Masih kosong (berarti masih pakai angka bawaan dari `config.py`). |
| `tbl_monitoring` | Ringkasan tiap sesi (mulai, selesai, durasi, kedip, dekat, kunci, fatigue) | 13 baris | **MASALAH BESAR:** Tidak punya kolom `pengguna_id`, jadi tidak tahu sesi ini milik siapa! |
| `tbl_peringatan` | Daftar kejadian peringatan di tiap sesi (`id_monitoring`, waktu, pesan) | 69 baris | Terhubung ke `tbl_monitoring(id)`. |
| `tbl_pembayaran` | Catatan transaksi pembelian paket (`pengguna_id`, paket, harga, metode, status, waktu, `order_id`) | 3 baris | Kolom `pengguna_id` belum punya aturan `REFERENCES tbl_pengguna(id)` secara resmi di SQL. |

### Masalah Database yang Ditemukan di `data/database.py`:
1. **Riwayat tidak terpisah per akun:** Karena `tbl_monitoring` tidak punya `pengguna_id`, semua akun melihat riwayat yang sama.
2. **Koneksi database bertumpuk di `buat_tabel()` (baris 35–92):** Di dalam `with _db() as k:`, kode membuka `with _db() as k:` lagi sampai 4 kali untuk menjalankan `ALTER TABLE` dan `CREATE TABLE`. Ini berisiko membuat SQLite terkunci (*database is locked*).
3. **`PRAGMA foreign_keys = ON` belum diaktifkan:** Di SQLite, aturan sambungan antar tabel (*foreign key*) mati secara bawaan kecuali dinyalakan.
4. **Migrasi sederhana:** Penambahan kolom baru memakai `ALTER TABLE` yang dibungkus `try...except OperationalError: pass`. Ini cukup untuk proyek kuliah, tapi akan sulit dikelola jika aplikasi berkembang besar.

---

## 8. Progres Antarmuka (UI/UX)

Tampilan EyeGuard dibuat memakai **CustomTkinter** dengan warna yang sangat bersih, cerah, dan konsisten (latar biru sangat muda `#F1F6FF`, kartu putih bersih, tombol biru `#1F5FE0`, teks biru tua `#0F2552`).

### Pemeriksaan Setiap Halaman & Tombol:
| Halaman / Komponen | File | Apakah Semua Tombol Berfungsi? | Masalah UI/UX yang Ditemukan |
|---|---|---|---|
| **Navbar (Bar Atas)** | `ui/dashboard.py` | **Ya** (Beranda, Dashboard, Riwayat, Premium, Pengaturan, Masuk/Keluar) | **BUG NYATA:** Fungsi `_perbarui_navbar_akun` ditulis **2 kali** (baris 276 dan baris 293)! Akibatnya yang dipakai cuma versi kedua yang lebih pendek, sehingga status **"Premium"** atau **"3/5 gratis"** di navbar **tidak pernah muncul**! |
| **Beranda** | `ui/dashboard.py` | **Ya** (Tombol *Mulai monitoring sekarang* + 4 kartu ringkasan) | Ringkasan menampilkan total semua akun (karena database belum dipisah per akun). |
| **Dashboard Monitoring** | `ui/dashboard.py` | **Ya** (*Mulai/Hentikan*, *Kalibrasi jarak*, switch *Kunci layar otomatis*, kamera langsung, grafik garis kedip, progress bar jarak, 5 peringatan terbaru) | Sangat lengkap! Hanya saja jendela punya ukuran minimum `1000x700` (di layar laptop kecil resolusi 1366x768 dengan skala Windows 125% bisa terasa agak penuh, meski sudah pakai *scrollable frame*). |
| **Panel Login / Daftar** | `ui/panel_login.py` | **Ya** (Masuk, Daftar, ganti mode, tekan Enter, tombol silang `✕`) | Berfungsi baik dan ada pesan error yang jelas. |
| **Halaman Pengaturan** | `ui/halaman_pengaturan.py` | **Ya** (5 slider, tombol *Simpan*, *Kembalikan default*, *Kalibrasi ulang jarak*, dan notifikasi melayang/*toast*) | Rapi dan nyaman dipakai. |
| **Halaman Riwayat** | `ui/halaman_riwayat.py` | **Ya** (4 kartu statistik, grafik batang 10 sesi terakhir, tabel riwayat, tombol *Lihat* detail peringatan) | Data masih tercampur antar akun. |
| **Halaman Premium & Dialog Bayar** | `ui/halaman_premium.py` | **Ya** (Status kuota, progress bar, 2 paket, tombol *Beli*, dialog Midtrans, *Buka halaman pembayaran lagi*, *Cek status sekarang*, *Batalkan*) | **2 Bug:** (1) Jika belum login dan klik "Masuk" di halaman ini, setelah login halaman tidak otomatis refresh. (2) Pengecekan status Midtrans tiap 4 detik berjalan di *UI thread*, sehingga aplikasi bisa membeku (*freeze*) kalau internet putus/lambat. |
| **Popup Peringatan** | `ui/popup.py` | **Ya** (Muncul otomatis saat terlalu dekat + suara bip + hitung mundur) | Bekerja baik bahkan saat aplikasi disembunyikan ke tray. |
| **System Tray** | `ui/tray.py` | **Ya** (*Buka dashboard*, *Mulai/hentikan*, *Keluar*) | Jika klik *Mulai monitoring* lewat tray saat jendela tersembunyi & belum login, jendela login tidak muncul ke depan. |

---

## 9. Progres Integrasi Sistem

Bayangkan seluruh modul EyeGuard seperti **tim pemadam kebakaran yang saling oper ember**:

```
[Webcam Laptop]
      │ (memberi foto mentah)
      ▼
[Camera (camera.py)] ──► membalik gambar seperti cermin
      │
      ▼
[FaceDetector (face_detector.py)] ──► AI MediaPipe menandai 478 titik wajah
      │
      ├───────────────────────────────────────────┐
      ▼                                           ▼
[EyeAnalyzer]                               [DistanceEstimator]      [Gaze (gaze.py)]
(hitung EAR & kedip)                        (ukur rasio lebar wajah)  (lirik kiri/tengah/kanan)
      │                                           │                         │
      ▼                                           ▼                         │
[FatigueDetector]                           [ScreenLocker]                  │
(Normal / Lelah / Mengantuk)                (hitung mundur & kunci Windows) │
      │                                           │                         │
      └───────────────────┬───────────────────────┴─────────────────────────┘
                          ▼
               [Monitor (monitor.py)]  ◄── Mandor di jalur belakang (Background Thread)
                  │              │
      (tiap 40ms  │              │ (saat sesi selesai ≥ 5 detik)
       diambil)   ▼              ▼
           [Dashboard UI]    [Database SQLite (eyeguard.db)]
           & [Popup Merah]       ▲
                                 │ (baca/tulis akun, kuota, riwayat, threshold, pembayaran)
                         [Halaman Riwayat, Pengaturan, Login, Premium]
                                 │
                                 ▼
                         [Payment (payment.py)] ◄──► [Midtrans Snap API (Internet)]
```

### Status Keterhubungan Antar Bagian:
1. **Kamera → FaceDetector → EyeAnalyzer / Distance / Gaze → Fatigue / ScreenLock → Monitor:** **TERSAMBUNG PENUH** dan berjalan di jalur terpisah (*thread*) dengan pengaman (`threading.Lock`) agar data tidak bertabrakan.
2. **Monitor → Dashboard & Popup:** **TERSAMBUNG PENUH.** Dashboard menengok data terbaru dari Monitor setiap 40 milidetik (25 kali per detik) saat jendela terbuka, dan melambat jadi setiap 250 milidetik saat jendela disembunyikan ke tray agar hemat baterai!
3. **Monitor → Database → Riwayat & Beranda:** **TERSAMBUNG, TAPI BOCOR ANTAR AKUN** (karena belum membawa `pengguna_id`).
4. **Payment (Midtrans) → Database → Fitur Premium:** **TERSAMBUNG PENUH** di mode Sandbox (terbukti berhasil bayar QRIS simulasi dan langsung membuka kuota tanpa batas).
5. **Logout → Monitor & Halaman Premium:** **BELUM TERSAMBUNG** (logout tidak menghentikan monitoring yang sedang jalan dan tidak menyegarkan halaman Premium).

---

## 10. Progres Pengujian Aplikasi

Pengujian itu seperti **mengecek mobil sebelum dipakai jalan-jalan**: apakah remnya pakem, lampunya menyala, dan pintunya bisa dikunci? Di EyeGuard, sudah ada **2 jenis pengujian besar** yang dikerjakan sangat serius, tapi masih ada beberapa jenis pengujian yang belum dilakukan.

### A. White Box Testing (Memeriksa Isi Mesin di Dalam Kode)
- **Apa artinya?** Seperti montir yang membuka kap mesin, lalu mengecek satu per satu kabel dan baut di dalam kode program.
- **Lokasi File:** `docs/white_box_testing/` (`test_camera.py`, `test_database.py`, `test_distance.py`, `test_eye_analyzer.py`, `test_fatigue.py`, `test_gaze.py`, `test_monitor.py`, `test_payment.py`, `test_screen_lock.py`).
- **Hasil Verifikasi Ulang Langsung Saat Audit:**
  - Perintah: `.\.venv\Scripts\python.exe -m pytest docs\white_box_testing -v`
  - Hasil nyata: **94 test case (`WB-01` s.d. `WB-94`) → 94 PASSED, 0 FAILED, 0 ERROR!**
- **Cakupan Kode (Coverage) dari `laporan_white_box_testing.md`:**
  - **Statement Coverage (baris kode yang dilewati tes):** **495 dari 569 baris = 87%**
  - **Branch Coverage (persimpangan jalan `if/else` yang dilewati tes):** **97 dari 118 cabang = 82%** (11 cabang baru sebagian).
  - **Combined Coverage (gabungan versi pytest-cov):** **86%**.
  - **Cyclomatic Complexity (tingkat kerumitan alur kode, dihitung dengan Radon 6.0.1):** Dari 160 fungsi/method, 130 sederhana (CC 1–3), 19 menengah (CC 4–5), dan 11 rumit (CC ≥ 6, paling rumit `Dashboard._segarkan_atas` dengan CC = 11).
- **Catatan Penting (Kejujuran Pengujian):**
  - 94 test di atas memakai **simulasi (*mock*)** — artinya tidak benar-benar menyalakan kamera sungguhan, tidak benar-benar mengunci Windows, dan tidak benar-benar menelpon Midtrans.
  - Modul `ui/*.py`, `main.py`, MediaPipe nyata (`face_detector.py`), dan loop penuh `monitor.py` **belum diuji otomatis**.
  - **Temuan kecil di `docs/white_box_testing/conftest.py`:** Baris 5 menghitung folder induk hanya 2 tingkat (`docs/`), bukan folder utama `eyeguard/`. Untungnya `pytest` dijalankan dari folder utama sehingga tetap berhasil, tapi jika suatu saat `pytest` dijalankan dari dalam folder `docs/white_box_testing/`, import modul akan gagal.

### B. Black Box Testing (Mencoba Aplikasi Langsung Seperti Pengguna Biasa)
- **Apa artinya?** Seperti pembeli yang langsung menyalakan mobil, menekan semua tombol, dan mencobanya di jalan raya tanpa melihat isi mesinnya.
- **Lokasi File:** `docs/Black Box EyeGuard.xlsx`
- **Hasil Nyata dari File Excel (44 Skenario Pengujian):**
  - **Berhasil:** **40 skenario** (mencakup daftar, login, kamera nyala, kalibrasi, ubah threshold, deteksi mata melek/merem, kedip, lirik kiri/kanan, jarak dekat, kunci layar Windows sungguhan, fatigue Normal/Lelah/Mengantuk, popup merah, kuota 5 sesi, bayar QRIS Midtrans Sandbox, dan System Tray!).
  - **GAGAL:** **3 skenario** — ini adalah bukti bug nyata:
    1. `UC04-02`: Saat webcam sedang dipakai aplikasi lain (misalnya Zoom), EyeGuard mengalami **lag/tersendat**, bukan langsung menampilkan pesan gagal dengan mulus.
    2. `UC11-01`: Sesi monitoring baru di akun baru (`test2`) tetap tercampur dengan 6 sesi akun lama.
    3. `UC11-03`: Akun baru yang belum pernah monitoring tetap melihat 6 riwayat milik akun lain, bukannya kosong.
  - **Belum Diisi:** **1 skenario** (`UC03-01` Logout — kolom Hasil Aktual & Status masih kosong!).

### C. Pengujian yang BELUM Dilakukan
- **Pengujian Otomatis UI (GUI Testing):** Belum ada.
- **Pengujian Performa (Performance Testing):** Belum ada catatan resmi seberapa berat penggunaan CPU, RAM, dan berapa FPS kamera saat EyeGuard berjalan lama (misalnya 1–2 jam).
- **Pengujian Keamanan (Security Testing):** Belum ada uji keamanan khusus (misalnya cek apakah kunci rahasia `.env` aman, keamanan transaksi, dan proteksi file database).
- **Pengujian Integrasi Otomatis (Automated Integration Test):** Belum ada di folder `tests/`.

---

## 11. Progres Deployment dan Kesiapan Aplikasi

Di sini kita harus membedakan dua hal yang sangat berbeda:

1. **Siap Jalan di Komputer Pengembang (*Development*)?** → **YA, SUDAH BISA!**
   - Python `3.11.9` dan semua library di `requirements.txt` (`opencv-python`, `mediapipe==0.10.14`, `numpy<2`, `customtkinter`, `pystray`, `pillow`, `requests`, `python-dotenv`) sudah terpasang rapi di `.venv`.
   - Database `eyeguard.db` otomatis dibuat saat `main.py` dijalankan.
   - File `.env` sudah ada dan berisi kunci Midtrans Sandbox.
   - Aplikasi sudah terbukti bisa dijalankan di Windows dengan webcam nyata (terbukti dari 40 skenario Black Box yang lulus dan video YouTube).

2. **Siap Dibagikan ke Orang Lain (*Production / Distribution*)?** → **BELUM!**
   - **Belum ada file `.exe` / Installer:** Orang awam tidak mau menginstal Python 3.11, membuat `.venv`, dan mengetik `pip install`. Aplikasi belum dibungkus dengan PyInstaller / Inno Setup.
   - **Masih Mode Sandbox Midtrans:** File `.env` memakai `SB-Mid-server-...` (uang mainan/simulasi), bukan kunci produksi. Selain itu, menyimpan `MIDTRANS_SERVER_KEY` langsung di komputer pengguna (di aplikasi desktop) itu **berbahaya untuk keamanan** jika dibagikan ke publik! (Di aplikasi nyata yang dibagikan ke banyak orang, kunci rahasia Midtrans seharusnya ditaruh di **server backend**, bukan di komputer pembeli).
   - **Belum ada `.env.example`:** Kalau pengembang lain mengunduh proyek ini dari Git (karena `.env` diabaikan `.gitignore`), mereka tidak tahu variabel apa saja yang harus diisi di `.env`.
   - **Tidak ada opsi Auto-Start Windows:** Aplikasi yang berjalan di latar belakang biasanya punya pilihan *"Jalankan otomatis saat Windows menyala"*, ini belum ada.

---

## 12. Progres Dokumentasi Proyek

| Jenis Dokumentasi | Status | Lokasi File | Catatan / Kekurangan |
|---|---|---|---|
| Dokumentasi Kebutuhan (SRS) | **SEBAGIAN SELESAI** | `docs/11241041_SRS_Lisa Sapitri_EyeGuard (2).pdf` | Lengkap, tapi ada 1 teks nyasar di `FR-23`, typo NIM di sampul, dan typo `NFR-02`. |
| Dokumentasi Desain (SDD) | **SEBAGIAN SELESAI** | `docs/11241041_SDD_Lisa Sapitri_EyeGuard (2).pdf` | Ada Activity, Sequence, DFD 0–2. Belum sinkron dengan 5 tabel aktual & belum ada ERD/Class/Arsitektur. |
| File Diagram Editable | **SELESAI** | `docs/IPPL_EyeGuard.drawio` | 5 halaman diagram siap diedit. |
| Dokumentasi Black Box Testing | **SEBAGIAN SELESAI** | `docs/Black Box EyeGuard.xlsx` | 44 skenario, 1 baris (`UC03-01`) belum diisi, 3 baris gagal menunggu perbaikan bug. |
| Dokumentasi White Box Testing | **SELESAI** | `docs/white_box_testing/laporan_white_box_testing.md` | Sangat lengkap (94 test case, coverage, CC Radon). |
| README / Panduan Instalasi | **SEBAGIAN SELESAI** | `README.md` | Sudah ada cara install Python & video YouTube, tapi belum menjelaskan fitur Login, Premium, Midtrans (padahal pesan error kode menyuruh baca README bagian Pembayaran!), dan masih bilang monitoring langsung jalan otomatis. |
| Screenshot Aplikasi | **BELUM DIKERJAKAN** | `docs/screenshots/` | Folder masih kosong (hanya `.gitkeep`). |
| Panduan Pengguna Awam | **BELUM DIKERJAKAN** | - | Belum ada buku panduan bergambar untuk pengguna akhir. |
| Dokumentasi API / Integrasi Midtrans | **BELUM DIKERJAKAN** | - | Belum ada penjelasan endpoint, mode sandbox vs production, dan konfigurasi `.env`. |
| Laporan Progres Keseluruhan | **SELESAI** | `docs/PROGRES_KESELURUHAN_EYEGUARD.md` | Dokumen ini! |

---

## 13. Temuan Masalah dan Risiko Proyek

Agar jelas, kita pisahkan antara **Masalah yang SUDAH TERBUKTI ADA** di kode/pengujian dengan **Potensi Risiko** yang bisa terjadi saat dipakai sehari-hari.

### A. Masalah yang TERBUKTI Ditemukan (Wajib Diketahui)

1. **Riwayat Monitoring Semua Akun Tercampur Jadi Satu (Bug Nyata — Black Box `UC11-01` & `UC11-03` GAGAL)**
   - **Lokasi:** `data/database.py` (`tbl_monitoring`, `simpan_sesi`, `ambil_riwayat`, `ringkasan_total`) dan `core/monitor.py`.
   - **Penyebab:** Tabel `tbl_monitoring` tidak punya kolom `pengguna_id`.
   - **Dampak:** Kalau Lisa login lalu monitoring, kemudian Budi daftar akun baru dan login, Budi bisa melihat semua riwayat monitoring milik Lisa!
   - **Cara Memperbaiki:** Tambahkan kolom `pengguna_id` di `tbl_monitoring`, kirim ID pengguna yang sedang login ke `Monitor`, dan saring query riwayat & ringkasan dengan `WHERE pengguna_id = ?`.

2. **Duplikasi Fungsi `_perbarui_navbar_akun` di Dashboard (Bug Nyata)**
   - **Lokasi:** `ui/dashboard.py` baris 276–286 dan baris 293–299.
   - **Penyebab:** Ada dua fungsi dengan nama yang sama persis di dalam kelas `Dashboard`. Di Python, fungsi yang ditulis belakangan otomatis menimpa fungsi yang pertama.
   - **Dampak:** Tulisan sisa kuota gratis (`3/5 gratis`) atau lencana `Premium` di pojok kanan atas tidak pernah tampil.
   - **Cara Memperbaiki:** Hapus definisi kedua (baris 293–299) agar definisi pertama yang lengkap bisa bekerja.

3. **Aplikasi Lag/Tersendat Saat Webcam Dipakai Aplikasi Lain (Bug Nyata — Black Box `UC04-02` GAGAL)**
   - **Lokasi:** `core/camera.py` (`cv2.VideoCapture(self.nomor, cv2.CAP_DSHOW)`) dan `ui/dashboard.py` (`_mulai_monitoring_sekarang`).
   - **Penyebab:** Saat kamera sedang dikunci aplikasi lain (misalnya Zoom), `VideoCapture` pada jalur utama UI bisa menunggu lama atau membuka perangkat yang mengembalikan frame kosong sehingga tampilan terasa macet.
   - **Dampak:** Pengguna merasa aplikasi rusak/hang saat lupa menutup Zoom/Meet.
   - **Cara Memperbaiki:** Pindahkan proses pengecekan & pembukaan kamera ke *background thread*, lalu uji 1 kali `ambil_frame()` dengan batas waktu (*timeout*) sebelum menyatakan monitoring berhasil dimulai.

4. **Paket Premium Tidak Punya Masa Berlaku (Bug Logika Bisnis)**
   - **Lokasi:** `data/database.py` (`tbl_pengguna`, `PAKET_PREMIUM`, `tandai_pembayaran`, `info_premium`).
   - **Penyebab:** Paket dijual sebagai "1 Minggu (7 hari)" dan "1 Bulan (30 hari)", tapi database hanya menyimpan `premium_aktif = 1` tanpa tanggal berakhir.
   - **Dampak:** Pengguna yang beli paket 1 minggu seharga Rp 15.000 otomatis dapat Premium selamanya!
   - **Cara Memperbaiki:** Tambahkan kolom `premium_sampai` (tanggal/waktu kedaluwarsa), isi dengan `sekarang + 7 hari` atau `sekarang + 30 hari` saat bayar berhasil, dan cek apakah masih berlaku di `info_premium()`.

5. **Layar Membeku (*Freeze*) Saat Cek Pembayaran Midtrans**
   - **Lokasi:** `ui/halaman_premium.py` (`_mulai`, `_cek_sekali`, `_poll`).
   - **Penyebab:** Memanggil `requests.post` / `requests.get` (timeout 10 detik) langsung di jalur utama tampilan (Tkinter main thread) setiap 4 detik.
   - **Dampak:** Kalau internet lambat atau putus, seluruh jendela EyeGuard tidak bisa diklik selama hingga 10 detik terus-menerus.
   - **Cara Memperbaiki:** Jalankan panggilan `payment.buat_transaksi()` dan `payment.cek_status()` di *background thread*, lalu kirim hasilnya ke tampilan dengan aman.

6. **Logout Tidak Menghentikan Monitoring & Tidak Menyegarkan Halaman Premium**
   - **Lokasi:** `ui/dashboard.py` baris 288–291 (`_logout`).
   - **Dampak:** Pengguna bisa logout tapi kamera tetap jalan dan status Premium akun lama masih terpampang di layar. Selain itu, belum ada dialog konfirmasi seperti yang diminta SRS `UC-03`.
   - **Cara Memperbaiki:** Tambahkan konfirmasi logout, hentikan monitoring jika sedang aktif, dan segarkan halaman yang sedang terbuka.

7. **Tombol "Masuk" di Halaman Premium Tidak Auto-Refresh**
   - **Lokasi:** `ui/halaman_premium.py` baris 45.
   - **Penyebab:** `self.dash.panel_login.tampilkan()` dipanggil tanpa `setelah_masuk=self.segarkan`.
   - **Dampak:** Setelah pengguna login lewat tombol di halaman Premium, halamannya masih bertuliskan *"Masuk dulu..."*.
   - **Cara Memperbaiki:** Ubah menjadi `lambda: self.dash.panel_login.tampilkan(setelah_masuk=self.segarkan)`.

8. **Koneksi Database Bertumpuk di `buat_tabel()`**
   - **Lokasi:** `data/database.py` baris 34–93.
   - **Penyebab:** Membuka `with _db() as k:` baru di dalam blok `with _db() as k:` yang masih terbuka.
   - **Dampak:** Rawan memunculkan error `sqlite3.OperationalError: database is locked`.
   - **Cara Memperbaiki:** Gunakan satu variabel koneksi `k` yang sama di dalam satu blok `with _db() as k:`.

9. **Kode Mubazir & Efek Smoothing di `EyeAnalyzer`**
   - **Lokasi:** `core/eye_analyzer.py` baris 24–25 dan 27–32.
   - **Dampak:** Baris 24–25 tidak berguna karena langsung ditimpa di baris 31–32. Efek *smoothing* bisa membuat 1 frame tertutup terbaca jadi 2 frame tertutup (`WB-47`).

10. **Ketidaksinkronan Dokumen (`SRS FR-23`, `README.md`, `config.AUTO_MULAI`, `conftest.py`)**
    - `SRS FR-23` masih punya teks nyasar aplikasi stok barang.
    - `README.md` tidak punya bagian Pembayaran (padahal `payment.py` menyuruh melihatnya) dan masih menyebut monitoring otomatis jalan saat dibuka.
    - `config.AUTO_MULAI = True` tidak pernah dipakai di mana pun.
    - `docs/white_box_testing/conftest.py` menunjuk ke `docs/` bukan root proyek.

---

### B. Potensi Risiko (Perlu Diuji / Diwaspadai di Pemakaian Nyata)

1. **Risiko Pembagian dengan Nol (`ZeroDivisionError`):** Di `core/eye_analyzer.py` (`hitung_ear`) dan `core/distance.py` (`analisis`), jika MediaPipe secara tidak sengaja mengembalikan dua titik di posisi yang sama persis (`lebar == 0` atau `lebar_patokan == 0`), program bisa langsung crash.
2. **Risiko Keamanan Kunci Midtrans di Aplikasi Desktop:** Jika aplikasi ini kelak dibagikan sebagai file `.exe` ke publik, menaruh `MIDTRANS_SERVER_KEY` di komputer pengguna sangat berbahaya karena orang jahat bisa membongkar file tersebut dan mencuri kunci Midtrans. Solusi jangka panjangnya adalah membuat server kecil (backend API) khusus pembayaran.
3. **Risiko Keamanan Database Lokal:** File `eyeguard.db` disimpan polos di komputer pengguna. Orang yang paham SQLite bisa membuka file itu dan mengubah `premium_aktif` dari `0` menjadi `1` sendiri tanpa bayar!
4. **Risiko Performa di Laptop Spesifikasi Rendah:** MediaPipe + OpenCV + refresh gambar UI 25 kali per detik (`after(40)`) bisa memakan CPU cukup tinggi jika dipakai berjam-jam. Belum ada pengukuran CPU/RAM/FPS resmi.
5. **Risiko Akurasi di Kondisi Nyata:** Pencahayaan redup, pantulan kacamata tebal, atau pengguna yang duduk miring bisa membuat EAR salah baca (dikira merem padahal melek) atau lebar wajah berubah (dikira menjauh padahal menoleh).
6. **Risiko Kehilangan Data Sesi Saat Crash:** Karena sesi baru disimpan saat monitoring dihentikan, jika laptop kehabisan baterai atau aplikasi tertutup paksa, catatan sesi selama berjam-jam akan hilang.

---

## 14. Daftar Pekerjaan yang Masih Tersisa (Berdasarkan Prioritas)

### Prioritas 1 – Wajib Diselesaikan (Menghambat Tujuan Utama & Gagal di Pengujian)

| No | Yang Harus Dikerjakan | Alasan | File Terkait | Hasil Akhir yang Diharapkan | Ketergantungan |
|---|---|---|---|---|---|
| P1-1 | **Pisahkan riwayat monitoring per akun pengguna** | Terbukti **GAGAL** di Black Box `UC11-01` & `UC11-03`; privasi antar akun bocor. | `data/database.py`, `core/monitor.py`, `ui/dashboard.py`, `ui/halaman_riwayat.py` | Setiap akun hanya melihat riwayat & statistik miliknya sendiri; akun baru melihat riwayat kosong. | Menjadi dasar perbaikan uji Black Box `UC11`. |
| P1-2 | **Perbaiki penanganan webcam yang sedang dipakai aplikasi lain** | Terbukti **GAGAL** di Black Box `UC04-02`; aplikasi jadi lag/tersendat. | `core/camera.py`, `core/monitor.py`, `ui/dashboard.py` | Pembukaan kamera tidak membekukan UI dan langsung menampilkan pesan gagal dengan bersih jika kamera sibuk. | - |
| P1-3 | **Hapus duplikasi `_perbarui_navbar_akun`** | Bug nyata di kode; status Premium dan sisa kuota gratis di navbar tidak muncul. | `ui/dashboard.py` (baris 276 vs 293) | Navbar menampilkan `"Halo, Nama · 3/5 gratis"` atau `"Halo, Nama · Premium"`. | - |
| P1-4 | **Tambahkan masa berlaku (tanggal kedaluwarsa) paket Premium** | Paket dijual 7 hari dan 30 hari, tapi saat ini aktif selamanya. | `data/database.py`, `ui/halaman_premium.py` | Kolom `premium_sampai` tersimpan di DB dan otomatis nonaktif setelah 7/30 hari. | Perlu update unit test `test_database.py`. |
| P1-5 | **Perbaiki alur Logout & lengkapi uji Black Box `UC03-01`** | Logout tidak menghentikan monitoring, tidak me-refresh halaman Premium, tidak ada konfirmasi, dan `UC03-01` masih kosong. | `ui/dashboard.py`, `docs/Black Box EyeGuard.xlsx` | Logout punya konfirmasi (sesuai SRS), menghentikan monitoring, menyegarkan halaman, dan `UC03-01` teruji Berhasil. | - |

### Prioritas 2 – Penting (Kestabilan, Integrasi, dan Kualitas Pengujian)

| No | Yang Harus Dikerjakan | Alasan | File Terkait | Hasil Akhir yang Diharapkan | Ketergantungan |
|---|---|---|---|---|---|
| P2-1 | **Pindahkan panggilan Midtrans ke background thread & perbaiki tombol Masuk di Premium** | Mencegah layar membeku (*freeze*) saat internet lambat dan memastikan halaman Premium auto-refresh setelah login. | `ui/halaman_premium.py` | Dialog pembayaran tetap mulus meski internet lambat; tombol Masuk langsung memuat status Premium. | - |
| P2-2 | **Perbaiki koneksi bertumpuk di `buat_tabel()` & aktifkan `foreign_keys`** | Mencegah error `database is locked` dan menjaga keutuhan relasi tabel. | `data/database.py` | Satu koneksi bersih per operasi DDL dan `PRAGMA foreign_keys = ON`. | Sebaiknya dikerjakan bersamaan dengan P1-1 & P1-4. |
| P2-3 | **Bersihkan `eye_analyzer.py` & tambah penjagaan pembagian nol** | Menghapus kode mubazir (baris 24–25) dan mencegah `ZeroDivisionError` di EAR dan Distance. | `core/eye_analyzer.py`, `core/distance.py` | Kode bersih, aman dari division by zero, dan semua test White Box tetap 100% lulus. | Perlu jalankan ulang `pytest`. |
| P2-4 | **Simpan hasil kalibrasi jarak ke database** | Agar pengguna tidak perlu kalibrasi ulang setiap kali membuka aplikasi. | `data/database.py`, `core/distance.py`, `core/monitor.py` | Nilai `lebar_patokan` tersimpan dan otomatis dimuat saat aplikasi dibuka. | - |
| P2-5 | **Perbaiki menu Tray saat belum login & jendela tersembunyi** | Agar klik *"Mulai monitoring"* dari tray memunculkan jendela login jika pengguna belum masuk. | `ui/dashboard.py` | Jendela otomatis muncul (`_tampilkan()`) sebelum menampilkan `PanelLogin`. | - |
| P2-6 | **Perbaiki `conftest.py` dan tambahkan test untuk fitur perbaikan** | `conftest.py` saat ini menunjuk ke `docs/` bukan root proyek; fitur baru (per-akun & masa berlaku premium) harus punya test. | `docs/white_box_testing/conftest.py`, `test_database.py`, `test_monitor.py` | `pytest` bisa dijalankan dari direktori mana saja dan semua skenario baru tercakup. | Setelah P1 selesai. |

### Prioritas 3 – Penyempurnaan (Dokumentasi, UX, dan Distribusi)

| No | Yang Harus Dikerjakan | Alasan | File Terkait | Hasil Akhir yang Diharapkan | Ketergantungan |
|---|---|---|---|---|---|
| P3-1 | **Perbaiki dokumen SRS, SDD, dan `README.md`** | Hapus teks nyasar `FR-23`, perbaiki typo NIM & `NFR-02`, sinkronkan tabel SDD (5 tabel aktual), tambahkan ERD, lengkapi `README.md` (bagian Login & Midtrans), buat `.env.example`. | `docs/11241041_SRS...`, `docs/11241041_SDD...`, `README.md`, `.env.example` | Semua dokumen rapi, konsisten 100% dengan aplikasi nyata. | Setelah P1 & P2 selesai. |
| P3-2 | **Isi folder `docs/screenshots/` & buat panduan pengguna** | Folder screenshot masih kosong; membantu dosen/pengguna memahami aplikasi. | `docs/screenshots/`, `README.md` | Tersedia tangkapan layar semua halaman utama aplikasi. | Setelah P1-3 (navbar diperbaiki). |
| P3-3 | **Pengujian performa (CPU/RAM/FPS) & popup peringatan fatigue** | Mengetahui beban aplikasi saat dipakai lama dan memberi opsi notifikasi saat mata Lelah/Mengantuk. | `ui/popup.py`, dokumen hasil uji performa | Ada laporan angka CPU/RAM/FPS nyata. | Setelah P1 & P2 selesai. |
| P3-4 | **Packaging / Installer Windows (`.exe`) & arsitektur Midtrans Production** | Agar aplikasi bisa dipasang pengguna awam tanpa install Python, dan aman secara finansial jika dirilis ke publik. | Script PyInstaller / Inno Setup, (opsional) backend server Midtrans | File installer Windows siap pasang + panduan rilis. | Tahap paling akhir. |

---

## 15. Roadmap Pengerjaan Berikutnya (Urutan Langkah sampai Selesai)

Karena sebagian besar fitur inti EyeGuard **sudah jadi**, kita tidak perlu membangun dari nol. Urutan langkah yang paling masuk akal berdasarkan kondisi nyata saat ini adalah:

1. **Tahap 1 – Bereskan Bug Prioritas 1 (Data & Alur Utama)**
   - Tambah `pengguna_id` ke `tbl_monitoring` + kolom `premium_sampai` ke `tbl_pengguna` + rapikan `buat_tabel()`.
   - Hapus duplikasi `_perbarui_navbar_akun` di `ui/dashboard.py`.
   - Perbaiki alur Logout (konfirmasi, stop monitoring, refresh Premium) dan tombol Masuk di halaman Premium.
   - Perbaiki penanganan kamera sibuk (`UC04-02`) agar tidak lag.
2. **Tahap 2 – Tingkatkan Kestabilan & Pengalaman Pengguna (Prioritas 2)**
   - Pindahkan panggilan Midtrans ke *background thread* supaya UI tidak freeze.
   - Bersihkan kode mubazir di `eye_analyzer.py` + tambah penjagaan pembagian nol.
   - Simpan hasil kalibrasi jarak ke database dan perbaiki menu System Tray saat belum login.
3. **Tahap 3 – Pengujian Ulang Menyeluruh (White Box + Black Box)**
   - Perbaiki `conftest.py`, tambah unit test untuk isolasi akun & masa berlaku premium, lalu jalankan ulang `pytest` + coverage.
   - Ulangi pengujian Black Box khusus untuk 3 kasus yang kemarin gagal (`UC04-02`, `UC11-01`, `UC11-03`) dan 1 kasus yang belum diisi (`UC03-01`) sampai **44 dari 44 skenario LULUS**.
   - Lakukan pengukuran performa singkat (CPU/RAM/FPS) saat monitoring berjalan 15–30 menit.
4. **Tahap 4 – Rapikan & Sinkronkan Semua Dokumentasi**
   - Bersihkan kesalahan di SRS (`FR-23`, NIM, `NFR-02`), sinkronkan SDD dengan 5 tabel aktual + tambahkan ERD.
   - Perbarui `README.md` (tambahkan panduan Login, Premium, dan Midtrans), buat `.env.example`, dan isi `docs/screenshots/`.
5. **Tahap 5 – Persiapan Distribusi (Deployment)**
   - Bungkus aplikasi menjadi file `.exe` / installer Windows (PyInstaller) dan uji coba di komputer Windows lain yang belum terpasang Python.
   - Jika suatu saat ingin dirilis komersial ke publik: pindahkan kunci rahasia Midtrans ke server backend dan ubah ke mode *Production*.

---

## 16. Kesimpulan Progres Keseluruhan

Proyek **EyeGuard** sebenarnya sudah berada di tahap yang **sangat maju dan membanggakan** untuk sebuah aplikasi desktop berbasis Computer Vision:
- Seluruh tulang punggung aplikasi (kamera, AI MediaPipe 478 titik, perhitungan EAR, kedipan, fatigue, estimasi jarak, arah pandang, popup, kunci layar Windows, database SQLite, autentikasi akun aman, pembayaran Midtrans Sandbox, dan System Tray) **sudah benar-benar dibuat dan berjalan bersama**.
- Fondasi pengujiannya juga sangat kuat (**94/94 test White Box lulus** dengan 87% statement / 82% branch coverage, dan **40/44 skenario Black Box nyata lulus**).

Namun, agar proyek ini benar-benar **tuntas, bebas bug nyata, dan konsisten dengan dokumennya**, fokus utama berikutnya bukanlah membuat fitur baru, melainkan **menutup 5 lubang penting di Prioritas 1** (pemisahan riwayat per akun, penanganan kamera sibuk, hapus duplikasi navbar, masa berlaku Premium, dan perapian Logout), lalu menguji ulang sampai 44/44 Black Box lulus, menyinkronkan dokumen, dan (jika dibutuhkan) membungkusnya menjadi aplikasi siap pasang (`.exe`).

---

## 17. Pembaruan Progres Terbaru (Setelah Perbaikan Prioritas 1, 2, dan 3 — 2026-12-05)

Seluruh pekerjaan **Prioritas 1** dan **Prioritas 2** serta perapian dokumentasi kode sudah **SELESAI** dilaksanakan dan diverifikasi langsung:

| Bagian yang Diperbarui | Status Terbaru | Bukti Nyata |
|---|---|---|
| **Isolasi Riwayat & Kalibrasi Per Akun + `schema.sql`** | **SELESAI** | File `data/schema.sql` dibuat, `tbl_monitoring` memiliki `pengguna_id`, `tbl_pengguna` memiliki `lebar_patokan` dan `premium_sampai`. |
| **Penanganan Kamera Sibuk (Google Meet / Zoom)** | **SELESAI** | Pembukaan kamera di background thread + deteksi frame gelap/polos (`mean < 5` / `std < 2`). Terbukti lulus di Black Box `UC04-02`. |
| **Navbar, Full Window, & Alur Logout** | **SELESAI** | Duplikasi `_perbarui_navbar_akun` dihapus, jendela terbuka penuh (`zoomed`), Logout memiliki konfirmasi dan menghentikan monitoring. |
| **Halaman Premium (3 Kartu) & Fitur AI Riwayat + Ekspor CSV** | **SELESAI** | 3 kartu berjejer ala Google One (Gratis, 1 Minggu, 1 Bulan dengan tombol Upgrade/Perpanjang), Midtrans non-blocking, Analisis AI Riwayat offline (`core/ai_analyzer.py`), dan Ekspor CSV. |
| **White Box Testing** | **SELESAI** | **101 dari 101 test LULUS (`101 passed`)** — 94 test lama + 7 test baru (`WB-95` s.d. `WB-101`). |
| **Black Box Testing** | **SELESAI** | **49 dari 49 skenario BERHASIL (0 Gagal, 0 Kosong)** di `docs/Black Box EyeGuard.xlsx`. |
| **Dokumentasi Proyek (`README.md`, Draw.io, Laporan)** | **SELESAI** *(kode)* / **TINGGAL REVISI WORD** *(SRS & SDD)* | `README.md`, `laporan_white_box_testing.md`, dan typo di `IPPL_EyeGuard.drawio` sudah diperbarui. |
