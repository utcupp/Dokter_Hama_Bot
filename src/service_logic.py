def _normalisasi(teks):
    """Merapikan teks agar pengecekan pilihan tidak sensitif huruf besar/kecil."""
    if teks is None:
        return ""
    return " ".join(str(teks).strip().lower().split())


def perlu_gejala(jenis_hama):
    """
    Menentukan apakah pengguna perlu ditanya gejala/kondisi hama.

    Sesuai alur chatbot:
    - Rayap: tidak perlu pertanyaan gejala; lanjut ke kondisi rayap.
    - Hama selain rayap: perlu pertanyaan gejala.
    """
    return _normalisasi(jenis_hama) != "rayap"


def perlu_nama_hama(jenis_hama):
    """True jika pengguna memilih 'Lainnya' dan perlu mengetik nama hama."""
    return _normalisasi(jenis_hama) == "lainnya"


def perlu_nama_segmentasi(segmentasi):
    """True jika pengguna memilih segmentasi 'Lainnya'."""
    return _normalisasi(segmentasi) == "lainnya"
