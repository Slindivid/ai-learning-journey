from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    # Her test için temiz, bellekte çalışan bir veritabanı
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, autoflush=False)

    def test_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = test_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def kullanici_olustur(client, email="ali@ornek.com", sifre="gizli1234"):
    client.post("/auth/kayit", json={"email": email, "ad": "Ali", "sifre": sifre})
    r = client.post("/auth/giris", data={"username": email, "password": sifre})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


# ---------- Kimlik doğrulama ----------
def test_kayit_ve_giris(client):
    r = client.post("/auth/kayit", json={"email": "a@b.com", "ad": "Ayşe", "sifre": "12345678"})
    assert r.status_code == 201
    assert "sifre" not in r.text and "sifre_hash" not in r.json()

    r = client.post("/auth/giris", data={"username": "a@b.com", "password": "12345678"})
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert client.get("/auth/ben", headers={"Authorization": f"Bearer {token}"}).json()["ad"] == "Ayşe"


def test_ayni_email_iki_kez_kayit_olamaz(client):
    veri = {"email": "a@b.com", "ad": "Ayşe", "sifre": "12345678"}
    client.post("/auth/kayit", json=veri)
    assert client.post("/auth/kayit", json=veri).status_code == 409


def test_yanlis_sifre(client):
    kullanici_olustur(client)
    r = client.post("/auth/giris", data={"username": "ali@ornek.com", "password": "yanlis999"})
    assert r.status_code == 401


def test_kisa_sifre_reddedilir(client):
    r = client.post("/auth/kayit", json={"email": "a@b.com", "ad": "Ay", "sifre": "123"})
    assert r.status_code == 422


def test_tokensiz_erisim_yok(client):
    assert client.get("/gorevler").status_code == 401
    assert client.get("/gorevler", headers={"Authorization": "Bearer sahte"}).status_code == 401


# ---------- Görevler (CRUD) ----------
def test_gorev_crud(client):
    h = kullanici_olustur(client)

    r = client.post("/gorevler", json={"baslik": "SQL çalış", "oncelik": "yuksek"}, headers=h)
    assert r.status_code == 201
    gid = r.json()["id"]
    assert r.json()["durum"] == "yapilacak"

    assert client.get(f"/gorevler/{gid}", headers=h).json()["baslik"] == "SQL çalış"

    r = client.patch(f"/gorevler/{gid}", json={"durum": "bitti"}, headers=h)
    assert r.json()["durum"] == "bitti"
    assert r.json()["baslik"] == "SQL çalış"  # gönderilmeyen alan değişmedi

    assert client.delete(f"/gorevler/{gid}", headers=h).status_code == 204
    assert client.get(f"/gorevler/{gid}", headers=h).status_code == 404


def test_baskasinin_gorevine_erisilemez(client):
    ali = kullanici_olustur(client, "ali@ornek.com")
    veli = kullanici_olustur(client, "veli@ornek.com")
    gid = client.post("/gorevler", json={"baslik": "Ali'nin işi"}, headers=ali).json()["id"]

    assert client.get(f"/gorevler/{gid}", headers=veli).status_code == 404
    assert client.patch(f"/gorevler/{gid}", json={"durum": "bitti"}, headers=veli).status_code == 404
    assert client.delete(f"/gorevler/{gid}", headers=veli).status_code == 404
    assert client.get("/gorevler", headers=veli).json()["toplam"] == 0


def test_filtre_arama_siralama_sayfalama(client):
    h = kullanici_olustur(client)
    for i, (baslik, oncelik) in enumerate(
        [("Python oku", "dusuk"), ("SQL JOIN", "yuksek"), ("FastAPI öğren", "yuksek"),
         ("SQL index", "orta"), ("Docker", "orta")]
    ):
        client.post("/gorevler", json={"baslik": baslik, "oncelik": oncelik}, headers=h)

    assert client.get("/gorevler?oncelik=yuksek", headers=h).json()["toplam"] == 2
    assert client.get("/gorevler?ara=sql", headers=h).json()["toplam"] == 2

    r = client.get("/gorevler?sirala=baslik", headers=h).json()
    assert [g["baslik"] for g in r["kayitlar"]][0] == "Docker"

    r = client.get("/gorevler?boyut=2&sayfa=3", headers=h).json()
    assert r["toplam"] == 5 and len(r["kayitlar"]) == 1

    assert client.get("/gorevler?sirala=sifre_hash", headers=h).status_code == 422


def test_istatistik(client):
    h = kullanici_olustur(client)
    dun = (date.today() - timedelta(days=1)).isoformat()
    client.post("/gorevler", json={"baslik": "Gecikmiş", "son_tarih": dun}, headers=h)
    gid = client.post("/gorevler", json={"baslik": "Bitti ama geçmiş", "son_tarih": dun}, headers=h).json()["id"]
    client.patch(f"/gorevler/{gid}", json={"durum": "bitti"}, headers=h)
    client.post("/gorevler", json={"baslik": "Normal"}, headers=h)

    r = client.get("/gorevler/istatistik", headers=h).json()
    assert r["toplam"] == 3
    assert r["durumlara_gore"] == {"yapilacak": 2, "devam": 0, "bitti": 1}
    assert r["geciken"] == 1
