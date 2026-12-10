import ctypes
import os
import sys
import threading
import time

COOLDOWN_DEKAT = 3.0
COOLDOWN_MENGANTUK = 8.0
aktif = True
_terakhir_putar = {"dekat": 0.0, "mengantuk": 0.0}
_sedang_putar = False
_gembok = threading.Lock()


def set_aktif(status):
    global aktif
    aktif = bool(status)


# cari lokasi file audio di folder assets
def _path_audio(nama_file):
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        dasar = sys._MEIPASS
    else:
        dasar = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(dasar, "assets", nama_file)


# putar file mp3 lewat API Windows (fallback ke beep kalau gagal)
def _putar_mp3(path):
    global _sedang_putar
    try:
        if sys.platform != "win32":
            return
        try:
            winmm = ctypes.windll.winmm
            alias = f"eg_alert_{int(time.time() * 1000) % 100000}"
            if winmm.mciSendStringW(f'open "{path}" type mpegvideo alias {alias}', None, 0, None) == 0:
                winmm.mciSendStringW(f"play {alias} wait", None, 0, None)
                winmm.mciSendStringW(f"close {alias}", None, 0, None)
                return
        except Exception:
            pass
        try:
            import winsound
            winsound.Beep(880, 220)
        except Exception:
            pass
    finally:
        with _gembok:
            _sedang_putar = False


# putar suara di thread terpisah (dicegah supaya tidak bertumpuk)
def _putar(kunci, nama_file, cooldown):
    global _sedang_putar
    if not aktif:
        return False
    sekarang = time.time()
    with _gembok:
        if _sedang_putar or (sekarang - _terakhir_putar[kunci] < cooldown):
            return False
        path = _path_audio(nama_file)
        if not os.path.exists(path):
            return False
        _sedang_putar = True
        _terakhir_putar[kunci] = sekarang

    threading.Thread(target=_putar_mp3, args=(path,), daemon=True).start()
    return True


def putar_terlalu_dekat():
    return _putar("dekat", "terlalu_dekat.mp3", COOLDOWN_DEKAT)


def putar_mengantuk():
    return _putar("mengantuk", "mengantuk.mp3", COOLDOWN_MENGANTUK)
