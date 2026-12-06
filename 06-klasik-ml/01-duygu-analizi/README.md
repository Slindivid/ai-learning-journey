# 01 — Duygu Analizi Sınıflandırıcı

Türkçe bir cümlenin **olumlu** mu **olumsuz** mu olduğunu tahmin eden küçük bir scikit-learn projesi.

## Çalıştır
```bash
pip install scikit-learn
python kod.py
```

## Adımlar
1. **Veri:** 70 elle yazılmış cümle (35 olumlu, 35 olumsuz)
2. **Bölme:** `train_test_split` ile %75 eğitim, %25 test
3. **Vektörleştirme:** `TfidfVectorizer(analyzer="char_wb")` — Türkçe ekler için harf parçaları
4. **Model:** `LogisticRegression`
5. **Değerlendirme:** doğruluk + `classification_report`
6. **Yorum:** modelin en çok önem verdiği harf parçaları
7. **Deneme:** yeni cümlelerle tahmin

## Örnek çıktı
```
Doğruluk: 0.67
'film çok güzeldi'                 -> olumlu  (0.89)
'ürün kötü çıktı'                  -> olumsuz (0.16)
```
Doğruluk düşük çünkü veri çok az. Gerçek projelerde binlerce cümle kullanılır.
