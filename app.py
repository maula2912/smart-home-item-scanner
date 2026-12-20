import streamlit as st
from datetime import date, timedelta
from PIL import Image
import pandas as pd

from image_processing import preprocess_image
from ocr_engine import extract_text, find_date_candidates
from database import init_db, add_product, get_products, delete_product
from logic import add_months, days_remaining, status_for_days

st.set_page_config(
    page_title="Smart Home Item Scanner",
    page_icon="📦",
    layout="wide"
)

init_db()

st.title("📦 Smart Home Item Scanner")
st.caption("Aplikasi pemantauan tanggal kedaluwarsa dan masa penggunaan produk rumah tangga.")

st.sidebar.header("Menu")
menu = st.sidebar.radio(
    "Pilih halaman",
    ["Dashboard", "Tambah Produk", "Inventaris Produk", "Petunjuk Penggunaan"]
)

def status_badge(days):
    status, color = status_for_days(days)
    if color == "red":
        st.error(f"{status} — {abs(days)} hari")
    elif color == "orange":
        st.warning(f"{status} — {days} hari")
    elif color == "yellow":
        st.info(f"{status} — {days} hari")
    else:
        st.success(f"{status} — {days} hari")

if menu == "Dashboard":
    st.subheader("Ringkasan Inventaris")
    products = get_products()
    today = date.today()

    if not products:
        st.info("Belum ada produk. Buka menu **Tambah Produk** untuk mulai mencatat.")
    else:
        df = pd.DataFrame(products)
        df["tanggal_batas"] = pd.to_datetime(df["tanggal_batas"]).dt.date
        df["sisa_hari"] = df["tanggal_batas"].apply(lambda d: days_remaining(d, today))
        df["status"] = df["sisa_hari"].apply(lambda n: status_for_days(n)[0])

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jumlah produk", len(df))
        c2.metric("Mendekati (≤30 hari)", int(((df["sisa_hari"] >= 0) & (df["sisa_hari"] <= 30)).sum()))
        c3.metric("Lewat tanggal", int((df["sisa_hari"] < 0).sum()))
        c4.metric("Masih lebih dari 30 hari", int((df["sisa_hari"] > 30).sum()))

        st.markdown("### Produk yang perlu diperhatikan")
        urgent = df[df["sisa_hari"] <= 30].sort_values("sisa_hari")
        if urgent.empty:
            st.success("Tidak ada produk yang masuk ambang pengingat 30 hari.")
        else:
            for _, row in urgent.iterrows():
                with st.container(border=True):
                    left, right = st.columns([3, 2])
                    left.markdown(f"**{row['nama_produk']}**")
                    left.caption(f"{row['kategori']} • {row['jenis_tanggal']}")
                    left.write(f"Tanggal batas: **{row['tanggal_batas'].strftime('%d-%m-%Y')}**")
                    days = int(row["sisa_hari"])
                    if days < 0:
                        right.error(f"Melewati tanggal acuan {abs(days)} hari")
                    elif days == 0:
                        right.warning("Tanggal acuan adalah hari ini")
                    else:
                        right.warning(f"Tersisa {days} hari")

        st.markdown("### Seluruh produk")
        display = df[["nama_produk", "kategori", "jenis_tanggal", "tanggal_batas", "sisa_hari", "status"]].copy()
        display["tanggal_batas"] = display["tanggal_batas"].apply(lambda d: d.strftime("%d-%m-%Y"))
        st.dataframe(display, use_container_width=True, hide_index=True)

