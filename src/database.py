"""Penyimpanan data pesanan chatbot Telegram DOKTER HAMA menggunakan SQLite."""

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "dokter_hama.db"


def _koneksi():
    """Membuka koneksi database dan mengaktifkan foreign key."""
    koneksi = sqlite3.connect(DB_PATH)
    koneksi.row_factory = sqlite3.Row
    koneksi.execute("PRAGMA foreign_keys = ON")
    return koneksi


def init_db() -> None:
    """Membuat tabel pesanan jika belum tersedia."""
    with _koneksi() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pesanan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode_pesanan TEXT UNIQUE,
                nama TEXT NOT NULL,
                nomor_kontak TEXT NOT NULL,
                alamat TEXT NOT NULL,
                jenis_hama TEXT NOT NULL,
                nama_hama_lainnya TEXT,
                kondisi_rayap TEXT,
                jenis_gejala TEXT,
                segmentasi_lokasi TEXT NOT NULL,
                segmentasi_lainnya TEXT,
                butuh_jadwal_survey INTEGER NOT NULL DEFAULT 0,
                jadwal_survey TEXT,
                dibuat_pada TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_order(data: dict[str, Any]) -> str:
    """
    Menyimpan data dari context.user_data milik bot.py.

    Key yang digunakan harus sesuai dengan bot.py:
    nama, nomor_kontak, alamat, jenis_hama, nama_hama_lainnya,
    kondisi_rayap, jenis_gejala, segmentasi_lokasi,
    segmentasi_lainnya, butuh_jadwal_survey, jadwal_survey.

    Mengembalikan kode pesanan, misalnya DH-0001.
    """
    if not isinstance(data, dict):
        raise TypeError("Data pesanan harus berupa dictionary.")

    wajib = ("nama", "nomor_kontak", "alamat", "jenis_hama", "segmentasi_lokasi")
    kosong = [key for key in wajib if not str(data.get(key) or "").strip()]
    if kosong:
        raise ValueError(
            "Data wajib belum lengkap: " + ", ".join(kosong)
        )

    init_db()

    with _koneksi() as conn:
        cursor = conn.execute(
            """
            INSERT INTO pesanan (
                nama,
                nomor_kontak,
                alamat,
                jenis_hama,
                nama_hama_lainnya,
                kondisi_rayap,
                jenis_gejala,
                segmentasi_lokasi,
                segmentasi_lainnya,
                butuh_jadwal_survey,
                jadwal_survey
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(data["nama"]).strip(),
                str(data["nomor_kontak"]).strip(),
                str(data["alamat"]).strip(),
                str(data["jenis_hama"]).strip(),
                data.get("nama_hama_lainnya"),
                data.get("kondisi_rayap"),
                data.get("jenis_gejala"),
                str(data["segmentasi_lokasi"]).strip(),
                data.get("segmentasi_lainnya"),
                1 if data.get("butuh_jadwal_survey") else 0,
                data.get("jadwal_survey"),
            ),
        )

        nomor = cursor.lastrowid
        kode_pesanan = f"DH-{nomor:04d}"
        conn.execute(
            "UPDATE pesanan SET kode_pesanan = ? WHERE id = ?",
            (kode_pesanan, nomor),
        )

    return kode_pesanan
