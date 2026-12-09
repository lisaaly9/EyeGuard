"""Analisis riwayat monitoring dengan AI (Google Gemini API + cadangan analisis lokal)."""
import os
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
URL_GEMINI = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "{model}:generateContent"
)


# hitung skor kebiasaan layar (0-100)
def hitung_skor(ringkasan, riwayat):
    """Menghitung skor kebiasaan layar 0-100 berdasarkan data riwayat."""
    if not riwayat:
        return 0, "Belum ada data"
    skor = 100
    rata_kedip = ringkasan.get("rata_kedip", 0)
    if rata_kedip < 8:
        skor -= 25
    elif rata_kedip < 12:
        skor -= 10

    jumlah = max(1, len(riwayat))
    rata_dekat = sum(s.get("kali_terlalu_dekat", 0) for s in riwayat) / jumlah
    skor -= min(30, int(rata_dekat * 6))

    sesi_lelah = sum(1 for s in riwayat if s.get("status_fatigue") in ("Lelah", "Mengantuk"))
    skor -= min(25, int((sesi_lelah / jumlah) * 25))

    skor = max(10, min(100, skor))
    if skor >= 80:
        label = "Sangat Baik"
    elif skor >= 60:
        label = "Cukup Baik"
    else:
        label = "Perlu Perhatian"
    return skor, label


# analisis lokal (dipakai kalau offline atau API limit)
def _analisis_lokal(ringkasan, riwayat, skor, label):
    """Cadangan analisis otomatis lokal jika tidak ada internet / API key Gemini."""
    rata_kedip = ringkasan.get("rata_kedip", 0)
    total_dekat = ringkasan.get("total_dekat", 0)
    sesi_lelah = sum(1 for s in riwayat if s.get("status_fatigue") in ("Lelah", "Mengantuk"))

    saran = []
    if rata_kedip < 8:
        saran.append("• Frekuensi kedipmu rendah (< 8/menit). Biasakan berkedip sadar saat fokus menatap layar.")
    else:
        saran.append("• Frekuensi kedipmu sudah cukup baik. Pertahankan kebiasaan berkedip teratur.")
    if total_dekat > 0:
        saran.append("• Kamu beberapa kali duduk terlalu dekat dengan layar. Jaga jarak ±50–60 cm dan aktifkan Kunci Layar Otomatis.")
    if sesi_lelah > 0:
        saran.append("• Terdeteksi sesi Lelah/Mengantuk. Terapkan aturan 20-20-20 (setiap 20 menit, tatap benda jauh 20 detik).")
    else:
        saran.append("• Kondisi matamu stabil di sebagian besar sesi. Tetap istirahat sejenak tiap 30–45 menit.")

    return (
        f"Skor Kebiasaan Layar: {skor}/100 ({label})\n"
        f"Ringkasan: Dari {len(riwayat)} sesi terakhir, rata-rata kedip {rata_kedip:.1f}/menit "
        f"dengan total {total_dekat} kali peringatan terlalu dekat.\n\n"
        f"Rekomendasi:\n" + "\n".join(saran) + "\n\n"
        f"(Mode Analisis Lokal · indikator kebiasaan layar, bukan diagnosis medis)"
    )


# analisis riwayat lewat Gemini AI
def analisis_riwayat(ringkasan, riwayat):
    """Mengembalikan (sumber, teks_hasil). sumber: 'Gemini AI' atau 'Analisis Lokal'."""
    if not riwayat:
        return "Info", "Belum ada sesi monitoring untuk dianalisis. Lakukan minimal 1 sesi dulu ya."

    skor, label = hitung_skor(ringkasan, riwayat)
    api_key = os.environ.get("GEMINI_API_KEY", "") or GEMINI_API_KEY
    if not api_key:
        return "Analisis Lokal", _analisis_lokal(ringkasan, riwayat, skor, label)

    daftar_sesi = "\n".join(
        f"- {s['waktu_mulai']}: durasi {s['durasi_detik']} dtk, "
        f"kedip {s['kedip_per_menit']:.1f}/mnt, terlalu dekat {s['kali_terlalu_dekat']}x, "
        f"fatigue: {s['status_fatigue']}"
        for s in riwayat[:10]
    )
    prompt = (
        "Kamu adalah asisten kesehatan mata di aplikasi EyeGuard (bukan dokter). "
        "Analisis data riwayat monitoring pengguna berikut dalam bahasa Indonesia yang ramah, ringkas, dan jelas:\n"
        f"Skor Kebiasaan Layar: {skor}/100 ({label})\n"
        f"Total sesi: {ringkasan.get('jumlah_sesi', 0)}, rata-rata kedip: {ringkasan.get('rata_kedip', 0):.1f}/mnt, "
        f"total terlalu dekat: {ringkasan.get('total_dekat', 0)}x.\n"
        f"10 Sesi Terakhir:\n{daftar_sesi}\n\n"
        "Berikan: (1) Ringkasan pola kebiasaan mata (2-3 kalimat), "
        "(2) 3 saran praktis yang sesuai data di atas, "
        "(3) Penutup singkat bahwa ini bukan diagnosis medis. "
        "Tulis dalam teks biasa tanpa simbol markdown seperti tanda bintang (** atau *)."
    )
    try:
        model = os.environ.get("GEMINI_MODEL", "").strip() or GEMINI_MODEL
        url = URL_GEMINI.format(model=model)
        r = requests.post(
            url,
            headers={"x-goog-api-key": api_key.strip()},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=20,
        )
        if r.status_code == 200:
            data = r.json()
            teks = data["candidates"][0]["content"]["parts"][0]["text"].strip().replace("**", "")
            return "Gemini AI", f"Skor Kebiasaan Layar: {skor}/100 ({label})\n\n{teks}"
    except Exception:
        pass

    return "Analisis Lokal", _analisis_lokal(ringkasan, riwayat, skor, label)
