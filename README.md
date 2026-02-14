# 🔬 Medical Fundus RAG
### Explainable AI for Eye Disease Diagnosis using BiomedCLIP & Gemini Pro

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Gradio](https://img.shields.io/badge/UI-Gradio-orange.svg)](https://gradio.app/)
[![Vector DB](https://img.shields.io/badge/VectorDB-Qdrant-red.svg)](https://qdrant.tech/)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)

An advanced explainable AI system that diagnoses eye diseases from fundus photographs using Retrieval-Augmented Generation (RAG). By combining state-of-the-art medical vision models with Large Language Models, the system provides transparent, evidence-based diagnoses.

![Gradio UI Main](docs/images/gradio_main_ui.png)
*Figure 1: Main interface of the Medical Fundus RAG System*

## 🎯 Key Features

- **Explainable Predictions**: Every diagnosis is justified by retrieving and displaying the most similar historical cases.
- **BiomedCLIP Integration**: Uses professional medical vision-language models for accurate ocular feature extraction.
- **Demographic Filtering**: Refines similarity search by patient age and gender to ensure clinical relevance.
- **Interactive Reports**: Generates comprehensive medical reports using Gemini Pro, including primary diagnosis and clinical reasoning.
- **Statistical Confidence**: Provides a weighted confidence score based on similarity metrics and label consensus.

## 🏗️ System Architecture

The pipeline follows a sophisticated RAG architecture tailored for medical imaging:

```mermaid
graph TD
    A[Fundus Image] --> B[BiomedCLIP Embedder]
    B --> C[512-dim Feature Vector]
    C --> D[Qdrant Similarity Search]
    E[Patient Metadata] --> D
    D --> F[Top-K Similar Cases]
    F --> G[Gemini Pro Reasoner]
    G --> H[Final Medical Report]
    F --> I[Confidence Calculator]
    I --> H
```

## 📊 Performance & Metrics

| Component | Technology | Latency |
|-----------|------------|---------|
| Feature Extraction | BiomedCLIP | ~50ms |
| Retrieval | Qdrant | ~10ms |
| Reasoning | Gemini Pro | ~800ms |
| **End-to-End** | | **< 2.0s** |

## 🚀 Quick Start

### 1. Installation
```bash
git clone https://github.com/mustafabozkaya/medical-fundus-rag.git
cd medical-fundus-rag
python -m venv venv
source venv/bin/activate  # venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. Configuration
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Add your `GOOGLE_AI_API_KEY` and Kaggle credentials.

### 3. Run with Docker
```bash
cd docker
docker-compose up -d
```
Visit `http://localhost:7860` to start analyzing.

## 🧪 Visual Demonstration

### Example Case Loading
The system allows doctors to load verified clinical examples to understand model behavior.

![Example Cases](docs/images/gradio_main_ui.png)
*(See Example Cases section at the bottom of the UI)*

## 📂 Project Structure

- `src/embeddings/`: BiomedCLIP integration for feature extraction.
- `src/vector_db/`: Qdrant management and indexing.
- `src/explainability/`: Retrieval engine and Gemini reasoning logic.
- `src/ui/`: Gradio-based web interface.
- `scripts/`: Data ingestion and evaluation utilities.

## 📄 License

This project is licensed under the Apache 2.0 License.

## ⚠️ Medical Disclaimer

This tool is for **research and educational purposes only**. It is not a certified medical device. Always consult with a qualified ophthalmologist for clinical decisions.
