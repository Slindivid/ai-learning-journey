# 📚 SQL Kütüphane Yönetim Sistemi

SQL öğrenme yolculuğumun ilk projesi: ilişkisel bir kütüphane veritabanı. Python'un yerleşik `sqlite3` modülüyle çalışır, ek kurulum gerekmez.

## Öğrenilen Konular

| Konu | Dosya |
|---|---|
| Tablo tasarımı, PRIMARY/FOREIGN KEY, UNIQUE, CHECK | `sql/01_schema.sql` |
| 1:N ve N:N ilişkiler (ara tablo) | `kitap_yazar` tablosu |
| INDEX, TRIGGER, VIEW | `sql/01_schema.sql` |
| SELECT, WHERE, LIKE, BETWEEN, IN, ORDER BY, LIMIT | `queries/01_temel.sql` |
| INNER / LEFT JOIN, GROUP_CONCAT | `queries/02_join.sql` |
| GROUP BY, HAVING, COUNT/AVG/MIN/MAX | `queries/03_gruplama.sql` |
| Alt sorgu, CTE, Window Functions (RANK, SUM OVER), EXISTS | `queries/04_ileri.sql` |
| Python'dan parametreli sorgu (SQL injection koruması), transaction | `kutuphane.py` |

## Veritabanı Şeması

```
kategoriler 1───N kitaplar N───N yazarlar   (kitap_yazar ara tablosu)
                     │
                     N
                   odunc  N───1 uyeler
```

- **Trigger'lar:** Ödünç verilince stok düşer, iade edilince artar, stok 0 ise işlem reddedilir.
- **View:** `v_aktif_odunc` şu an ödünçte olan kitapları ve gecikme gününü gösterir.

## Çalıştırma

```bash
python kutuphane.py kur                      # veritabanını oluştur
python kutuphane.py sorgu queries/04_ileri.sql
python kutuphane.py aktif                    # ödünçteki kitaplar
python kutuphane.py odunc 5 2                # 5 no'lu kitabı 2 no'lu üyeye ver
python kutuphane.py iade 3                   # 3 no'lu işlemi iade al
```

## Testler

```bash
pip install pytest
pytest -v
```
