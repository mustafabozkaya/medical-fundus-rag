"""BiomedCLIP embedding generator for fundus images."""

from pathlib import Path
from typing import List, Optional, Union

import numpy as np
import torch
from PIL import Image
from tqdm import tqdm

try:
    import open_clip
except ImportError:
    raise ImportError("open_clip not installed. Run: pip install open-clip-torch")

from ..config import EmbeddingConfig
from ..data.preprocessor import FundusPreprocessor
from ..utils import logger


class BiomedCLIPEmbedder:
    """
    BiomedCLIP embedding generator for medical images.

    BiomedCLIP is trained on PubMed articles and medical images, making it
    significantly better than standard CLIP for medical imagery.
    """

    def __init__(self, config: Optional[EmbeddingConfig] = None):
        """
        Initialize BiomedCLIP embedder.

        Args:
            config: Embedding configuration (uses defaults if None)
        """
        if config is None:
            from ..config import get_config

            config = get_config().embedding

        self.config = config
        self.device = torch.device(config.device if torch.cuda.is_available() else "cpu")

        logger.info(f"Initializing BiomedCLIP on device: {self.device}")

        # Load BiomedCLIP model
        try:
            self.model, _, self.preprocess_fn = open_clip.create_model_and_transforms(
                config.model_name
            )
            self.model = self.model.to(self.device)
            self.model.eval()
            logger.info(f"Loaded BiomedCLIP model: {config.model_name}")
        except Exception as e:
            logger.error(f"Failed to load BiomedCLIP: {e}")
            raise

        # Fallback preprocessor (if open_clip preprocessing is not suitable)
        self.custom_preprocessor = FundusPreprocessor()

    @torch.no_grad()
    def embed_image(self, image_path: Union[Path, str]) -> np.ndarray:
        """
        Generate embedding for a single image.

        Args:
            image_path: Path to image file

        Returns:
            512-dimensional embedding vector
        """
        # Load and preprocess image
        image = Image.open(image_path).convert("RGB")
        image_tensor = self.preprocess_fn(image).unsqueeze(0).to(self.device)

        # Generate embedding
        embedding = self.model.encode_image(image_tensor)
        embedding = embedding.cpu().numpy().squeeze()

        # Normalize to unit length (cosine similarity)
        embedding = embedding / np.linalg.norm(embedding)

        return embedding

    @torch.no_grad()
    def embed_batch(
        self, image_paths: List[Union[Path, str]], batch_size: Optional[int] = None
    ) -> np.ndarray:
        """
        Generate embeddings for multiple images in batches.

        Args:
            image_paths: List of image file paths
            batch_size: Batch size (uses config default if None)

        Returns:
            Array of embeddings (N, 512)
        """
        if batch_size is None:
            batch_size = self.config.batch_size

        embeddings = []

        logger.info(f"Generating embeddings for {len(image_paths)} images...")

        for i in tqdm(range(0, len(image_paths), batch_size), desc="Embedding batches"):
            batch_paths = image_paths[i : i + batch_size]

            # Load and preprocess batch
            batch_images = []
            for path in batch_paths:
                try:
                    image = Image.open(path).convert("RGB")
                    image_tensor = self.preprocess_fn(image)
                    batch_images.append(image_tensor)
                except Exception as e:
                    logger.warning(f"Failed to load {path}: {e}")
                    # Use zero vector as placeholder
                    batch_images.append(torch.zeros(3, 224, 224))

            if not batch_images:
                continue

            # Stack into batch tensor
            batch_tensor = torch.stack(batch_images).to(self.device)

            # Generate embeddings
            batch_embeddings = self.model.encode_image(batch_tensor)
            batch_embeddings = batch_embeddings.cpu().numpy()

            # Normalize
            norms = np.linalg.norm(batch_embeddings, axis=1, keepdims=True)
            batch_embeddings = batch_embeddings / norms

            embeddings.append(batch_embeddings)

        # Concatenate all batches
        all_embeddings = np.vstack(embeddings)
        logger.info(f"Generated {all_embeddings.shape[0]} embeddings")

        return all_embeddings

    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for text (e.g., disease names).

        Args:
            text: Text to embed

        Returns:
            512-dimensional embedding vector
        """
        # Tokenize text
        try:
            tokenizer = open_clip.get_tokenizer(self.config.model_name)
            text_tokens = tokenizer([text]).to(self.device)

            # Generate embedding
            with torch.no_grad():
                text_embedding = self.model.encode_text(text_tokens)
                text_embedding = text_embedding.cpu().numpy().squeeze()

                # Normalize
                text_embedding = text_embedding / np.linalg.norm(text_embedding)

            return text_embedding
        except Exception as e:
            logger.error(f"Text embedding failed: {e}")
            # Return zero vector as fallback
            return np.zeros(512)

    def save_embeddings(
        self, embeddings: np.ndarray, output_path: Path, metadata: Optional[dict] = None
    ) -> None:
        """
        Save embeddings to disk.

        Args:
            embeddings: Embedding array
            output_path: Output file path (.npy or .h5)
            metadata: Optional metadata to save alongside
        """
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if output_path.suffix == ".npy":
            np.save(output_path, embeddings)
        elif output_path.suffix in [".h5", ".hdf5"]:
            import h5py

            with h5py.File(output_path, "w") as f:
                f.create_dataset("embeddings", data=embeddings)
                if metadata:
                    for key, value in metadata.items():
                        f.attrs[key] = value
        else:
            raise ValueError(f"Unsupported file format: {output_path.suffix}")

        logger.info(f"Saved embeddings to {output_path}")

    def load_embeddings(self, input_path: Path) -> np.ndarray:
        """
        Load embeddings from disk.

        Args:
            input_path: Input file path

        Returns:
            Embedding array
        """
        if input_path.suffix == ".npy":
            embeddings = np.load(input_path)
        elif input_path.suffix in [".h5", ".hdf5"]:
            import h5py

            with h5py.File(input_path, "r") as f:
                embeddings = f["embeddings"][:]
        else:
            raise ValueError(f"Unsupported file format: {input_path.suffix}")

        logger.info(f"Loaded embeddings from {input_path}: shape {embeddings.shape}")
        return embeddings
