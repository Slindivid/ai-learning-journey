"""Şifre hash'leme ve JWT token işlemleri."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from .config import ALGORITHM, SECRET_KEY, TOKEN_SURESI_DAKIKA

ITERASYON = 200_000


def sifre_hashle(sifre: str) -> str:
    """PBKDF2-SHA256 + rastgele salt. Çıktı: 'iterasyon$salt$hash'."""
    salt = secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", sifre.encode(), salt.encode(), ITERASYON).hex()
    return f"{ITERASYON}${salt}${h}"


def sifre_dogrula(sifre: str, kayitli: str) -> bool:
    iterasyon, salt, h = kayitli.split("$")
    yeni = hashlib.pbkdf2_hmac("sha256", sifre.encode(), salt.encode(), int(iterasyon)).hex()
    # compare_digest: zamanlama saldırılarına karşı sabit sürede karşılaştırır
    return hmac.compare_digest(yeni, h)


def token_olustur(kullanici_id: int) -> str:
    bitis = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_SURESI_DAKIKA)
    return jwt.encode({"sub": str(kullanici_id), "exp": bitis}, SECRET_KEY, algorithm=ALGORITHM)


def token_coz(token: str) -> int | None:
    """Geçerliyse kullanıcı id'sini, değilse None döner."""
    try:
        veri = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(veri["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
