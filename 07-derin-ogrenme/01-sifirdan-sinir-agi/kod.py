"""Sıfırdan sinir ağı: sadece NumPy ile XOR problemini öğrenen 2 katmanlı ağ."""
import numpy as np

np.random.seed(42)  # her çalıştırmada aynı sonuç


# --- 1) Aktivasyon fonksiyonu ---
def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def sigmoid_turev(a):
    # a = sigmoid(z) ise, türev = a * (1 - a)
    return a * (1 - a)


# --- 2) Veri: XOR ---
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])  # 4 örnek, 2 girdi
y = np.array([[0], [1], [1], [0]])              # beklenen çıktılar


# --- 3) Ağırlıklar: 2 girdi -> 4 gizli nöron -> 1 çıktı ---
W1 = np.random.randn(2, 4)
b1 = np.zeros((1, 4))
W2 = np.random.randn(4, 1)
b2 = np.zeros((1, 1))


# --- 4) İleri yayılım ---
def ileri(X):
    a1 = sigmoid(X @ W1 + b1)   # gizli katman
    a2 = sigmoid(a1 @ W2 + b2)  # çıktı katmanı
    return a1, a2


# --- 5) Kayıp: ortalama kare hata ---
def kayip(tahmin, gercek):
    return np.mean((tahmin - gercek) ** 2)


# --- 6) Eğitim döngüsü (geri yayılım + gradyan inişi) ---
ogrenme_orani = 1.0

for adim in range(10001):
    a1, a2 = ileri(X)

    # Geri yayılım: hatayı çıktıdan girdiye doğru taşı
    d2 = (a2 - y) * sigmoid_turev(a2)        # çıktı katmanı hatası
    d1 = (d2 @ W2.T) * sigmoid_turev(a1)     # gizli katman hatası

    # Ağırlıkları hatanın tersi yönünde güncelle
    W2 -= ogrenme_orani * a1.T @ d2
    b2 -= ogrenme_orani * d2.sum(axis=0, keepdims=True)
    W1 -= ogrenme_orani * X.T @ d1
    b1 -= ogrenme_orani * d1.sum(axis=0, keepdims=True)

    if adim % 2000 == 0:
        print(f"adım {adim:5d} | kayıp = {kayip(a2, y):.4f}")


# --- 7) Sonuç ---
_, tahmin = ileri(X)
print("\nGirdi  -> Tahmin (Beklenen)")
for girdi, t, g in zip(X, tahmin, y):
    print(f"{girdi} -> {t[0]:.3f}  ({g[0]})")
