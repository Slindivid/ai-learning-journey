from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import aktif_kullanici
from ..models import Kullanici
from ..schemas import KullaniciCikti, KullaniciKayit, Token
from ..security import sifre_dogrula, sifre_hashle, token_olustur

router = APIRouter(prefix="/auth", tags=["Kimlik Doğrulama"])


@router.post("/kayit", response_model=KullaniciCikti, status_code=status.HTTP_201_CREATED)
def kayit(veri: KullaniciKayit, db: Session = Depends(get_db)):
    if db.scalar(select(Kullanici).where(Kullanici.email == veri.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Bu email zaten kayıtlı")
    kullanici = Kullanici(email=veri.email, ad=veri.ad, sifre_hash=sifre_hashle(veri.sifre))
    db.add(kullanici)
    db.commit()
    db.refresh(kullanici)
    return kullanici


@router.post("/giris", response_model=Token)
def giris(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2 standardı gereği form alanı adı 'username' (email yazılır) ve 'password'."""
    kullanici = db.scalar(select(Kullanici).where(Kullanici.email == form.username))
    if not kullanici or not sifre_dogrula(form.password, kullanici.sifre_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Email veya şifre hatalı")
    return Token(access_token=token_olustur(kullanici.id))


@router.get("/ben", response_model=KullaniciCikti)
def ben(kullanici: Kullanici = Depends(aktif_kullanici)):
    return kullanici
