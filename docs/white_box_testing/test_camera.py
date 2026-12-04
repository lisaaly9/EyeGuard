"""Test white-box untuk core.camera."""
from unittest.mock import MagicMock, patch
import numpy as np


def test_buka_berhasil():
    with patch("core.camera.cv2.VideoCapture") as mock_cap_cls:
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap_cls.return_value = mock_cap
        from core.camera import Camera
        cam = Camera(nomor=0)
        assert cam.buka() is True
        assert cam.cap is mock_cap


def test_buka_gagal():
    with patch("core.camera.cv2.VideoCapture") as mock_cap_cls:
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = False
        mock_cap_cls.return_value = mock_cap
        from core.camera import Camera
        cam = Camera(nomor=0)
        assert cam.buka() is False


def test_ambil_frame_belum_buka():
    from core.camera import Camera
    cam = Camera()
    assert cam.ambil_frame() is None


def test_ambil_frame_gagal_read():
    with patch("core.camera.cv2.VideoCapture") as mock_cap_cls:
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (False, None)
        mock_cap_cls.return_value = mock_cap
        from core.camera import Camera
        cam = Camera()
        cam.buka()
        assert cam.ambil_frame() is None


def test_ambil_frame_berhasil_flip():
    frame = np.zeros((10, 10, 3), dtype=np.uint8)
    frame[0, 0] = [1, 2, 3]
    with patch("core.camera.cv2.VideoCapture") as mock_cap_cls, \
         patch("core.camera.cv2.flip") as mock_flip:
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap.read.return_value = (True, frame)
        mock_cap_cls.return_value = mock_cap
        mock_flip.return_value = "flipped"
        from core.camera import Camera
        cam = Camera()
        cam.buka()
        hasil = cam.ambil_frame()
        assert hasil == "flipped"
        mock_flip.assert_called_once_with(frame, 1)


def test_tutup():
    with patch("core.camera.cv2.VideoCapture") as mock_cap_cls:
        mock_cap = MagicMock()
        mock_cap.isOpened.return_value = True
        mock_cap_cls.return_value = mock_cap
        from core.camera import Camera
        cam = Camera()
        cam.buka()
        cam.tutup()
        mock_cap.release.assert_called_once()
        assert cam.cap is None


def test_tutup_saat_belum_buka():
    from core.camera import Camera
    cam = Camera()
    cam.tutup()  # tidak boleh error
    assert cam.cap is None
