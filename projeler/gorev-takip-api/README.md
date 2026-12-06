# ✅ Görev Takip API

Full stack yolculuğumun **backend** projesi: kullanıcıların kayıt olup giriş yaptığı ve yalnızca kendi görevlerini yönettiği bir REST API.

**Teknolojiler:** FastAPI · SQLAlchemy 2.0 (ORM) · PostgreSQL / SQLite · Pydantic · JWT · pytest

## Öğrenilen Konular

| Konu | Dosya |
|---|---|
| REST API, HTTP metotları (GET/POST/PATCH/DELETE), durum kodları | `app/routers/` |
| ORM: Python sınıfı ↔ tablo, 1:N ilişki, cascade | `app/models.py` |
| Veri doğrulama (Pydantic), girdi/çıktı şemalarını ayırma | `app/schemas.py` |
| Dependency Injection (`Depends`): DB oturumu, giriş yapmış kullanıcı | `app/database.py`, `app/deps.py` |
| Şifre hash'leme (PBKDF2 + salt), JWT ile kimlik doğrulama | `app/security.py` |
| Yetkilendirme: herkes sadece kendi verisini görür | `gorev_bul()` |
| Filtreleme, arama, sıralama, sayfalama (pagination) | `GET /gorevler` |
| ORM ile GROUP BY / COUNT (SQL projesindeki bilgilerin karşılığı) | `GET /gorevler/istatistik` |
| Ortam değişkenleri ile ayar, Docker ile PostgreSQL | `app/config.py`, `docker-compose.yml` |
| API testleri, test veritabanı (dependency override) | `tests/test_api.py` |

## Uç Noktalar (Endpoints)

| Metot | Yol | Açıklama | Giriş gerekli |
|---|---|---|---|
| POST | `/auth/kayit` | Yeni kullanıcı | ❌ |
| POST | `/auth/giris` | Token al (form: `username`=email, `password`) | ❌ |
| GET | `/auth/ben` | Giriş yapan kullanıcı | ✅ |
| POST | `/gorevler` | Görev oluştur | ✅ |
| GET | `/gorevler` | Listele: `?durum=&oncelik=&ara=&sirala=-son_tarih&sayfa=1&boyut=10` | ✅ |
| GET | `/gorevler/istatistik` | Durumlara göre sayılar, gecikenler | ✅ |
| GET | `/gorevler/{id}` | Tek görev | ✅ |
| PATCH | `/gorevler/{id}` | Kısmi güncelleme | ✅ |
| DELETE | `/gorevler/{id}` | Sil | ✅ |

## Çalıştırma

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Tarayıcıda **http://127.0.0.1:8000/docs** adresini aç. Swagger arayüzünden tüm uç noktaları deneyebilirsin (sağ üstteki **Authorize** butonuyla giriş yap).

Varsayılan olarak `gorev.db` adlı bir SQLite dosyası kullanılır. **PostgreSQL** ile çalıştırmak için:

```bash
docker compose up -d
export DATABASE_URL=postgresql+psycopg2://gorev:gorev@localhost:5432/gorevdb
uvicorn app.main:app --reload
```

## Testler

```bash
pytest -v
```

## Kendin Dene

1. `Gorev` modeline `etiket` alanı ekle, şemaları ve filtreyi güncelle.
2. Görevler için N:N ilişkili ayrı bir `etiketler` tablosu yap (SQL projesindeki `kitap_yazar` gibi).
3. Alembic ekleyip `create_all` yerine migration kullan.
