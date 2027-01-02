from telegram import ReplyKeyboardMarkup, KeyboardButton


def _buat_keyboard(pilihan, kolom=2):
    """Membuat keyboard pilihan Telegram dari daftar teks."""
    baris = [
        [KeyboardButton(teks) for teks in pilihan[i:i + kolom]]
        for i in range(0, len(pilihan), kolom)
    ]
    return ReplyKeyboardMarkup(
        baris,
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Pilih salah satu opsi..."
    )


def keyboard_hama():
    """Keyboard untuk memilih jenis hama."""
    pilihan = [
        "Rayap",
        "Nyamuk",
        "Tikus",
        "Kecoa",
        "Ular",
        "Lainnya",
    ]
    return _buat_keyboard(pilihan, kolom=2)


def keyboard_rayap():
    """Keyboard untuk memilih kondisi penanganan rayap."""
    pilihan = [
        "Pra-konstruksi",
        "Pasca-konstruksi",
    ]
    return _buat_keyboard(pilihan, kolom=1)


def keyboard_segmentasi():
    """Keyboard untuk memilih jenis lokasi/bangunan."""
    pilihan = [
        "Rumah",
        "Restoran",
        "Rumah Sakit",
        "Hotel",
        "Pabrik",
        "Lainnya",
    ]
    return _buat_keyboard(pilihan, kolom=2)


def keyboard_jadwal():
    """Keyboard untuk memilih apakah ingin mengajukan jadwal survei."""
    pilihan = [
        "YA",
        "TIDAK",
    ]
    return _buat_keyboard(pilihan, kolom=2)
