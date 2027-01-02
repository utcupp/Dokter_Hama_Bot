"""Pengiriman notifikasi pesanan baru kepada Admin DOKTER HAMA."""

import os
from telegram.ext import ContextTypes
from dotenv import load_dotenv

load_dotenv()


def _ambil_admin_chat_id() -> int:
    """Membaca dan memvalidasi ADMIN_CHAT_ID dari file .env."""
    nilai = os.getenv("ADMIN_CHAT_ID", "").strip()
    if not nilai:
        raise RuntimeError(
            "ADMIN_CHAT_ID belum diatur. Tambahkan ID Telegram admin ke file .env."
        )

    try:
        return int(nilai)
    except ValueError as exc:
        raise ValueError("ADMIN_CHAT_ID harus berupa angka.") from exc


async def kirim_notifikasi(
    context: ContextTypes.DEFAULT_TYPE,
    kode_pesanan: str,
    data: dict,
) -> None:
    """
    Mengirim ringkasan pesanan ke chat Telegram Admin.

    Sengaja melempar exception jika konfigurasi atau pengiriman gagal.
    bot.py akan menangani kegagalan notifikasi tersebut.
    """
    chat_id = _ambil_admin_chat_id()

    jadwal = data.get("jadwal_survey") or "Tidak mengajukan jadwal survei"
    butuh_jadwal = "Ya" if data.get("butuh_jadwal_survey") else "Tidak"

    pesan = (
        "🔔 PESANAN BARU — DOKTER HAMA\n\n"
        f"Kode pesanan: {kode_pesanan}\n"
        f"Nama pelanggan: {data.get('nama') or '-'}\n"
        f"Nomor kontak: {data.get('nomor_kontak') or '-'}\n"
        f"Alamat: {data.get('alamat') or '-'}\n"
        f"Jenis hama: {data.get('jenis_hama') or '-'}\n"
        f"Nama hama lainnya: {data.get('nama_hama_lainnya') or '-'}\n"
        f"Kondisi rayap: {data.get('kondisi_rayap') or '-'}\n"
        f"Gejala: {data.get('jenis_gejala') or '-'}\n"
        f"Segmentasi lokasi: {data.get('segmentasi_lokasi') or '-'}\n"
        f"Segmentasi lainnya: {data.get('segmentasi_lainnya') or '-'}\n"
        f"Mengajukan jadwal survei: {butuh_jadwal}\n"
        f"Jadwal yang diminta: {jadwal}\n\n"
        "Catatan: jadwal yang ditulis pelanggan masih berupa permintaan "
        "dan perlu dikonfirmasi oleh Admin."
    )

    await context.bot.send_message(
        chat_id=chat_id,
        text=pesan,
    )
