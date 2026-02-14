# ⚡ Quick Start Guide

This guide will help you get your Medical Fundus RAG system up and running in under 5 minutes.

## 🛠 Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Google AI API Key (for Gemini Pro)
- Kaggle API Key (for dataset download)

## 🏃 Step-by-Step Setup

### 1. Clone & Environment
```bash
git clone https://github.com/mustafabozkaya/medical-fundus-rag.git
cd medical-fundus-rag
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. API Keys
Rename `.env.example` to `.env` and fill in:
- `GOOGLE_AI_API_KEY`: Get from [Google AI Studio](https://aistudio.google.com/)
- `KAGGLE_USERNAME`/`KAGGLE_KEY`: Get from your Kaggle Account settings.

### 3. Launch Services
The easiest way is using Docker Compose:
```bash
cd docker
docker-compose up -d
```

### 4. Data Preparation (If not using Docker)
If you prefer running locally:
```bash
# Download dataset
python scripts/download_dataset.py

# Index cases to Qdrant
python scripts/index_to_qdrant.py
```

### 5. Start Analysis
```bash
python -m src.ui.app
```
Access the UI at: **http://localhost:7860**

## 📂 Expected Results

When you click **Analyze**, the system will:
1. Extract features from the fundus image.
2. Find the top 10 most similar cases in the database.
3. Generate a Markdown report with diagnosis, reasoning, and confidence metrics.

---
*For detailed architecture, see [README.md](README.md).*
