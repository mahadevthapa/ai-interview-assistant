
from typing import Any, Dict, List
from uuid import uuid4

from qdrant_client import QdrantClient, models

from app.core.config import settings
from app.services.embedding_service import embedding_service


class VectorService:

    def __init__(self) -> None:

        self.client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY
        )

        self.collection = settings.QDRANT_COLLECTION

        self._initialize_collection()

    def _initialize_collection(self) -> None:

        collections = self.client.get_collections()

        existing = [
            collection.name
            for collection in collections.collections
        ]

        if self.collection not in existing:
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=models.VectorParams(
                    size=384,
                    distance=models.Distance.COSINE
                )
            )

    def store_chunks(
        self,
        chunks: List[str],
        document_id: int,
        filename: str
    ) -> None:

        vectors = embedding_service.generate_embeddings(chunks)

        points = []

        for chunk, vector in zip(chunks, vectors):
            points.append(
                models.PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload={
                        "document_id": document_id,
                        "filename": filename,
                        "text": chunk
                    }
                )
            )

        if points:
            self.client.upsert(
                collection_name=self.collection,
                points=points,
                wait=True
            )

    def search(
        self,
        query: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:

        query_vector = (
            embedding_service.generate_embeddings([query])[0]
        )

        results = self.client.query_points(
            collection_name=self.collection,
            query=query_vector,
            limit=limit,
            with_payload=True
        ).points

        return [
            {
                "text": result.payload.get("text", ""),
                "filename": result.payload.get("filename", ""),
                "score": result.score
            }
            for result in results
        ]


vector_service = VectorService()
