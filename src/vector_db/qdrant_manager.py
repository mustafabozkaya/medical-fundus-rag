"""Qdrant vector database manager for fundus image embeddings."""

from typing import Dict, List, Optional, Any
from uuid import uuid4

import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    Range,
    VectorParams,
)

from ..config import QdrantConfig
from ..data.data_loader import PatientRecord
from ..utils import logger


class QdrantManager:
    """Manager for Qdrant vector database operations."""

    def __init__(self, config: Optional[QdrantConfig] = None):
        """
        Initialize Qdrant manager.

        Args:
            config: Qdrant configuration (uses defaults if None)
        """
        if config is None:
            from ..config import get_config

            config = get_config().qdrant

        self.config = config

        # Initialize Qdrant client
        try:
            self.client = QdrantClient(
                host=config.host,
                port=config.port,
                prefer_grpc=config.use_grpc,
            )
            logger.info(f"Connected to Qdrant at {config.host}:{config.port}")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise

        self.collection_name = config.collection_name

    def create_collection(self, recreate: bool = False) -> None:
        """
        Create Qdrant collection for fundus images.

        Args:
            recreate: If True, delete existing collection and create new
        """
        # Check if collection exists
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)

        if exists:
            if recreate:
                logger.warning(f"Deleting existing collection: {self.collection_name}")
                self.client.delete_collection(self.collection_name)
            else:
                logger.info(f"Collection {self.collection_name} already exists")
                return

        # Create collection
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.config.vector_size,
                distance=getattr(Distance, self.config.distance_metric.upper()),
            ),
        )

        # Create payload index for filtering
        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="age",
            field_schema="integer",
        )

        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="gender",
            field_schema="keyword",
        )

        self.client.create_payload_index(
            collection_name=self.collection_name,
            field_name="diseases",
            field_schema="keyword",
        )

        logger.info(f"Created collection: {self.collection_name}")

    def upsert_records(self, records: List[PatientRecord], embeddings: np.ndarray) -> None:
        """
        Insert or update patient records with embeddings.

        Args:
            records: List of patient records
            embeddings: Embedding vectors (N, 512)
        """
        if len(records) != len(embeddings):
            raise ValueError("Number of records must match number of embeddings")

        points = []
        for record, embedding in zip(records, embeddings):
            # Create payload with metadata
            payload = {
                "patient_id": record.patient_id,
                "image_path": str(record.image_path),
                "diseases": record.diseases,
            }

            # Add optional fields
            if record.age is not None:
                payload["age"] = record.age
            if record.gender is not None:
                payload["gender"] = record.gender
            if record.eye is not None:
                payload["eye"] = record.eye

            # Create point
            point = PointStruct(
                id=str(uuid4()),  # Generate unique ID
                vector=embedding.tolist(),
                payload=payload,
            )
            points.append(point)

        # Batch upsert
        batch_size = 100
        for i in range(0, len(points), batch_size):
            batch = points[i : i + batch_size]
            self.client.upsert(collection_name=self.collection_name, points=batch)

        logger.info(f"Upserted {len(points)} records to Qdrant")

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
        score_threshold: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar cases.

        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filters: Optional filters (e.g., {"age": {"gte": 50, "lte": 70}})
            score_threshold: Minimum similarity score

        Returns:
            List of search results with payload and score
        """
        # Build filter conditions
        filter_obj = None
        if filters:
            conditions = []

            # Age range filter
            if "age" in filters:
                age_filter = filters["age"]
                if isinstance(age_filter, dict):
                    conditions.append(
                        FieldCondition(
                            key="age",
                            range=Range(
                                gte=age_filter.get("gte"),
                                lte=age_filter.get("lte"),
                            ),
                        )
                    )
                else:
                    conditions.append(FieldCondition(key="age", match=MatchValue(value=age_filter)))

            # Gender filter
            if "gender" in filters:
                conditions.append(
                    FieldCondition(key="gender", match=MatchValue(value=filters["gender"]))
                )

            # Disease filter
            if "diseases" in filters:
                disease = filters["diseases"]
                if isinstance(disease, list):
                    # Match any disease
                    for d in disease:
                        conditions.append(FieldCondition(key="diseases", match=MatchValue(value=d)))
                else:
                    conditions.append(
                        FieldCondition(key="diseases", match=MatchValue(value=disease))
                    )

            if conditions:
                filter_obj = Filter(must=conditions)

        # Perform search using query_points (newer Qdrant API)
        results = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector.tolist(),
            limit=top_k,
            query_filter=filter_obj if filter_obj else None,
            score_threshold=score_threshold,
            with_payload=True,
        ).points

        # Format results
        formatted_results = []
        for result in results:
            formatted_results.append(
                {
                    "id": result.id,
                    "score": result.score,
                    "payload": result.payload,
                }
            )

        logger.info(f"Found {len(formatted_results)} similar cases")
        return formatted_results

    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection statistics."""
        info = self.client.get_collection(collection_name=self.collection_name)
        # Handle different Qdrant versions
        return {
            "vectors_count": getattr(info, "vectors_count", info.points_count),
            "indexed_vectors_count": getattr(info, "indexed_vectors_count", None),
            "points_count": info.points_count,
            "segments_count": getattr(info, "segments_count", None),
        }

    def delete_collection(self) -> None:
        """Delete the collection."""
        self.client.delete_collection(collection_name=self.collection_name)
        logger.info(f"Deleted collection: {self.collection_name}")
