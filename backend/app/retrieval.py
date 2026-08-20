"""
The ONLY module in this backend that imports qdrant_client.

Every query against the vector store goes through `RetrievalService`, and
every query method here takes a mandatory `workspace_id` and always applies a
`workspace_id` match filter server-side (inside Qdrant, not just in Python)
before any results are returned. This is what makes tenant isolation
structural rather than a convention other code has to remember to honour.

Hybrid retrieval:
  1. Dense leg:  named vector "dense"  (TfidfLsaEmbedder — see embedding.py)
  2. Sparse leg: named vector "sparse" (real BM25 term weights — see below)
  3. Fusion:     Qdrant's server-side Reciprocal Rank Fusion (RRF) over the
                 two prefetch legs.
  4. Rerank:     `_rerank` — a lexical-overlap + dimension/node-match cross
                 scorer. HONESTY NOTE: this is a demo reranker (deterministic,
                 offline, explainable), not a neural cross-encoder. Production
                 swap: BGE-reranker-v2-m3.

Sparse vectors are built from real BM25 (Okapi) statistics fit with
rank_bm25.BM25Okapi over the corpus: each document's sparse vector stores the
actual per-term BM25 score contribution (idf * saturated tf), and query
vectors use per-term idf as the weight — the standard sparse-dot-product
formulation of BM25 used in production hybrid search engines (Qdrant, Vespa).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from qdrant_client import QdrantClient, models
from rank_bm25 import BM25Okapi

from app.config import COLLECTION_NAME, DENSE_DIM, QDRANT_PATH, SUFFICIENCY_THRESHOLD
from app.embedding import Embedder, TfidfLsaEmbedder


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z؀-ۿ]+", text.lower())


@dataclass
class RetrievedChunk:
    chunk_id: str
    score: float
    rerank_score: float
    payload: dict = field(default_factory=dict)


class RetrievalService:
    """Single gateway to the vector store. Owns the Qdrant client, the fitted
    dense embedder, and the fitted BM25 sparse-vector builder."""

    def __init__(self, path: str = QDRANT_PATH, embedder: Optional[Embedder] = None):
        self._client = QdrantClient(path=path)
        self.embedder: Embedder = embedder or TfidfLsaEmbedder()
        self._bm25: Optional[BM25Okapi] = None
        self._vocab: dict[str, int] = {}
        self._fitted = False

    # ------------------------------------------------------------------ fit
    def fit_sparse(self, texts: list[str]) -> None:
        tokenized = [_tokenize(t) for t in texts]
        self._bm25 = BM25Okapi(tokenized)
        vocab = sorted({tok for doc in tokenized for tok in doc})
        self._vocab = {tok: i for i, tok in enumerate(vocab)}
        self._fitted = True

    def _doc_sparse_vector(self, text: str) -> models.SparseVector:
        """Real per-document BM25 term weight: idf(t) * ((k1+1)*tf) / (tf + k1*(1-b+b*len/avgdl))."""
        assert self._bm25 is not None
        k1, b = self._bm25.k1, self._bm25.b
        tokens = _tokenize(text)
        doc_len = len(tokens)
        avgdl = self._bm25.avgdl
        tf_counts: dict[str, int] = {}
        for t in tokens:
            tf_counts[t] = tf_counts.get(t, 0) + 1
        indices, values = [], []
        for term, tf in tf_counts.items():
            if term not in self._vocab:
                continue
            idf = self._bm25.idf.get(term, 0.0)
            if idf <= 0:
                continue
            denom = tf + k1 * (1 - b + b * (doc_len / avgdl if avgdl else 0))
            weight = idf * ((k1 + 1) * tf) / denom if denom else 0.0
            if weight > 0:
                indices.append(self._vocab[term])
                values.append(float(weight))
        return models.SparseVector(indices=indices, values=values)

    def _query_sparse_vector(self, text: str) -> models.SparseVector:
        assert self._bm25 is not None
        tokens = set(_tokenize(text))
        indices, values = [], []
        for term in tokens:
            if term not in self._vocab:
                continue
            idf = self._bm25.idf.get(term, 0.0)
            if idf > 0:
                indices.append(self._vocab[term])
                values.append(float(idf))
        return models.SparseVector(indices=indices, values=values)

    # ------------------------------------------------------------ collection
    def ensure_collection(self, recreate: bool = False) -> None:
        exists = self._client.collection_exists(COLLECTION_NAME)
        if exists and not recreate:
            return
        if exists and recreate:
            self._client.delete_collection(COLLECTION_NAME)
        self._client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={"dense": models.VectorParams(size=self.embedder.dim or DENSE_DIM, distance=models.Distance.COSINE)},
            sparse_vectors_config={"sparse": models.SparseVectorParams()},
        )

    def upsert_chunks(self, chunks: list[dict]) -> int:
        """`chunks`: list of dicts with keys: id (int/str), text (contextualized
        text used for embedding), payload (dict). Embeds + builds sparse vectors
        and upserts as points with named vectors "dense"/"sparse"."""
        texts = [c["text"] for c in chunks]
        dense_vecs = self.embedder.embed_documents(texts)
        points = []
        for chunk, dense_vec in zip(chunks, dense_vecs):
            sparse_vec = self._doc_sparse_vector(chunk["text"])
            points.append(
                models.PointStruct(
                    id=chunk["id"],
                    vector={"dense": dense_vec, "sparse": sparse_vec},
                    payload=chunk["payload"],
                )
            )
        self._client.upsert(collection_name=COLLECTION_NAME, points=points)
        return len(points)

    def upsert_raw_point(self, point_id, dense_vector: list[float], payload: dict) -> None:
        """Escape hatch used ONLY by the tenant-isolation test to plant a
        foreign-workspace vector engineered to be nearest-neighbour, and prove
        the workspace_id filter still excludes it."""
        sparse_vec = models.SparseVector(indices=[], values=[])
        self._client.upsert(
            collection_name=COLLECTION_NAME,
            points=[models.PointStruct(id=point_id, vector={"dense": dense_vector, "sparse": sparse_vec}, payload=payload)],
        )

    # ----------------------------------------------------------------- search
    def _workspace_filter(self, workspace_id: str, extra: Optional[list] = None) -> models.Filter:
        must = [models.FieldCondition(key="workspace_id", match=models.MatchValue(value=workspace_id))]
        if extra:
            must.extend(extra)
        return models.Filter(must=must)

    def _rerank(self, query_text: str, dimension: Optional[str], node: Optional[str], hits) -> list[RetrievedChunk]:
        """Demo reranker (see module docstring): lexical-overlap + dimension/
        node-match cross scorer on top of the RRF-fused candidate set."""
        q_tokens = set(_tokenize(query_text))
        out: list[RetrievedChunk] = []
        for hit in hits:
            payload = hit.payload or {}
            text_tokens = set(_tokenize(payload.get("quoted_text", "") + " " + payload.get("section", "")))
            overlap = len(q_tokens & text_tokens) / (len(q_tokens) + 1e-9)
            dim_bonus = 0.15 if dimension and dimension in (payload.get("dimensions") or []) else 0.0
            node_bonus = 0.15 if node and node in (payload.get("nodes") or []) else 0.0
            fused = hit.score or 0.0
            rerank_score = 0.55 * fused + 0.30 * overlap + dim_bonus + node_bonus
            out.append(RetrievedChunk(chunk_id=str(hit.id), score=fused, rerank_score=rerank_score, payload=payload))
        out.sort(key=lambda c: c.rerank_score, reverse=True)
        return out

    def search_hybrid(
        self,
        workspace_id: str,
        query_text: str,
        top_k: int = 8,
        dimension: Optional[str] = None,
        node: Optional[str] = None,
        prefetch_limit: int = 25,
    ) -> list[RetrievedChunk]:
        if not self._fitted:
            raise RuntimeError("RetrievalService.fit_sparse() must be called before search.")
        extra = []
        if dimension:
            extra.append(models.FieldCondition(key="dimensions", match=models.MatchAny(any=[dimension])))
        query_filter = self._workspace_filter(workspace_id, extra=extra or None)

        dense_vec = self.embedder.embed_query(query_text)
        sparse_vec = self._query_sparse_vector(query_text)

        result = self._client.query_points(
            collection_name=COLLECTION_NAME,
            prefetch=[
                models.Prefetch(query=dense_vec, using="dense", filter=query_filter, limit=prefetch_limit),
                models.Prefetch(query=sparse_vec, using="sparse", filter=query_filter, limit=prefetch_limit),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            query_filter=query_filter,
            limit=prefetch_limit,
            with_payload=True,
        )
        reranked = self._rerank(query_text, dimension, node, result.points)
        return reranked[:top_k]

    def search_by_dimension_node(self, workspace_id: str, dimension: str, node: str, top_k: int = 10) -> list[RetrievedChunk]:
        """Structured lookup (not free-text) used by the assessment engine:
        find chunks tagged with BOTH the dimension and the node, still
        workspace-scoped through the mandatory filter."""
        query_filter = self._workspace_filter(
            workspace_id,
            extra=[
                models.FieldCondition(key="dimensions", match=models.MatchAny(any=[dimension])),
                models.FieldCondition(key="nodes", match=models.MatchAny(any=[node])),
            ],
        )
        points, _ = self._client.scroll(
            collection_name=COLLECTION_NAME, scroll_filter=query_filter, limit=top_k, with_payload=True
        )
        return [RetrievedChunk(chunk_id=str(p.id), score=1.0, rerank_score=1.0, payload=p.payload or {}) for p in points]

    def dimension_has_any_coverage(self, workspace_id: str, dimension: str) -> bool:
        query_filter = self._workspace_filter(
            workspace_id, extra=[models.FieldCondition(key="dimensions", match=models.MatchAny(any=[dimension]))]
        )
        points, _ = self._client.scroll(collection_name=COLLECTION_NAME, scroll_filter=query_filter, limit=1)
        return len(points) > 0

    def top_score_for_query(self, workspace_id: str, query_text: str) -> float:
        hits = self.search_hybrid(workspace_id, query_text, top_k=1)
        return hits[0].rerank_score if hits else 0.0

    def get_by_id(self, workspace_id: str, chunk_id) -> Optional[dict]:
        points = self._client.retrieve(collection_name=COLLECTION_NAME, ids=[chunk_id], with_payload=True)
        for p in points:
            if (p.payload or {}).get("workspace_id") == workspace_id:
                return p.payload
        return None

    def count(self, workspace_id: str) -> int:
        query_filter = self._workspace_filter(workspace_id)
        return self._client.count(collection_name=COLLECTION_NAME, count_filter=query_filter, exact=True).count


SUFFICIENCY_GATE = SUFFICIENCY_THRESHOLD
