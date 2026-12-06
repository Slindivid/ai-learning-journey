# 07-01 · Sıfırdan Sinir Ağı (NumPy)

Hazır kütüphane (PyTorch vb.) olmadan, sadece NumPy ile **XOR** problemini öğrenen 2 katmanlı sinir ağı.

```
python kod.py
```

**Beklenen çıktı:** kayıp 0.28'den ~0.0001'e düşer; tahminler 0, 1, 1, 0'a yaklaşır.

| Bölüm | Ne yapar |
|---|---|
| 1 | `sigmoid` ve türevi |
| 2 | XOR verisi |
| 3 | Rastgele ağırlıklar (2 → 4 → 1) |
| 4 | İleri yayılım |
| 5 | Kayıp (ortalama kare hata) |
| 6 | Geri yayılım + gradyan inişi |
| 7 | Sonuçları yazdırma |
