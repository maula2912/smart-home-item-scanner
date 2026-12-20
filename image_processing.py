import cv2
import numpy as np
from PIL import Image

def preprocess_image(pil_image):
    """
    Mengubah gambar RGB menjadi citra grayscale yang ditingkatkan kontrasnya
    dan ditreshold untuk membantu OCR.
    """
    rgb = np.array(pil_image.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    # 1. Ubah ukuran: perkecil jika terlalu besar, perbesar jika terlalu kecil
    height, width = bgr.shape[:2]
    max_width = 1600
    min_width = 1200
    if width > max_width:
        scale = max_width / width
        bgr = cv2.resize(
            bgr,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_AREA
        )
    elif width < min_width:
        scale = min_width / width
        bgr = cv2.resize(
            bgr,
            (int(width * scale), int(height * scale)),
            interpolation=cv2.INTER_CUBIC
        )

    # 2. Ubah ke grayscale
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    # 3. Kurangi noise ringan sambil menjaga tepi teks
    denoised = cv2.bilateralFilter(gray, 9, 75, 75)

    # 4. Tingkatkan kontras lokal
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # 5. Tebalkan titik-titik cetak dot-matrix agar huruf/angka menyatu
    kernel = np.ones((2, 2), np.uint8)
    connected = cv2.erode(enhanced, kernel, iterations=1)

    # 6. Normalisasi rentang kecerahan agar kontras teks lebih maksimal
    normalized = cv2.normalize(connected, None, 0, 255, cv2.NORM_MINMAX)

    return normalized
