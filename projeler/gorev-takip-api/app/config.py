"""Ayarlar ortam değişkenlerinden okunur (.env.example dosyasına bak)."""
import os

# DATABASE_URL verilmezse yerel SQLite dosyası kullanılır (kurulum gerektirmez).
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./gorev.db")
SECRET_KEY = os.getenv("SECRET_KEY", "gelistirme-icin-gizli-anahtar-degistir")
ALGORITHM = "HS256"
TOKEN_SURESI_DAKIKA = int(os.getenv("TOKEN_SURESI_DAKIKA", "60"))
