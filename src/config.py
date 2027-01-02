"""Konfigurasi dasar chatbot DOKTER HAMA."""

import os
from dotenv import load_dotenv

# Membaca nilai BOT_TOKEN dari file .env.
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
