import os
import re
from datetime import datetime
import pytesseract

# Gunakan path Windows hanya jika berjalan di Windows; di Linux (Streamlit Cloud) otomatis memakai PATH
if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text(processed_image):
    """Membaca teks dari citra hasil prapemrosesan."""
    results = []
    for psm in (3, 6, 11):
        txt = pytesseract.image_to_string(processed_image, lang="eng", config=f"--oem 3 --psm {psm}")
        if txt and txt.strip():
            results.append(txt.strip())
    return "\n".join(results)

def find_date_candidates(text):
    """
    Mencari kandidat tanggal umum pada label produk:
    - DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY
    - DD/MM/YY, DD-MM-YY, DD.MM.YY
    - YYYY-MM-DD, YYYY/MM/DD, YYYY.MM.DD
    - DD MMM YYYY / DD MMM YY (mis. 20 DEC 2026, 20 DES 2026)
    - MM/YYYY, MM-YYYY, MM.YYYY
    Kandidat divalidasi agar tanggal masuk akal secara kalender.
    """
    patterns = [
        r"\b\d{1,2}\s*[./-]\s*\d{1,2}\s*[./-]\s*\d{2,4}\b",
        r"\b\d{4}\s*[./-]\s*\d{1,2}\s*[./-]\s*\d{1,2}\b",
        r"\b\d{1,2}\s+\d{1,2}\s+\d{2,4}\b",
        r"\b\d{4}\s+\d{1,2}\s+\d{1,2}\b",
        r"\b\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4}\b",
        r"\b\d{1,2}[A-Za-z]{3,9}\d{2,4}\b",
        r"\b[A-Za-z]{3,9}\s+\d{2,4}\b",
        r"\b\d{1,2}\s*[./-]\s*\d{4}\b",
        r"\b\d{1,2}\s+\d{4}\b",
        r"(?<!\d)\d{8}(?!\d)",
        r"(?<!\d)\d{6}(?!\d)",
    ]
    found = []
    for pattern in patterns:
        for raw in re.findall(pattern, text or ""):
            candidate = re.sub(r"\s*([./-])\s*", r"\1", raw.strip())
            candidate = re.sub(r"\s+", " ", candidate)
            if candidate not in found and _is_valid_date(candidate):
                found.append(candidate)
    return found

def _is_valid_date(value):
    # Normalisasi nama bulan Indonesia/umum ke Inggris agar strptime mengenali
    month_map = {
        "jan": "Jan", "feb": "Feb", "mar": "Mar", "apr": "Apr",
        "mei": "May", "may": "May", "jun": "Jun", "jul": "Jul",
        "agu": "Aug", "agt": "Aug", "aug": "Aug", "sep": "Sep",
        "okt": "Oct", "oct": "Oct", "nov": "Nov", "des": "Dec", "dec": "Dec",
    }
    normalized = value
    for k, v in month_map.items():
        normalized = re.sub(rf"\b{k}[a-z]*\b", v, normalized, flags=re.IGNORECASE)

    formats = [
        "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %m %Y",
        "%d/%m/%y", "%d-%m-%y", "%d.%m.%y", "%d %m %y",
        "%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y %m %d",
        "%d %b %Y", "%d %b %y", "%d%b%Y", "%d%b%y",
        "%b %Y", "%b %y",
        "%m/%Y", "%m-%Y", "%m.%Y", "%m %Y",
        "%d%m%Y", "%Y%m%d", "%d%m%y",
    ]
    for fmt in formats:
        try:
            datetime.strptime(normalized, fmt)
            return True
        except ValueError:
            pass
    return False
