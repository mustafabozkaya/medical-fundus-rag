# ODIR-5K Dataset Dokümantasyonu

## 📊 Dataset Genel Bakış

**ODIR-5K** (Ocular Disease Intelligent Recognition), 5000 hastanın göz fundus fotoğraflarından oluşan bir tıbbi görüntü datasetidir.

- **Kaynak**: Çin'deki çeşitli hastanelerden toplanan gerçek hasta verileri
- **Yayınlayan**: Shanggong Medical Technology Co., Ltd.
- **Yıl**: 2019 - Peking University "Intelligent Eye" yarışması
- **Eğitim**: 3500 hasta
- **Test**: 1500 hasta

---

## 🔤 Alan Açıklamaları

### Hasta Bilgileri

| Alan | Tip | Açıklama | Örnek |
|------|-----|----------|-------|
| `ID` | int | Hasta numarası | 0, 1, 2, ... |
| `Patient Age` | int | Hasta yaşı | 69, 57, 42 |
| `Patient Sex` | str | Cinsiyet | "Male", "Female" |

### Görüntüler

| Alan | Tip | Açıklama | Örnek |
|------|-----|----------|-------|
| `Left-Fundus` | str | Sol göz görüntü dosya adı | "0_left.jpg" |
| `Right-Fundus` | str | Sağ göz görüntü dosya adı | "0_right.jpg" |
| `filepath` | str | Görüntü tam yolu | "../input/.../0_right.jpg" |
| `filename` | str | Dosya adı | "0_right.jpg" |

### Tanı Anahtar Kelimeleri

| Alan | Tip | Açıklama | Örnek |
|------|-----|----------|-------|
| `Left-Diagnostic Keywords` | str | Sol göz tanı açıklaması | "cataract", "normal fundus" |
| `Right-Diagnostic Keywords` | str | Sağ göz tanı açıklaması | "normal fundus" |

---

## 🏥 Hastalık Kodları

### Kod Tablosu

| Kod | Hastalık (İngilizce) | Hastalık (Türkçe) | Açıklama |
|-----|----------------------|---------------------|----------|
| **N** | Normal | Normal | Sağlıklı göz |
| **D** | Diabetic Retinopathy | Diyabetik Retinopati | Diyabet kaynaklı retina hasarı |
| **G** | Glaucoma | Glokom | Göz içi basıncı artışı |
| **C** | Cataract | Katarakt | Mercek bulanıklığı |
| **A** | Age-related Macular Degeneration (AMD) | Yaşa Bağlı Makula Dejenerasyonu | Sarı nokta hastalığı |
| **H** | Hypertension | Hipertansiyon | Yüksek tansiyon |
| **M** | Myopia (Pathological) | Miyopi (Patolojik) | Şiddetli uzağı görememe |
| **O** | Other | Diğer | Yukarıdakiler dışındaki durumlar |

### Örnek Kodlama

```python
# Her satır için 8 adet binary (0/1) değer
# 1 = o hastalık var, 0 = yok

# Örnek: Diyabetik Retinopati
N=0, D=1, G=0, C=0, A=0, H=0, M=0, O=0
# "Diabetic Retinopathy"

# Örnek: Normal
N=1, D=0, G=0, C=0, A=0, H=0, M=0, O=0
# "Normal"
```

---

## 📈 Dataset Dağılımı

### Toplam Görüntü Sayıları

| Kod | Hastalık | Sol Göz | Sağ Göz | Toplam |
|-----|----------|---------|---------|--------|
| N | Normal | ~1135 | ~161 | ~1612 |
| D | Diyabetik Retinopati | ~1131 | ~162 | ~1616 |
| O | Diğer | ~944 | ~134 | ~1346 |
| G | Glokom | ~207 | ~30 | ~307 |
| C | Katarakt | ~211 | ~32 | ~243 |
| A | AMD | ~171 | ~25 | ~295 |
| M | Miyopi | ~177 | ~23 | ~249 |
| H | Hipertansiyon | ~94 | ~14 | ~138 |

*Not: Değerler yaklaşıktır, tam sayılar dataset versiyonuna göre değişebilir.*

---

## 📁 Dosya Yapısı

```
data/raw/
├── full_df.csv              # İşlenmiş metadata (CSV)
├── ODIR-5K/               # Orijinal Kaggle indirmesi
│   ├── data.xlsx           # Excel formatında orijinal veri
│   ├── Training Images/    # 7000 eğitim görüntüsü
│   └── Testing Images/     # 1000 test görüntüsü
└── preprocessed_images/    # Ön işlenmiş görüntüler (varsa)
```

---

## 🔄 Etiketleme Kuralları

1. **Multi-label**: Bir gözde birden fazla hastalık olabilir
2. **Paired data**: Her hastanın sol ve sağ gözü var
3. **Etiket kararı**:
   - Eğer bir göz "normal" ise, etiket diğer göze göre belirlenir
   - Sol göz normal + Sağ göz katarakt = Hasta kataraktlı olarak etiketlenir

---

## 🔗 Kaynaklar

- [Kaggle Dataset](https://www.kaggle.com/datasets/andrewmvd/ocular-disease-recognition-odir5k)
- [ODIR-2019 Grand Challenge](https://odir2019.grand-challenge.org/)
- [Paper - Deep Learning for Ocular Disease Classification](https://arxiv.org/abs/2207.07918)

---

## ⚠️ Uyarılar

1. Bu dataset araştırma amaçlıdır
2. Gerçek tıbbi teşhis yerine kullanılmamalıdır
3. Çin hastanelerinden toplanan veriler, farklı kamera markaları ile çekilmiştir (Canon, Zeiss, Kowa)
4. Görüntü çözünürlükleri farklılık gösterebilir
