# Medical Fundus RAG - Gradio API Endpoints

## 📡 Mevcut Endpoint'ler

### 1. `analyze_fundus_image`
**Ana analiz endpoint'i - Görüntüden teşhis üretir**

```python
POST /gradio_api/analyze_fundus_image
```

#### Input Parametreleri:
| Parametre | Tip | Açıklama | Zorunlu |
|-----------|-----|----------|---------|
| `image` | numpy.ndarray | Fundus görüntüsü (RGB, uint8) | ✅ Evet |
| `age` | int | Hasta yaşı (örn: 65) | ❌ Hayır |
| `gender` | str | Cinsiyet: "Male" veya "Female" | ❌ Hayır |
| `eye` | str | Göz: "Left" veya "Right" | ❌ Hayır |
| `top_k` | int | Benzer vaka sayısı (1-20, varsayılan: 10) | ❌ Hayır |

#### Output:
```python
Tuple[
    str,           # medical_report (Markdown formatında)
    list,          # similar_images (benzer vaka görselleri)
    matplotlib.Figure  # disease_chart (hastalık dağılım grafiği)
]
```

#### İşlem Akışı:
1. **Görüntüyü Kaydet** → temp_fundus.jpg
2. **Embedding Oluştur** → BiomedCLIP (GPU)
3. **Benzer Vakaları Bul** → Qdrant'ta vektör araması
4. **Hastalık Dağılımı Analizi** → Sınıflandırma
5. **Gemini Raporu** → AI teşhis ve açıklama
6. **Güven Skoru** → İstatistiksel hesaplama
7. **Sonuçları Formatla** → Markdown rapor

---

### 2. `load_example`
**Örnek vaka yükleme endpoint'i**

```python
POST /gradio_api/load_example
```

#### Input:
| Parametre | Tip | Açıklama |
|-----------|-----|----------|
| `index` | int | Örnek indeksi (0 veya 1) |

#### Örnek Vakalar:
- **0**: Diabetic Retinopathy (65 yaş, Erkek, Sağ göz)
- **1**: Glaucoma (55 yaş, Kadın, Sol göz)

---

## 🔍 API Kullanım Örnekleri

### cURL ile Analiz:
```bash
# Önce görüntüyü base64'e çevir
curl -X POST http://localhost:7860/gradio_api/analyze_fundus_image \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {"path": "/path/to/fundus.jpg"},
      65,
      "Male",
      "Left",
      10
    ]
  }'
```

### Python ile Kullanım:
```python
from gradio_client import Client

client = Client("http://localhost:7860")

# Analiz yap
result = client.predict(
    "/path/to/fundus.jpg",  # image
    65,                      # age
    "Male",                  # gender
    "Left",                  # eye
    10,                      # top_k
    fn_index=1               # analyze_fundus_image
)

report, similar_cases, chart = result
print(report)
```

---

## 📊 Rapor Formatı (Markdown)

```markdown
# Medical Diagnosis Report

## Primary Diagnosis
**Diabetic Retinopathy**

### Confidence Score
**87.5%**

#### Confidence Breakdown
- **Similarity**: 0.92 (weight: 0.4) - High similarity with known cases
- **Consensus**: 0.85 (weight: 0.35) - Strong consensus among similar cases
- **Threshold**: 1.0 (weight: 0.25) - Above similarity threshold

## Clinical Reasoning
The image shows characteristics consistent with diabetic retinopathy 
including microaneurysms and retinal hemorrhages. The patient's age 
and the similarity to historical cases support this diagnosis.

## Supporting Evidence
- 7 out of 10 similar cases diagnosed with diabetic retinopathy
- Average similarity score: 0.87

## Recommended Follow-Up
- Blood glucose monitoring
- Fundus examination every 6 months
- Referral to ophthalmologist

---
*⚠️ This is an AI-generated analysis for research purposes only...*
```

---

## 🔄 Backend Akış Şeması

```
┌─────────────────────────────────────────────────────────────┐
│  analyze_fundus_image(image, age, gender, eye, top_k)       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  1. Save temp image → temp_fundus.jpg                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  2. RetrievalEngine.retrieve_similar_cases()                │
│     • BiomedCLIP.embed_image() → 512-dim vector              │
│     • QdrantManager.search() → top_k similar cases          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  3. Disease Analysis                                        │
│     • get_disease_distribution() → disease counts           │
│     • get_average_similarity() → avg similarity score       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  4. Gemini Reasoning                                        │
│     • generate_medical_report() → AI diagnosis              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  5. Confidence Calculation                                  │
│     • get_confidence_explanation() → confidence score       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  6. Format Output                                           │
│     • _format_medical_report() → markdown string            │
│     • _create_disease_chart() → matplotlib figure           │
│     • _get_similar_images() → image gallery                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  Return: (report_text, similar_images, disease_chart)       │
└─────────────────────────────────────────────────────────────┘
```

---

## ⚡ Performans Metrikleri

| İşlem | Süre | Detay |
|-------|------|-------|
| Embedding | ~50ms | BiomedCLIP GPU |
| Qdrant Search | ~10ms | 7000 vektör arasından |
| Gemini API | ~500-1000ms | AI raporu oluşturma |
| **Toplam** | **<2 saniye** | End-to-end |

---

## 🔧 Hata Kodları

| Durum | Açıklama | Çözüm |
|-------|----------|-------|
| `No similar cases found` | Qdrant boş veya bağlantı yok | Veritabanını kontrol et |
| `Error during analysis` | Genel hata | Logları kontrol et |
| `Gemini API error` | API anahtarı veya quota | API key'i kontrol et |

---

## 📚 İlgili Modüller

- `src/ui/app.py` - Gradio arayüzü
- `src/explainability/retrieval_engine.py` - Benzer vaka arama
- `src/explainability/gemini_reasoner.py` - AI raporlama
- `src/explainability/confidence_calculator.py` - Güven skoru
- `src/embeddings/biomedclip_embedder.py` - Görüntü embedding
- `src/vector_db/qdrant_manager.py` - Vektör veritabanı
