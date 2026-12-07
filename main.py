import ctypes
import sys
import config
from data import database
from core.monitor import Monitor
from ui.dashboard import Dashboard

_MUTEX = None


def _kunci_satu_instansi():
    """Pastikan hanya 1 aplikasi EyeGuard yang berjalan di Windows."""
    global _MUTEX
    if sys.platform != "win32":
        return True
    kernel32 = ctypes.windll.kernel32
    _MUTEX = kernel32.CreateMutexW(None, False, "EyeGuard_SingleInstance_Mutex")
    if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        ctypes.windll.user32.MessageBoxW(
            0,
            "EyeGuard sudah berjalan.\nCek ikon EyeGuard di System Tray (pojok kanan bawah).",
            "EyeGuard",
            0x40,
        )
        return False
    return True


def main():
    if not _kunci_satu_instansi():
        return

    database.buat_tabel()
    database.muat_ke_config()

    monitor = Monitor()
    app = Dashboard(monitor)

    if config.MULAI_TERSEMBUNYI:
        app.sembunyikan()

    app.mainloop()
    monitor.berhenti()


if __name__ == "__main__":
    main()
