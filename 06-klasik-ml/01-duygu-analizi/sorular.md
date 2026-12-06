# Duygu Analizi — Sorular

1. `fit_transform` eğitim verisinde, `transform` test verisinde kullanılıyor. Neden testte `fit` yapmıyoruz?
2. `stratify=etiketler` ne işe yarar? Silersen test setinde ne değişebilir?
3. `analyzer="char_wb"` yerine kelime bazlı (`analyzer="word"`) kullanınca doğruluk nasıl değişiyor? Neden?
4. `predict_proba` ile `predict` arasındaki fark ne?
5. "En olumlu 5" listesinde neden `"iyi"` gibi parçalar çıkıyor?

## Boz ve düzelt
- `random_state=42` yerine `7` yaz. Doğruluk değişiyor mu? Bu sana ne söylüyor?
- `C=10` yerine `C=0.1` yaz. Ne olur?
- Veriye 10 cümle daha ekle ve doğruluğu tekrar ölç.
- `LogisticRegression` yerine `from sklearn.naive_bayes import MultinomialNB` dene.
