"""
RAG Vector Store (ChromaDB + NumPy), Hybrid Retriever, Semantic Q&A Cache,
and Per-Request Retrieval Logger (Tickets B3.3.1, B3.3.2, B3.3.3).
"""
import hashlib
import json
import logging
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import chromadb
import numpy as np

from app.exceptions import AIServiceError
from app.services.rag_chunker import load_knowledge_chunks
from app.validators.ai_validators import MalformedAIRequestError, redact_pii

logger = logging.getLogger(__name__)

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "for",
    "from", "how", "i", "if", "in", "is", "it", "my", "of", "on", "or",
    "the", "to", "what", "when", "where", "who", "why", "with", "you", "your",
}

DEFAULT_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "logs",
    "rag_retrieval.jsonl",
)


def clean_user_query(raw_query: str, max_chars: int = 500) -> str:
    """Normalizes, PII-redacts, and delimiter-escapes user questions before embedding/prompting."""
    if not raw_query or not str(raw_query).strip():
        raise MalformedAIRequestError("Question cannot be empty.")
    cleaned = re.sub(r"\s+", " ", str(raw_query)).strip()
    cleaned = redact_pii(cleaned)
    cleaned = cleaned.replace("<", "&lt;").replace(">", "&gt;")
    return cleaned[:max_chars]


def _tokenize(text: str) -> set:
    tokens = re.findall(r"[a-z0-9_]+", text.lower())
    return {t for t in tokens if t not in _STOPWORDS and len(t) > 1}


def _keyword_overlap_score(query: str, doc_text: str) -> float:
    q_tokens = _tokenize(query)
    if not q_tokens:
        return 0.0
    d_tokens = _tokenize(doc_text)
    if not d_tokens:
        return 0.0
    return float(len(q_tokens & d_tokens) / len(q_tokens))


