"""Ortak bağımlılıklar (dependency injection)."""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import Kullanici
from .security import token_coz

oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/giris")


def aktif_kullanici(token: str = Depends(oauth2), db: Session = Depends(get_db)) -> Kullanici:
    """Authorization: Bearer <token> başlığından kullanıcıyı bulur."""
    hata = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Geçersiz veya süresi dolmuş token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    kullanici_id = token_coz(token)
    if kullanici_id is None:
        raise hata
    kullanici = db.get(Kullanici, kullanici_id)
    if kullanici is None:
        raise hata
    return kullanici
