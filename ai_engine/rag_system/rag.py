"""
RAG System: Retrieval-Augmented Generation using Milvus Vector DB.
Stores and retrieves channel context, past scripts, and SEO knowledge.
"""
import json
import hashlib
from typing import List, Optional, Dict, Any
from loguru import logger

try:
    from pymilvus import (
        connections, Collection, CollectionSchema, FieldSchema,
        DataType, utility, MilvusException
    )
    MILVUS_AVAILABLE = True
except ImportError:
    MILVUS_AVAILABLE = False
    logger.warning("pymilvus not installed. RAG system will use in-memory fallback.")

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False


EMBEDDING_DIM = 768  # all-MiniLM-L6-v2 or similar

# Collection schemas
COLLECTIONS = {
    "channel_context": {
        "description": "Channel-specific context: niche info, past scripts, brand voice",
        "fields": [
            {"name": "id", "dtype": DataType.INT64 if MILVUS_AVAILABLE else None, "is_primary": True, "auto_id": True},
            {"name": "channel_id", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 36},
            {"name": "content_type", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 50},
            {"name": "text", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 4096},
            {"name": "embedding", "dtype": DataType.FLOAT_VECTOR if MILVUS_AVAILABLE else None, "dim": EMBEDDING_DIM},
            {"name": "metadata_json", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 1024},
        ]
    },
    "seo_knowledge": {
        "description": "SEO articles, keyword clusters, competitor analysis",
        "fields": [
            {"name": "id", "dtype": DataType.INT64 if MILVUS_AVAILABLE else None, "is_primary": True, "auto_id": True},
            {"name": "keyword", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 255},
            {"name": "content", "dtype": DataType.VARCHAR if MILVUS_AVAILABLE else None, "max_length": 4096},
            {"name": "embedding", "dtype": DataType.FLOAT_VECTOR if MILVUS_AVAILABLE else None, "dim": EMBEDDING_DIM},
            {"name": "score", "dtype": DataType.FLOAT if MILVUS_AVAILABLE else None},
        ]
    }
}


class RAGSystem:
    """
    Manages vector embeddings and semantic search for context-aware AI generation.
    """

    def __init__(self, host: str = "localhost", port: int = 19530):
        self.host = host
        self.port = port
        self.connected = False
        self._collections: Dict[str, Any] = {}
        self._memory_store: List[Dict] = []  # Fallback in-memory store

        # Embedding model (lightweight, runs on CPU)
        self._embed_model = None

    def _load_embed_model(self):
        """Lazy-load sentence transformer for embeddings."""
        if self._embed_model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._embed_model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("✅ Embedding model loaded: all-MiniLM-L6-v2")
            except ImportError:
                logger.warning("sentence-transformers not installed. Using random embeddings (dev mode).")

    def embed(self, text: str) -> List[float]:
        """Convert text to embedding vector."""
        self._load_embed_model()
        if self._embed_model:
            return self._embed_model.encode(text).tolist()
        # Fallback: deterministic pseudo-embedding (dev/test only)
        import hashlib, struct
        h = hashlib.sha256(text.encode()).digest()
        base = [struct.unpack('f', h[i:i+4])[0] for i in range(0, min(len(h), EMBEDDING_DIM * 4), 4)]
        # Pad or truncate
        while len(base) < EMBEDDING_DIM:
            base.extend(base[:EMBEDDING_DIM - len(base)])
        return base[:EMBEDDING_DIM]

    def connect(self):
        """Connect to Milvus."""
        if not MILVUS_AVAILABLE:
            logger.warning("Using in-memory RAG fallback (Milvus not available)")
            return False
        try:
            connections.connect(host=self.host, port=self.port, timeout=5)
            self.connected = True
            logger.info(f"✅ Connected to Milvus at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.warning(f"Cannot connect to Milvus: {e}. Using in-memory fallback.")
            return False

    def store(
        self,
        text: str,
        channel_id: str,
        content_type: str = "script",
        metadata: Dict = None,
        collection: str = "channel_context",
    ) -> bool:
        """Store a document with its embedding."""
        embedding = self.embed(text)
        
        if self.connected and collection in self._collections:
            try:
                col = self._collections[collection]
                col.insert([
                    [channel_id],
                    [content_type],
                    [text[:4000]],
                    [embedding],
                    [json.dumps(metadata or {})],
                ])
                col.flush()
                return True
            except Exception as e:
                logger.warning(f"Milvus insert failed: {e}")

        # In-memory fallback
        self._memory_store.append({
            "channel_id": channel_id,
            "content_type": content_type,
            "text": text,
            "embedding": embedding,
            "metadata": metadata or {},
        })
        return True

    def search(
        self,
        query: str,
        channel_id: Optional[str] = None,
        top_k: int = 5,
        collection: str = "channel_context",
    ) -> List[Dict[str, Any]]:
        """Semantic search for relevant context."""
        query_embedding = self.embed(query)

        if self.connected and collection in self._collections:
            try:
                col = self._collections[collection]
                expr = f'channel_id == "{channel_id}"' if channel_id else ""
                results = col.search(
                    data=[query_embedding],
                    anns_field="embedding",
                    param={"metric_type": "COSINE", "params": {"nprobe": 10}},
                    limit=top_k,
                    expr=expr if expr else None,
                    output_fields=["text", "content_type", "metadata_json"],
                )
                return [
                    {
                        "text": hit.entity.get("text"),
                        "score": hit.score,
                        "content_type": hit.entity.get("content_type"),
                    }
                    for hit in results[0]
                ]
            except Exception as e:
                logger.warning(f"Milvus search failed: {e}")

        # In-memory cosine similarity fallback
        if not self._memory_store:
            return []

        import math
        def cosine_sim(a, b):
            dot = sum(x*y for x,y in zip(a, b))
            norm_a = math.sqrt(sum(x**2 for x in a))
            norm_b = math.sqrt(sum(x**2 for x in b))
            return dot / (norm_a * norm_b + 1e-8)

        scored = []
        for item in self._memory_store:
            if channel_id and item.get("channel_id") != channel_id:
                continue
            score = cosine_sim(query_embedding, item["embedding"])
            scored.append({**item, "score": score})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:top_k]

    def build_context_prompt(self, query: str, channel_id: str) -> str:
        """Build RAG-enhanced prompt with retrieved context."""
        results = self.search(query, channel_id=channel_id, top_k=3)
        if not results:
            return ""

        context_parts = []
        for i, r in enumerate(results, 1):
            context_parts.append(f"[Context {i}] ({r.get('content_type', 'general')}):\n{r['text']}")

        context = "\n\n".join(context_parts)
        return f"""
## Ngữ cảnh từ kênh của bạn (đã được truy xuất từ lịch sử):
{context}

## Yêu cầu hiện tại:
"""


# Singleton instance
_rag_instance: Optional[RAGSystem] = None


def get_rag_system(host: str = "milvus", port: int = 19530) -> RAGSystem:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGSystem(host=host, port=port)
        _rag_instance.connect()
    return _rag_instance
