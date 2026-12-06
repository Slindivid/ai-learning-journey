"""Veritabanı bağlantısı ve oturum (session) yönetimi."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

# SQLite aynı bağlantının farklı thread'lerde kullanılmasına izin vermez; FastAPI için kapatıyoruz.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Her istek için yeni bir oturum açar, istek bitince kapatır (FastAPI dependency)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
