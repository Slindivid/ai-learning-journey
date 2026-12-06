"""Uygulama giriş noktası: uvicorn app.main:app --reload"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, engine
from .routers import auth, gorevler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Basitlik için tablolar açılışta oluşturulur. Gerçek projede Alembic (migration) kullanılır.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Görev Takip API",
    description="FastAPI + SQLAlchemy + JWT ile kullanıcıya özel görev yönetimi",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(gorevler.router)


@app.get("/", tags=["Sağlık"])
def saglik():
    return {"durum": "çalışıyor", "dokuman": "/docs"}
