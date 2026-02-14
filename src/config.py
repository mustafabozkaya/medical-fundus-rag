"""Configuration management for Medical Fundus RAG system."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()


class GoogleAIConfig(BaseModel):
    """Google AI (Gemini) configuration."""

    api_key: str = Field(..., description="Google AI API key")
    model_name: str = Field(default="gemini-pro", description="Gemini model name")
    temperature: float = Field(default=0.1, description="Generation temperature")
    max_output_tokens: int = Field(default=2048, description="Max output tokens")


class QdrantConfig(BaseModel):
    """Qdrant vector database configuration."""

    host: str = Field(default="localhost", description="Qdrant host")
    port: int = Field(default=6333, description="Qdrant port")
    collection_name: str = Field(default="fundus_images", description="Collection name")
    use_grpc: bool = Field(default=False, description="Use gRPC protocol")
    vector_size: int = Field(default=512, description="Vector dimension")
    distance_metric: str = Field(default="Cosine", description="Distance metric")


class EmbeddingConfig(BaseModel):
    """BiomedCLIP embedding configuration."""

    model_name: str = Field(
        default="hf-hub:microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224",
        description="BiomedCLIP model identifier",
    )
    cache_dir: Path = Field(
        default=Path("./data/embeddings"), description="Embedding cache directory"
    )
    batch_size: int = Field(default=32, description="Batch size for embedding generation")
    device: str = Field(default="cuda", description="Device (cuda/cpu)")


class RetrievalConfig(BaseModel):
    """Retrieval configuration."""

    top_k: int = Field(default=10, description="Number of similar cases to retrieve")
    similarity_threshold: float = Field(
        default=0.5, description="Minimum similarity threshold"
    )


class DataConfig(BaseModel):
    """Data paths configuration."""

    raw_data_dir: Path = Field(default=Path("./data/raw"), description="Raw data directory")
    processed_data_dir: Path = Field(
        default=Path("./data/processed"), description="Processed data directory"
    )
    embedding_cache_dir: Path = Field(
        default=Path("./data/embeddings"), description="Embedding cache directory"
    )


class GradioConfig(BaseModel):
    """Gradio UI configuration."""

    server_port: int = Field(default=7860, description="Gradio server port")
    share: bool = Field(default=False, description="Create public share link")
    debug: bool = Field(default=False, description="Debug mode")


class AppConfig(BaseModel):
    """Main application configuration."""

    google_ai: GoogleAIConfig
    qdrant: QdrantConfig
    embedding: EmbeddingConfig
    retrieval: RetrievalConfig
    data: DataConfig
    gradio: GradioConfig
    log_level: str = Field(default="INFO", description="Logging level")


def load_config() -> AppConfig:
    """Load application configuration from environment variables."""
    return AppConfig(
        google_ai=GoogleAIConfig(
            api_key=os.getenv("GOOGLE_AI_API_KEY", ""),
            model_name=os.getenv("GEMINI_MODEL_NAME", "gemini-pro"),
        ),
        qdrant=QdrantConfig(
            host=os.getenv("QDRANT_HOST", "localhost"),
            port=int(os.getenv("QDRANT_PORT", "6333")),
            collection_name=os.getenv("QDRANT_COLLECTION", "fundus_images"),
            use_grpc=os.getenv("QDRANT_USE_GRPC", "false").lower() == "true",
        ),
        embedding=EmbeddingConfig(
            model_name=os.getenv(
                "BIOMEDCLIP_MODEL",
                "hf-hub:microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224",
            ),
            cache_dir=Path(os.getenv("EMBEDDING_CACHE_DIR", "./data/embeddings")),
            batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "32")),
        ),
        retrieval=RetrievalConfig(
            top_k=int(os.getenv("TOP_K_RESULTS", "10")),
            similarity_threshold=float(os.getenv("SIMILARITY_THRESHOLD", "0.5")),
        ),
        data=DataConfig(),
        gradio=GradioConfig(
            server_port=int(os.getenv("GRADIO_SERVER_PORT", "7860")),
            share=os.getenv("GRADIO_SHARE", "false").lower() == "true",
        ),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )


# Global config instance
config: Optional[AppConfig] = None


def get_config() -> AppConfig:
    """Get the global configuration instance."""
    global config
    if config is None:
        config = load_config()
    return config