def log_rag_event(event: Dict[str, Any], log_path: Optional[str] = None) -> None:
    """Appends a structured JSONL retrieval/cache event for observability (B3.3.2)."""
    target = log_path or DEFAULT_LOG_PATH
    try:
        from flask import current_app
        if not log_path and current_app.config.get("RAG_LOG_PATH"):
            target = current_app.config["RAG_LOG_PATH"]
    except RuntimeError:
        pass

    os.makedirs(os.path.dirname(target), exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **event,
    }
    with open(target, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    logger.info(
        "RAG_EVENT type=%s audience=%s cache_hit=%s chunks=%s",
        record.get("event_type"),
        record.get("audience"),
        record.get("cache_hit"),
        [c.get("chunk_id") for c in record.get("retrieved_chunks", [])],
    )


class RAGService:
    _client = None
    _client_path = None

    @classmethod
    def _get_chroma_dir(cls) -> str:
        try:
            from flask import current_app
            if current_app.config.get("RAG_CHROMA_DIR"):
                return current_app.config["RAG_CHROMA_DIR"]
        except RuntimeError:
            pass
        return os.environ.get(
            "RAG_CHROMA_DIR",
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".chroma_db"),
        )

    @classmethod
    def _get_chroma_client(cls):
        chroma_dir = cls._get_chroma_dir()
        if cls._client is None or cls._client_path != chroma_dir:
            os.makedirs(chroma_dir, exist_ok=True)
            cls._client = chromadb.PersistentClient(path=chroma_dir)
            cls._client_path = chroma_dir
        return cls._client

    @classmethod
    def reset_client(cls):
        """Helper for tests using isolated temporary directories."""
        cls._client = None
        cls._client_path = None

    @staticmethod
    def _resolve_embedding_model() -> str:
        try:
            from flask import current_app
            if current_app.config.get("GEMINI_EMBEDDING_MODEL"):
                return current_app.config["GEMINI_EMBEDDING_MODEL"]
        except RuntimeError:
            pass
        return os.environ.get("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")

    @staticmethod
    def _resolve_cache_threshold() -> float:
        try:
            from flask import current_app
            if current_app.config.get("RAG_CACHE_THRESHOLD") is not None:
                return float(current_app.config["RAG_CACHE_THRESHOLD"])
        except RuntimeError:
            pass
        return float(os.environ.get("RAG_CACHE_THRESHOLD", "0.82"))

    @staticmethod
    def embed_texts(texts: List[str]) -> List[List[float]]:
        """Generates normalized embedding vectors using google-genai."""
        from app.services.ai_service import client as genai_client

        model_name = RAGService._resolve_embedding_model()
        try:
            response = genai_client.models.embed_content(
                model=model_name,
                contents=texts,
            )
            vectors = []
            for emb in response.embeddings:
                arr = np.asarray(emb.values, dtype=np.float32)
                norm = np.linalg.norm(arr)
                if norm > 0:
                    arr = arr / norm
                vectors.append(arr.tolist())
            return vectors
        except Exception as e:
            logger.error("Embedding generation failed: %s", e, exc_info=True)
            raise AIServiceError(
                f"Embedding Error: {e}",
                "Unable to process your question right now. Please try an FAQ or try again shortly.",
            )

    @classmethod
    def sync_policy_index(cls, knowledge_dir: Optional[str] = None) -> str:
        """
        Ensures ChromaDB `policy_chunks` collection matches the current `knowledge/` files.
        Returns the active `policy_version` hash.
        """
        chunks, policy_version = load_knowledge_chunks(knowledge_dir) if knowledge_dir else load_knowledge_chunks()
        chroma = cls._get_chroma_client()
        col = chroma.get_or_create_collection(
            name="policy_chunks",
            metadata={"hnsw:space": "cosine"},
        )

        existing = col.get(limit=1, include=["metadatas"])
        existing_version = (
            existing["metadatas"][0].get("policy_version")
            if existing and existing.get("metadatas")
            else None
        )
        if existing_version == policy_version and col.count() == len(chunks):
            return policy_version

        # Rebuild policy collection cleanly when policy docs change
        try:
            chroma.delete_collection("policy_chunks")
        except Exception:
            pass
        col = chroma.get_or_create_collection(
            name="policy_chunks",
            metadata={"hnsw:space": "cosine"},
        )

        if not chunks:
            return policy_version

        embeddings = cls.embed_texts([c.text for c in chunks])
        col.add(
            ids=[c.chunk_id for c in chunks],
            embeddings=embeddings,
            documents=[c.text for c in chunks],
            metadatas=[
                {
                    "audience": c.audience,
                    "topic": c.topic,
                    "section": c.section,
                    "source_file": c.source_file,
                    "policy_version": policy_version,
                }
                for c in chunks
            ],
        )
        return policy_version

    @classmethod
    def search_qa_cache(
        cls,
        raw_query: str,
        audience: str = "patient",
        threshold: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Layer 2: Embeds user query and searches ChromaDB `qa_cache` scoped by
        `audience` and current `policy_version` (preventing stale policy answers).
        """
        t0 = time.perf_counter()
        cleaned = clean_user_query(raw_query)
        _, policy_version = load_knowledge_chunks()
        thresh = threshold if threshold is not None else cls._resolve_cache_threshold()

        chroma = cls._get_chroma_client()
        col = chroma.get_or_create_collection(
            name="qa_cache",
            metadata={"hnsw:space": "cosine"},
        )

        if col.count() == 0:
            log_rag_event({
                "event_type": "cache_lookup",
                "audience": audience,
                "query": cleaned,
                "cache_hit": False,
                "similarity": 0.0,
                "policy_version": policy_version,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
            })
            return {"hit": False, "similarity": 0.0, "cleaned_query": cleaned}

        query_vec = cls.embed_texts([cleaned])[0]
        res = col.query(
            query_embeddings=[query_vec],
            n_results=min(3, col.count()),
            where={"$and": [{"audience": audience}, {"policy_version": policy_version}]},
            include=["documents", "metadatas", "distances"],
        )

        docs = (res.get("documents") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]

        best_sim = 0.0
        best_meta = None
        best_doc = None
        for doc, meta, dist in zip(docs, metas, dists):
            sim = float(max(0.0, 1.0 - float(dist)))
            if sim > best_sim:
                best_sim = sim
                best_meta = meta
                best_doc = doc

        hit = bool(best_meta and best_sim >= thresh)
        log_rag_event({
            "event_type": "cache_lookup",
            "audience": audience,
            "query": cleaned,
            "cache_hit": hit,
            "similarity": round(best_sim, 4),
            "policy_version": policy_version,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
        })

        if hit:
            return {
                "hit": True,
                "similarity": round(best_sim, 4),
                "cleaned_query": cleaned,
                "cached_question": best_doc,
                "answer": best_meta.get("answer", ""),
                "cited_chunk_ids": json.loads(best_meta.get("cited_chunk_ids", "[]")),
            }
        return {"hit": False, "similarity": round(best_sim, 4), "cleaned_query": cleaned}

    @classmethod
    def write_qa_cache(
        cls,
        cleaned_query: str,
        audience: str,
        answer: str,
        cited_chunk_ids: List[str],
        policy_version: str,
    ) -> None:
        """Persists a verified RAG Q&A pair into ChromaDB `qa_cache`."""
        chroma = cls._get_chroma_client()
        col = chroma.get_or_create_collection(
            name="qa_cache",
            metadata={"hnsw:space": "cosine"},
        )
        vec = cls.embed_texts([cleaned_query])[0]
        doc_id = hashlib.sha256(f"{audience}:{policy_version}:{cleaned_query}".encode("utf-8")).hexdigest()[:24]
        col.upsert(
            ids=[doc_id],
            embeddings=[vec],
            documents=[cleaned_query],
            metadatas=[
                {
                    "audience": audience,
                    "policy_version": policy_version,
                    "answer": answer,
                    "cited_chunk_ids": json.dumps(cited_chunk_ids),
                }
            ],
        )

    @classmethod
    def retrieve_policy_chunks(
        cls,
        cleaned_query: str,
        audience: str = "patient",
        top_k: int = 4,
    ) -> Dict[str, Any]:
        """
        Hybrid retrieval (ChromaDB cosine similarity + keyword overlap) scoped by audience.
        """
        policy_version = cls.sync_policy_index()
        chroma = cls._get_chroma_client()
        col = chroma.get_or_create_collection(
            name="policy_chunks",
            metadata={"hnsw:space": "cosine"},
        )
        if col.count() == 0:
            return {"policy_version": policy_version, "chunks": []}

        query_vec = cls.embed_texts([cleaned_query])[0]
        if audience in ("PRACTITIONER", "CLINIC_RECEPTIONIST", "CLINIC_ADMINISTRATOR"):
            allowed_audiences = [audience, "patient", "all"]
        elif audience == "all":
            allowed_audiences = ["all"]
        else:
            allowed_audiences = [audience, "all"]
        res = col.query(
            query_embeddings=[query_vec],
            n_results=min(max(top_k * 2, 6), col.count()),
            where={"audience": {"$in": allowed_audiences}},
            include=["documents", "metadatas", "distances"],
        )

        ids = (res.get("ids") or [[]])[0]
        docs = (res.get("documents") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]

        scored = []
        for cid, doc, meta, dist in zip(ids, docs, metas, dists):
            vec_score = float(max(0.0, 1.0 - float(dist)))
            kw_score = _keyword_overlap_score(cleaned_query, doc)
            hybrid_score = float(0.70 * vec_score + 0.30 * kw_score)
            scored.append(
                {
                    "chunk_id": cid,
                    "text": doc,
                    "audience": meta.get("audience", "all"),
                    "topic": meta.get("topic", ""),
                    "section": meta.get("section", ""),
                    "vector_score": round(vec_score, 4),
                    "keyword_score": round(kw_score, 4),
                    "hybrid_score": round(hybrid_score, 4),
                }
            )

        scored.sort(key=lambda x: x["hybrid_score"], reverse=True)
        return {"policy_version": policy_version, "chunks": scored[:top_k]}