elif menu == "Tambah Produk":
    st.subheader("Tambah Produk Baru")
    st.write("Ambil gambar label produk. Pastikan tulisan dan tanggal terlihat jelas.")

    camera_image = st.camera_input("Ambil foto label produk")
    uploaded_image = st.file_uploader(
        "Atau unggah foto label dari laptop",
        type=["png", "jpg", "jpeg"]
    )

    image_source = camera_image if camera_image is not None else uploaded_image
    ocr_text = ""
    candidates = []

    if image_source is not None:
        pil_image = Image.open(image_source).convert("RGB")
        st.markdown("#### Gambar asli")
        st.image(pil_image, use_container_width=True)

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("Proses gambar dan baca teks (OCR)", type="primary"):
                try:
                    processed = preprocess_image(pil_image)
                    st.session_state["processed_image"] = processed
                    st.session_state["ocr_text"] = extract_text(processed)
                    st.session_state["ocr_candidates"] = find_date_candidates(st.session_state["ocr_text"])
                    st.session_state["ocr_ran"] = True
                except Exception as exc:
                    st.error(f"Gagal memproses gambar: {exc}")

        if st.session_state.get("ocr_ran", False):
            with col_b:
                st.markdown("#### Hasil prapemrosesan")
                st.image(st.session_state["processed_image"], clamp=True, use_container_width=True)

            st.markdown("#### Hasil pembacaan OCR")
            st.text_area("Teks yang berhasil dibaca", st.session_state.get("ocr_text", ""), height=140)
            candidates = st.session_state.get("ocr_candidates", [])
            if candidates:
                st.info("Kandidat tanggal yang ditemukan: " + ", ".join(candidates))
                st.caption("Periksa tanggal pada kemasan. OCR dapat salah membaca angka atau format tanggal.")
            else:
                st.warning("Tanggal belum berhasil dikenali. Masukkan tanggal secara manual pada formulir.")

    st.divider()
    st.markdown("### Konfirmasi data produk")
    st.caption("Semua kolom di bawah harus diperiksa. Hasil OCR tidak langsung disimpan.")

    with st.form("product_form", clear_on_submit=True):
        name = st.text_input("Nama produk", placeholder="Contoh: Susu UHT")
        category = st.selectbox(
            "Kategori",
            ["Makanan/Minuman", "Obat bebas", "Kosmetik", "Produk kebersihan", "Lainnya"]
        )
        date_type = st.radio(
            "Jenis tanggal yang dicatat",
            ["Tanggal kedaluwarsa pada kemasan", "Masa penggunaan setelah dibuka"],
            help="Pilih masa setelah dibuka hanya jika label/petunjuk produsen mencantumkan durasi setelah kemasan dibuka."
        )

        if date_type == "Tanggal kedaluwarsa pada kemasan":
            expiry_date = st.date_input("Tanggal kedaluwarsa", value=date.today() + timedelta(days=30))
            opened_date = None
            months = None
            due_date = expiry_date
            type_db = "Kedaluwarsa pada kemasan"
        else:
            opened_date = st.date_input("Tanggal produk mulai dibuka", value=date.today())
            months = st.number_input("Durasi setelah dibuka (bulan)", min_value=1, max_value=60, value=6, step=1)
            due_date = add_months(opened_date, int(months))
            expiry_date = None
            type_db = "Masa penggunaan setelah dibuka"
            st.info(f"Tanggal batas hasil perhitungan: **{due_date.strftime('%d-%m-%Y')}**. Pastikan durasi sesuai petunjuk produsen.")

        notes = st.text_area("Catatan (opsional)", placeholder="Contoh: Simpan di lemari pendingin.")
        submitted = st.form_submit_button("Simpan produk", type="primary")

    if submitted:
        if not name.strip():
            st.error("Nama produk wajib diisi.")
        else:
            try:
                add_product(
                    nama_produk=name.strip(),
                    kategori=category,
                    jenis_tanggal=type_db,
                    tanggal_batas=due_date,
                    tanggal_dibuka=opened_date,
                    durasi_bulan=months,
                    catatan=notes.strip()
                )
                st.success(f"Produk **{name.strip()}** berhasil disimpan.")
                st.session_state["ocr_ran"] = False
                st.session_state["ocr_text"] = ""
                st.session_state["ocr_candidates"] = []
            except Exception as exc:
                st.error(f"Data gagal disimpan: {exc}")

elif menu == "Inventaris Produk":
    st.subheader("Inventaris Produk")
    products = get_products()
    if not products:
        st.info("Database masih kosong.")
    else:
        today = date.today()
        for item in products:
            due = date.fromisoformat(item["tanggal_batas"])
            days = days_remaining(due, today)
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 2, 1])
                with col1:
                    st.markdown(f"**{item['nama_produk']}**")
                    st.caption(f"{item['kategori']} • {item['jenis_tanggal']}")
                    st.write(f"Tanggal batas: {due.strftime('%d-%m-%Y')}")
                    if item.get("catatan"):
                        st.caption(f"Catatan: {item['catatan']}")
                with col2:
                    status_badge(days)
                with col3:
                    if st.button("Hapus", key=f"delete_{item['id']}"):
                        delete_product(item["id"])
                        st.success("Produk dihapus.")
                        st.rerun()

elif menu == "Petunjuk Penggunaan":
    st.subheader("Petunjuk Penggunaan")
    st.markdown("""
    1. Buka menu **Tambah Produk**.
    2. Ambil foto label menggunakan webcam atau unggah foto dari laptop.
    3. Tekan **Proses gambar dan baca teks (OCR)**.
    4. Periksa hasil prapemrosesan dan teks OCR.
    5. Isi nama produk dan pilih jenis tanggal yang tepat.
    6. Periksa kembali tanggal sebelum menekan **Simpan produk**.
    7. Buka **Dashboard** untuk melihat sisa hari dan peringatan.
    8. Buka **Inventaris Produk** untuk melihat atau menghapus catatan.

    **Catatan penting:**
    - OCR adalah alat bantu, bukan penentu tanggal yang pasti.
    - Jangan menganggap tanggal produksi sebagai tanggal kedaluwarsa.
    - Masa penggunaan setelah dibuka harus mengikuti petunjuk label/produsen.
    - Status aplikasi hanya mengingatkan berdasarkan tanggal yang dimasukkan, bukan memastikan keamanan produk.
    - Pengingat dalam versi ini muncul di dashboard saat aplikasi sedang dibuka.
    """)
    st.markdown("### Lokasi database")
    st.code("data/inventory.db")
    st.markdown("### Ambang pengingat bawaan")
    st.write("- Lebih dari 30 hari: masih lama")
    st.write("- 8–30 hari: mendekati")
    st.write("- 1–7 hari: segera periksa")
    st.write("- 0 hari: tanggal acuan hari ini")
    st.write("- Kurang dari 0 hari: melewati tanggal acuan")
