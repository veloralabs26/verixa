"""
Embedding interface + the offline demo implementation.

`Embedder` is the swappable contract. `TfidfLsaEmbedder` is the ONLY
implementation shipped here.

HONESTY NOTE: TfidfLsaEmbedder is NOT a neural embedding model. It is a
classical information-retrieval pipeline — TF-IDF term weighting followed by
TruncatedSVD (a.k.a. Latent Semantic Analysis) — fit directly on the demo
corpus. It produces genuine dense vectors (not fabricated numbers), and those
vectors genuinely capture co-occurrence structure in the corpus, but it has no
learned semantic/world knowledge the way a neural encoder does.

It exists ONLY because this environment has no internet access to model hubs
(no sentence-transformers / BGE / Cohere downloads are possible offline).

Production swap: replace TfidfLsaEmbedder with an embedder backed by BGE-M3
(open weights) or Cohere embed-v4 (API), implementing the same `Embedder`
interface. No other module needs to change — `RetrievalService` only calls
`embed_query` / `embed_documents`.
"""
from __future__ import annotations

import abc
import re
from typing import Sequence

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config import DENSE_DIM


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z؀-ۿ]+", text.lower())


class Embedder(abc.ABC):
    """Contract any dense embedder (offline demo or production neural model)
    must satisfy so RetrievalService never needs to know which one is live."""

    @abc.abstractmethod
    def fit(self, corpus_texts: Sequence[str]) -> None:
        ...

    @abc.abstractmethod
    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        ...

    @abc.abstractmethod
    def embed_query(self, text: str) -> list[float]:
        ...

    @property
    @abc.abstractmethod
    def dim(self) -> int:
        ...


class TfidfLsaEmbedder(Embedder):
    """Offline demo dense encoder: TF-IDF -> TruncatedSVD (LSA).

    See module docstring: this is a classical IR baseline, not a neural
    embedding model. Production swap = BGE-M3 / Cohere embed-v4.
    """

    def __init__(self, n_components: int = DENSE_DIM):
        self.n_components = n_components
        self._vectorizer = TfidfVectorizer(
            tokenizer=_tokenize,
            token_pattern=None,
            lowercase=False,
            min_df=1,
            sublinear_tf=True,
        )
        self._svd: TruncatedSVD | None = None
        self._fitted = False

    def fit(self, corpus_texts: Sequence[str]) -> None:
        tfidf_matrix = self._vectorizer.fit_transform(corpus_texts)
        n_comp = min(self.n_components, max(2, min(tfidf_matrix.shape) - 1))
        self._svd = TruncatedSVD(n_components=n_comp, random_state=42)
        self._svd.fit(tfidf_matrix)
        self._fitted = True

    def _transform(self, texts: Sequence[str]) -> np.ndarray:
        if not self._fitted or self._svd is None:
            raise RuntimeError("TfidfLsaEmbedder.fit() must be called before use.")
        tfidf_matrix = self._vectorizer.transform(texts)
        dense = self._svd.transform(tfidf_matrix)
        norms = np.linalg.norm(dense, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return dense / norms

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        return self._transform(list(texts)).tolist()

    def embed_query(self, text: str) -> list[float]:
        return self._transform([text])[0].tolist()

    @property
    def dim(self) -> int:
        if self._svd is None:
            return self.n_components
        return self._svd.n_components
