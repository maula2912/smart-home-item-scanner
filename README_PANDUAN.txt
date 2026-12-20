SMART HOME ITEM SCANNER - PYTHON
================================

A. FITUR
1. Mengambil foto label produk menggunakan webcam laptop.
2. Mengunggah gambar label jika webcam tidak tersedia.
3. Prapemrosesan citra menggunakan OpenCV:
   - resize
   - grayscale
   - median blur
   - CLAHE (peningkatan kontras)
   - adaptive threshold
4. Membaca teks menggunakan Tesseract OCR.
5. Mencari kandidat tanggal dalam format:
   - DD/MM/YYYY
   - DD-MM-YYYY
   - YYYY-MM-DD
6. Pengguna memeriksa dan mengisi data sebelum disimpan.
7. Menyimpan inventaris ke SQLite.
8. Menghitung sisa hari dan menampilkan status di dashboard.
9. Mendukung tanggal kedaluwarsa kemasan dan masa penggunaan setelah dibuka.

B. PERSIAPAN
1. Instal Python 3 (disarankan Python 3.10 atau lebih baru).
2. Instal Tesseract OCR:
   Windows: unduh installer Tesseract OCR untuk Windows.
   Setelah instalasi, umumnya executable berada di:
   C:\Program Files\Tesseract-OCR\tesseract.exe
3. Jika Tesseract tidak terdeteksi, buka ocr_engine.py dan hilangkan tanda
   komentar pada baris tesseract_cmd, lalu sesuaikan lokasinya.
4. Pastikan webcam mendapat izin akses dari Windows dan browser.

C. INSTALASI PROGRAM
1. Ekstrak ZIP ke folder, misalnya:
   C:\SmartHomeItemScanner
2. Buka Command Prompt di folder tersebut.
3. Buat virtual environment:
   python -m venv .venv
4. Aktifkan:
   Windows:
   .venv\Scripts\activate
   macOS/Linux:
   source .venv/bin/activate
5. Instal pustaka:
   pip install -r requirements.txt

D. MENJALANKAN PROGRAM
Ketik:
   streamlit run app.py

Browser akan terbuka. Jika tidak, buka alamat lokal yang ditampilkan terminal,
umumnya http://localhost:8501.

E. URUTAN PENGGUNAAN
1. Buka menu Tambah Produk.
2. Ambil foto label atau unggah foto.
3. Klik "Proses gambar dan baca teks (OCR)".
4. Periksa gambar hasil pemrosesan dan teks OCR.
5. Isi nama produk.
6. Pilih jenis tanggal:
   - Tanggal kedaluwarsa pada kemasan; atau
   - Masa penggunaan setelah dibuka.
7. Pastikan tanggal dan durasi sesuai informasi pada label/petunjuk produsen.
8. Klik Simpan Produk.
9. Buka Dashboard untuk melihat sisa hari dan pengingat.
10. Buka Inventaris Produk untuk melihat atau menghapus data.

F. STRUKTUR FOLDER
app.py                 Antarmuka Streamlit dan alur utama
image_processing.py   Prapemrosesan citra OpenCV
ocr_engine.py         Pembacaan teks dan pencarian kandidat tanggal
database.py           Pembuatan dan pengelolaan database SQLite
logic.py              Perhitungan tanggal dan status
requirements.txt      Daftar pustaka
data/inventory.db     Database, dibuat otomatis saat program dijalankan

G. CATATAN PENTING
- OCR dapat salah membaca angka. Selalu verifikasi tanggal sebelum menyimpan.
- Tanggal produksi tidak sama dengan tanggal kedaluwarsa.
- Masa setelah dibuka (misalnya 6M/12M) tidak sama dengan tanggal kedaluwarsa.
  Masukkan durasi berdasarkan petunjuk produk.
- Aplikasi ini merupakan alat bantu pengingat, bukan penentu keamanan produk.
- Pengingat versi awal muncul pada dashboard saat aplikasi sedang berjalan.
  Notifikasi terjadwal saat aplikasi tertutup merupakan pengembangan lanjutan.

H. TROUBLESHOOTING
1. Error TesseractNotFoundError:
   Pastikan Tesseract terinstal dan lokasi executable di ocr_engine.py benar.
2. Kamera tidak muncul:
   Izinkan akses kamera di browser/Windows, tutup aplikasi lain yang memakai kamera,
   lalu muat ulang halaman.
3. OCR tidak membaca tanggal:
   Dekatkan kamera, hindari pantulan, gunakan cahaya cukup, dan isi tanggal manual.
4. Error saat instalasi OpenCV:
   Pastikan virtual environment aktif dan gunakan:
   pip install --upgrade pip
   pip install -r requirements.txt
