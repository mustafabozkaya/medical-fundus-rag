"""Retrieval engine for finding similar fundus cases."""

from typing import Any, Dict, List, Optional

import numpy as np

from ..embeddings.biomedclip_embedder import BiomedCLIPEmbedder
from ..vector_db.qdrant_manager import QdrantManager
from ..utils import logger


class RetrievalEngine:
    """Engine for retrieving similar medical cases."""

    def __init__(
        self,
        embedder: Optional[BiomedCLIPEmbedder] = None,
        qdrant_manager: Optional[QdrantManager] = None,
    ):
        """
        Initialize retrieval engine.

        Args:
            embedder: BiomedCLIP embedder instance
            qdrant_manager: Qdrant manager instance
        """
        self.embedder = embedder or BiomedCLIPEmbedder()
        self.qdrant_manager = qdrant_manager or QdrantManager()

        logger.info("Initialized RetrievalEngine")

    def retrieve_similar_cases(
        self,
        query_image_path: str,
        top_k: int = 10,
        age_range: Optional[tuple[int, int]] = None,
        gender: Optional[str] = None,
        min_similarity: float = 0.5,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar cases for a query image.

        Args:
            query_image_path: Path to query fundus image
            top_k: Number of similar cases to retrieve
            age_range: Optional age filter (min_age, max_age)
            gender: Optional gender filter ("Male" or "Female")
            min_similarity: Minimum similarity threshold

        Returns:
            List of similar cases with metadata and scores
        """
        logger.info(f"Retrieving similar cases for {query_image_path}")

        # Generate embedding for query image
        query_embedding = self.embedder.embed_image(query_image_path)

        # Build filters
        filters = {}
        if age_range:
            filters["age"] = {"gte": age_range[0], "lte": age_range[1]}
        if gender:
            filters["gender"] = gender

        # Search in Qdrant
        results = self.qdrant_manager.search(
            query_vector=query_embedding,
            top_k=top_k,
            filters=filters if filters else None,
            score_threshold=min_similarity,
        )

        logger.info(f"Retrieved {len(results)} similar cases")
        return results

    def retrieve_by_text_query(
        self, text_query: str, top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieve cases based on text query (e.g., disease name).

        Args:
            text_query: Text description or disease name
            top_k: Number of results

        Returns:
            List of matching cases
        """
        logger.info(f"Retrieving cases for text query: {text_query}")

        # Generate text embedding
        query_embedding = self.embedder.embed_text(text_query)

        # Search in Qdrant
        results = self.qdrant_manager.search(
            query_vector=query_embedding, top_k=top_k
        )

        return results

    def get_disease_distribution(
        self, results: List[Dict[str, Any]]
    ) -> Dict[str, int]:
        """
        Get disease distribution from retrieval results.

        Args:
            results: List of search results

        Returns:
            Dictionary of disease counts
        """
        disease_counts: Dict[str, int] = {}

        for result in results:
            diseases = result["payload"].get("diseases", [])
            for disease in diseases:
                disease_counts[disease] = disease_counts.get(disease, 0) + 1

        return disease_counts

    def get_average_similarity(self, results: List[Dict[str, Any]]) -> float:
        """
        Calculate average similarity score from results.

        Args:
            results: List of search results

        Returns:
            Average similarity score
        """
        if not results:
            return 0.0

        scores = [r["score"] for r in results]
        return sum(scores) / len(scores)
