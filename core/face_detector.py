import cv2
import mediapipe as mp

MATA_KIRI = [362, 385, 387, 263, 373, 380]
MATA_KANAN = [33, 160, 158, 133, 153, 144]

class FaceDetector:
    def __init__(self):
        self.mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

    def deteksi(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        hasil = self.mesh.process(rgb)

        if not hasil.multi_face_landmarks:
            return None

        tinggi, lebar = frame.shape[:2]
        titik = [(int(p.x * lebar), int(p.y * tinggi)) for p in hasil.multi_face_landmarks[0].landmark]

        # Tolak deteksi palsu (misal 2 lensa kamera HP vertikal): mata manusia harus sejajar horizontal
        dx = abs(titik[263][0] - titik[33][0])
        dy = abs(titik[263][1] - titik[33][1])
        if dx < 25 or dx < dy * 1.2:
            return None
        return titik

    def tutup(self):
        self.mesh.close()
