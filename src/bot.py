"""Alur percakapan utama chatbot Telegram layanan pelanggan DOKTER HAMA.

File ini menghubungkan modul yang dikerjakan anggota tim:
- keyboards.py       (Zufar)
- service_logic.py   (Zufar)
- database.py        (Ghifari)
- admin.py           (Ghifari)
"""

import logging
import re
from typing import Optional

from telegram import ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN
import states
from keyboards import (
    keyboard_hama,
    keyboard_jadwal,
    keyboard_rayap,
    keyboard_segmentasi,
)
from service_logic import (
    perlu_gejala,
    perlu_nama_hama,
    perlu_nama_segmentasi,
)
from database import init_db, save_order
from admin import kirim_notifikasi


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


PILIHAN_HAMA = ["Rayap", "Nyamuk", "Tikus", "Kecoa", "Ular", "Lainnya"]
PILIHAN_RAYAP = ["Pra-konstruksi", "Pasca-konstruksi"]
PILIHAN_SEGMENTASI = [
    "Rumah", "Restoran", "Rumah Sakit", "Hotel", "Pabrik", "Lainnya"
]
PILIHAN_JADWAL = ["YA", "TIDAK"]


def cocokkan_pilihan(teks: str, daftar_pilihan: list[str]) -> Optional[str]:
    """Mengembalikan label pilihan yang benar tanpa membedakan huruf besar/kecil."""
    teks_bersih = teks.strip().casefold()
    for pilihan in daftar_pilihan:
        if teks_bersih == pilihan.casefold():
            return pilihan
    return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Memulai atau mengulang percakapan dari awal."""
    context.user_data.clear()

    await update.message.reply_text(
        "Halo! Selamat datang di Layanan Pelanggan DOKTER HAMA.\n\n"
        "Kami akan membantu mencatat keluhan hama dan permintaan survei.\n"
        "Silakan masukkan nama lengkap Anda:",
        reply_markup=ReplyKeyboardRemove(),
    )
    return states.NAMA


async def help_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Menampilkan bantuan tanpa mengakhiri percakapan yang sedang berjalan."""
    await update.message.reply_text(
        "Panduan pengisian chatbot DOKTER HAMA:\n\n"
        "1. Ikuti pertanyaan bot secara berurutan.\n"
        "2. Pilih jawaban dengan menekan tombol yang tersedia.\n"
        "3. Untuk pertanyaan isian, kirim jawaban dalam bentuk teks.\n"
        "4. Ketik /cancel untuk membatalkan pengisian.\n"
        "5. Ketik /start untuk mengulang dari awal."
    )


