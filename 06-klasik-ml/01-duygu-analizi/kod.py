# Duygu Analizi Sınıflandırıcı (scikit-learn)
# Amaç: Türkçe bir cümlenin olumlu mu olumsuz mu olduğunu tahmin etmek.
# Çalıştırma: pip install scikit-learn  ->  python kod.py

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# ---------------------------------------------------------------
# 1) VERİ: cümleler ve etiketleri (1 = olumlu, 0 = olumsuz)
# ---------------------------------------------------------------
olumlu = [
    "bu film harikaydı", "çok güzel bir gündü", "yemekler mükemmeldi",
    "kargo hızlı geldi teşekkürler", "ürün çok iyi çıktı", "personel çok ilgiliydi",
    "kesinlikle tavsiye ederim", "fiyatına göre çok kaliteli", "oyunculuk harika",
    "bayıldım tekrar alırım", "harika bir deneyimdi", "çok memnun kaldım",
    "lezzet çok iyiydi", "sorunsuz ve hızlı teslimat", "kitap çok güzel",
    "otel temiz ve güzeldi", "manzara mükemmeldi", "çok eğlendik", "her şey harikaydı",
    "gayet başarılı bir ürün", "çok beğendim", "mükemmel bir hizmet",
    "kalitesi çok iyi", "güzel ve kullanışlı", "herkese tavsiye ederim",
    "iyi ki almışım", "beklentimin üstünde", "çok başarılı olmuş",
    "hizmet çok güzeldi", "harika bir ürün", "memnun kaldım teşekkürler",
    "temiz ve kaliteli", "çok keyifliydi", "süper bir film", "güzel bir akşamdı",
]
olumsuz = [
    "bu film berbattı", "çok kötü bir gündü", "yemekler rezaletti",
    "kargo çok geç geldi", "ürün bozuk çıktı", "personel çok kabaydı",
    "kesinlikle tavsiye etmem", "fiyatına göre kalitesiz", "oyunculuk berbat",
    "param çöpe gitti", "berbat bir deneyimdi", "hiç memnun kalmadım",
    "lezzet çok kötüydü", "teslimat gecikti", "kitap çok sıkıcıydı",
    "otel kirli ve kötüydü", "hayal kırıklığı yaşadım", "çok sıkıldık", "her şey berbattı",
    "tam bir rezalet", "hiç beğenmedim", "kötü bir hizmet",
    "kalitesi çok kötü", "bozuk ve kullanışsız", "kimseye tavsiye etmem",
    "keşke almasaydım", "beklentimin altında", "çok başarısız olmuş",
    "hizmet çok kötüydü", "berbat bir ürün", "memnun kalmadım",
    "kirli ve kalitesiz", "çok sıkıcıydı", "rezalet bir film", "kötü bir akşamdı",
]

cumleler = olumlu + olumsuz
etiketler = [1] * len(olumlu) + [0] * len(olumsuz)
print("Toplam cümle:", len(cumleler))

# ---------------------------------------------------------------
# 2) BÖL: verinin %75'i ile öğren, %25'i ile sına
# ---------------------------------------------------------------
X_egitim, X_test, y_egitim, y_test = train_test_split(
    cumleler, etiketler, test_size=0.25, random_state=42, stratify=etiketler
)
print("Eğitim:", len(X_egitim), "| Test:", len(X_test))

# ---------------------------------------------------------------
# 3) METNİ SAYIYA ÇEVİR: TF-IDF
#    Her cümle, kelimelerin "önem puanlarından" oluşan bir vektöre dönüşür.
#    analyzer="char_wb", ngram_range=(2, 4): kelimeleri 2-4 harflik parçalara böler.
#    Türkçe ekli bir dil: "güzel", "güzeldi", "güzelmiş" farklı kelimeler ama
#    hepsi "güz", "üze", "zel" parçalarını paylaşır. Az veride bu çok işe yarar.
# ---------------------------------------------------------------
vektorlestirici = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
X_egitim_vek = vektorlestirici.fit_transform(X_egitim)  # öğren + dönüştür
X_test_vek = vektorlestirici.transform(X_test)          # sadece dönüştür
print("Sözlük boyutu:", len(vektorlestirici.vocabulary_))

# ---------------------------------------------------------------
# 4) MODEL: Lojistik regresyon
# ---------------------------------------------------------------
model = LogisticRegression(C=10)  # C büyüdükçe model veriye daha sıkı uyar
model.fit(X_egitim_vek, y_egitim)

# ---------------------------------------------------------------
# 5) DEĞERLENDİR
# ---------------------------------------------------------------
tahminler = model.predict(X_test_vek)
print(f"\nDoğruluk: {accuracy_score(y_test, tahminler):.2f}")
print(classification_report(y_test, tahminler,
                            target_names=["olumsuz", "olumlu"], zero_division=0))

# ---------------------------------------------------------------
# 6) MODEL NE ÖĞRENDİ? En olumlu ve en olumsuz harf parçaları
# ---------------------------------------------------------------
kelimeler = vektorlestirici.get_feature_names_out()
agirliklar = model.coef_[0]
sirali = sorted(zip(agirliklar, kelimeler))
print("En olumsuz 5:", [k for _, k in sirali[:5]])
print("En olumlu 5:", [k for _, k in sirali[-5:]])

# ---------------------------------------------------------------
# 7) YENİ CÜMLELERİ DENE
# ---------------------------------------------------------------
yeni = ["film çok güzeldi", "ürün kötü çıktı", "teslimat hızlıydı ama ürün bozuk"]
for cumle in yeni:
    vek = vektorlestirici.transform([cumle])
    olasilik = model.predict_proba(vek)[0][1]
    duygu = "olumlu" if olasilik >= 0.5 else "olumsuz"
    print(f"{cumle!r:40} -> {duygu} (olumlu olasılığı: {olasilik:.2f})")
