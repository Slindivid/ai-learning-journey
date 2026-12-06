"""Pydantic şemaları: API'ye gelen/giden verinin doğrulanması.

Model (models.py) = veritabanındaki hali, Şema (schemas.py) = API'deki hali.
Örneğin şifre hash'i asla dışarı verilmez, bu yüzden KullaniciCikti'da yok.
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import Durum, Oncelik


# ---------- Kullanıcı ----------
class KullaniciKayit(BaseModel):
    email: EmailStr
    ad: str = Field(min_length=2, max_length=100)
    sifre: str = Field(min_length=8, max_length=128)


class KullaniciCikti(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    ad: str
    olusturma: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Görev ----------
class GorevOlustur(BaseModel):
    baslik: str = Field(min_length=1, max_length=200)
    aciklama: str | None = None
    oncelik: Oncelik = Oncelik.orta
    son_tarih: date | None = None


class GorevGuncelle(BaseModel):
    """Kısmi güncelleme (PATCH): sadece gönderilen alanlar değişir."""
    baslik: str | None = Field(default=None, min_length=1, max_length=200)
    aciklama: str | None = None
    durum: Durum | None = None
    oncelik: Oncelik | None = None
    son_tarih: date | None = None


class GorevCikti(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    baslik: str
    aciklama: str | None
    durum: Durum
    oncelik: Oncelik
    son_tarih: date | None
    olusturma: datetime
    guncelleme: datetime


class GorevListesi(BaseModel):
    toplam: int
    sayfa: int
    boyut: int
    kayitlar: list[GorevCikti]


class Istatistik(BaseModel):
    toplam: int
    durumlara_gore: dict[str, int]
    geciken: int