async def terima_nama(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    nama = update.message.text.strip()
    if len(nama) < 2:
        await update.message.reply_text(
            "Nama sepertinya terlalu singkat. Silakan masukkan nama lengkap Anda:"
        )
        return states.NAMA

    context.user_data["nama"] = nama
    await update.message.reply_text(
        "Terima kasih. Sekarang masukkan nomor kontak/WhatsApp yang bisa dihubungi.\n"
        "Contoh: 081234567890"
    )
    return states.KONTAK


async def terima_kontak(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    nomor = update.message.text.strip()
    jumlah_digit = len(re.sub(r"\D", "", nomor))

    if not 8 <= jumlah_digit <= 15:
        await update.message.reply_text(
            "Nomor kontak belum sesuai. Masukkan nomor yang terdiri dari 8–15 angka.\n"
            "Contoh: 081234567890"
        )
        return states.KONTAK

    context.user_data["nomor_kontak"] = nomor
    await update.message.reply_text("Silakan masukkan alamat lokasi yang membutuhkan layanan:")
    return states.ALAMAT


async def terima_alamat(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    alamat = update.message.text.strip()
    if len(alamat) < 5:
        await update.message.reply_text(
            "Alamat terlalu singkat. Mohon masukkan alamat lokasi dengan lebih jelas:"
        )
        return states.ALAMAT

    context.user_data["alamat"] = alamat
    await update.message.reply_text(
        "Terima kasih. Silakan pilih jenis hama yang dikeluhkan:",
        reply_markup=keyboard_hama(),
    )
    return states.JENIS_HAMA


async def pilih_jenis_hama(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    jenis_hama = cocokkan_pilihan(update.message.text, PILIHAN_HAMA)

    if jenis_hama is None:
        await update.message.reply_text(
            "Pilihan belum sesuai. Silakan tekan salah satu tombol jenis hama berikut:",
            reply_markup=keyboard_hama(),
        )
        return states.JENIS_HAMA

    context.user_data["jenis_hama"] = jenis_hama

    # Jalur khusus Rayap: pilih kondisi bangunan, tanpa mengisi gejala.
    if jenis_hama == "Rayap":
        await update.message.reply_text(
            "Anda memilih Rayap. Silakan pilih kondisi bangunan:",
            reply_markup=keyboard_rayap(),
        )
        return states.KONDISI_RAYAP

    # Jalur hama lainnya: bila memilih Lainnya, minta nama hama terlebih dahulu.
    if perlu_nama_hama(jenis_hama):
        await update.message.reply_text(
            "Silakan ketik nama hama yang ingin dilaporkan:",
            reply_markup=ReplyKeyboardRemove(),
        )
        return states.NAMA_HAMA_LAINNYA

    # Hama selain Rayap wajib mengisi gejala.
    if perlu_gejala(jenis_hama):
        await update.message.reply_text(
            f"Silakan jelaskan jenis gejala atau tanda keberadaan {jenis_hama} "
            "yang ditemukan di lokasi:",
            reply_markup=ReplyKeyboardRemove(),
        )
        return states.GEJALA

    # Pengaman apabila aturan layanan diubah pada modul service_logic.py.
    await update.message.reply_text(
        "Silakan pilih segmentasi lokasi:",
        reply_markup=keyboard_segmentasi(),
    )
    return states.SEGMENTASI


async def terima_kondisi_rayap(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    kondisi = cocokkan_pilihan(update.message.text, PILIHAN_RAYAP)

    if kondisi is None:
        await update.message.reply_text(
            "Silakan pilih Pra-konstruksi atau Pasca-konstruksi menggunakan tombol:",
            reply_markup=keyboard_rayap(),
        )
        return states.KONDISI_RAYAP

    context.user_data["kondisi_rayap"] = kondisi
    # Sesuai flowchart: Rayap langsung menuju segmentasi, tanpa pertanyaan gejala.
    await update.message.reply_text(
        "Silakan pilih segmentasi lokasi layanan:",
        reply_markup=keyboard_segmentasi(),
    )
    return states.SEGMENTASI


async def terima_nama_hama_lainnya(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    nama_hama = update.message.text.strip()
    if len(nama_hama) < 2:
        await update.message.reply_text("Nama hama terlalu singkat. Silakan ketik kembali:")
        return states.NAMA_HAMA_LAINNYA

    context.user_data["nama_hama_lainnya"] = nama_hama
    await update.message.reply_text(
        f"Baik, hama yang dilaporkan adalah {nama_hama}.\n"
        "Sekarang jelaskan gejala atau tanda keberadaannya di lokasi:"
    )
    return states.GEJALA


async def terima_gejala(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    gejala = update.message.text.strip()
    if len(gejala) < 3:
        await update.message.reply_text(
            "Mohon jelaskan gejala dengan sedikit lebih lengkap, misalnya "
            "'terdapat banyak kotoran tikus di plafon dapur'."
        )
        return states.GEJALA

    context.user_data["jenis_gejala"] = gejala
    await update.message.reply_text(
        "Silakan pilih segmentasi lokasi layanan:",
        reply_markup=keyboard_segmentasi(),
    )
    return states.SEGMENTASI


async def pilih_segmentasi(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    segmentasi = cocokkan_pilihan(update.message.text, PILIHAN_SEGMENTASI)

    if segmentasi is None:
        await update.message.reply_text(
            "Pilihan belum sesuai. Silakan pilih salah satu segmentasi berikut:",
            reply_markup=keyboard_segmentasi(),
        )
        return states.SEGMENTASI

    context.user_data["segmentasi_lokasi"] = segmentasi

    if perlu_nama_segmentasi(segmentasi):
        await update.message.reply_text(
            "Silakan ketik jenis segmentasi/lokasi usaha atau bangunan Anda:",
            reply_markup=ReplyKeyboardRemove(),
        )
        return states.SEGMENTASI_LAINNYA

    await update.message.reply_text(
        "Apakah Anda ingin menentukan jadwal survei area?",
        reply_markup=keyboard_jadwal(),
    )
    return states.JADWAL_CHOICE


async def terima_segmentasi_lainnya(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    segmentasi_lainnya = update.message.text.strip()
    if len(segmentasi_lainnya) < 2:
        await update.message.reply_text(
            "Isian terlalu singkat. Silakan ketik jenis lokasi/bangunan Anda:"
        )
        return states.SEGMENTASI_LAINNYA

    context.user_data["segmentasi_lainnya"] = segmentasi_lainnya
    await update.message.reply_text(
        "Apakah Anda ingin menentukan jadwal survei area?",
        reply_markup=keyboard_jadwal(),
    )
    return states.JADWAL_CHOICE


async def simpan_dan_selesaikan(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    """Menyimpan data terlebih dahulu, kemudian mencoba mengabari Admin."""
    data = dict(context.user_data)

    try:
        kode_pesanan = save_order(data)
    except Exception:
        logger.exception("Gagal menyimpan data pesanan ke database")
        await update.message.reply_text(
            "Maaf, terjadi kendala saat menyimpan data Anda. "
            "Data belum dapat dipastikan tersimpan. Silakan coba kembali dengan /start.",
            reply_markup=ReplyKeyboardRemove(),
        )
        context.user_data.clear()
        return ConversationHandler.END

    notifikasi_berhasil = True
    try:
        await kirim_notifikasi(context, kode_pesanan, data)
    except Exception:
        notifikasi_berhasil = False
        logger.exception("Data tersimpan, tetapi notifikasi Admin gagal dikirim")

    if notifikasi_berhasil:
        pesan_akhir = (
            "Terima kasih! Data Anda berhasil disimpan dan notifikasi telah "
            "dikirim kepada Admin DOKTER HAMA.\n\n"
            f"Kode pesanan Anda: {kode_pesanan}\n"
            "Tim kami akan menindaklanjuti permintaan Anda."
        )
    else:
        pesan_akhir = (
            "Terima kasih! Data Anda berhasil disimpan.\n\n"
            f"Kode pesanan Anda: {kode_pesanan}\n"
            "Namun, notifikasi otomatis kepada Admin sedang mengalami kendala. "
            "Tim perlu memeriksanya."
        )

    await update.message.reply_text(
        pesan_akhir,
        reply_markup=ReplyKeyboardRemove(),
    )
    context.user_data.clear()
    return ConversationHandler.END


async def pilih_jadwal(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    pilihan = cocokkan_pilihan(update.message.text, PILIHAN_JADWAL)

    if pilihan is None:
        await update.message.reply_text(
            "Silakan pilih YA atau TIDAK menggunakan tombol berikut:",
            reply_markup=keyboard_jadwal(),
        )
        return states.JADWAL_CHOICE

    if pilihan == "YA":
        context.user_data["butuh_jadwal_survey"] = True
        await update.message.reply_text(
            "Silakan masukkan tanggal dan waktu survei yang Anda harapkan.\n"
            "Contoh: 5 Januari 2027, pukul 10.00",
            reply_markup=ReplyKeyboardRemove(),
        )
        return states.JADWAL_TEXT

    # Jika TIDAK, jadwal tetap None tetapi data pelanggan tetap disimpan.
    context.user_data["butuh_jadwal_survey"] = False
    context.user_data["jadwal_survey"] = None
    return await simpan_dan_selesaikan(update, context)


async def terima_jadwal(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    jadwal = update.message.text.strip()
    if len(jadwal) < 3:
        await update.message.reply_text(
            "Jadwal terlalu singkat. Masukkan tanggal dan waktu survei yang Anda harapkan:"
        )
        return states.JADWAL_TEXT

    context.user_data["butuh_jadwal_survey"] = True
    context.user_data["jadwal_survey"] = jadwal
    return await simpan_dan_selesaikan(update, context)


async def cancel(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> int:
    """Membatalkan pengisian dan menghapus data sementara percakapan."""
    context.user_data.clear()
    await update.message.reply_text(
        "Pengisian data dibatalkan. Ketik /start jika ingin memulai kembali.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return ConversationHandler.END


async def perintah_tidak_dikenal(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    await update.message.reply_text(
        "Perintah belum dikenali. Ketik /help untuk melihat panduan atau /cancel untuk membatalkan."
    )


async def pesan_bukan_teks(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    await update.message.reply_text(
        "Mohon jawab menggunakan teks atau tombol pilihan yang tersedia."
    )


def buat_conversation_handler() -> ConversationHandler:
    """Mendaftarkan semua tahap percakapan dan perpindahan state."""
    teks = filters.TEXT & ~filters.COMMAND

    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            states.NAMA: [MessageHandler(teks, terima_nama)],
            states.KONTAK: [MessageHandler(teks, terima_kontak)],
            states.ALAMAT: [MessageHandler(teks, terima_alamat)],
            states.JENIS_HAMA: [MessageHandler(teks, pilih_jenis_hama)],
            states.KONDISI_RAYAP: [MessageHandler(teks, terima_kondisi_rayap)],
            states.NAMA_HAMA_LAINNYA: [MessageHandler(teks, terima_nama_hama_lainnya)],
            states.GEJALA: [MessageHandler(teks, terima_gejala)],
            states.SEGMENTASI: [MessageHandler(teks, pilih_segmentasi)],
            states.SEGMENTASI_LAINNYA: [MessageHandler(teks, terima_segmentasi_lainnya)],
            states.JADWAL_CHOICE: [MessageHandler(teks, pilih_jadwal)],
            states.JADWAL_TEXT: [MessageHandler(teks, terima_jadwal)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            CommandHandler("help", help_command),
            MessageHandler(filters.COMMAND, perintah_tidak_dikenal),
            MessageHandler(~filters.TEXT, pesan_bukan_teks),
        ],
        allow_reentry=True,
        per_chat=True,
        per_user=True,
    )


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN belum diatur. Isi BOT_TOKEN di file .env terlebih dahulu."
        )

    # Membuat tabel database sebelum bot menerima pesan.
    init_db()

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        # ConversationHandler perlu memproses update secara berurutan.
        .concurrent_updates(False)
        .build()
    )

    application.add_handler(buat_conversation_handler())

    logger.info("Chatbot Telegram DOKTER HAMA sedang berjalan...")
    application.run_polling()


if __name__ == "__main__":
    main()
