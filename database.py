import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "inventory.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_produk TEXT NOT NULL,
                kategori TEXT NOT NULL,
                jenis_tanggal TEXT NOT NULL,
                tanggal_batas TEXT NOT NULL,
                tanggal_dibuka TEXT,
                durasi_bulan INTEGER,
                catatan TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

def add_product(nama_produk, kategori, jenis_tanggal, tanggal_batas,
                tanggal_dibuka=None, durasi_bulan=None, catatan=""):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO products
            (nama_produk, kategori, jenis_tanggal, tanggal_batas,
             tanggal_dibuka, durasi_bulan, catatan)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            nama_produk,
            kategori,
            jenis_tanggal,
            tanggal_batas.isoformat(),
            tanggal_dibuka.isoformat() if tanggal_dibuka else None,
            durasi_bulan,
            catatan
        ))
        conn.commit()

def get_products():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM products ORDER BY tanggal_batas ASC"
        ).fetchall()
        return [dict(row) for row in rows]

def delete_product(product_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        conn.commit()
