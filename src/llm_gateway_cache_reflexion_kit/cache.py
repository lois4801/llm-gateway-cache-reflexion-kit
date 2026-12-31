"""Two-tier L1 Exact + L2 Semantic Cosine Cache with Redis-ready backend adapter."""

from __future__ import annotations

import hashlib
import math
import re
import time
from collections import Counter
from dataclasses import dataclass
from typing import Protocol

from .schemas import CacheTier


@dataclass(frozen=True)
class CacheEntry:
    """Stored cache payload with embedding vector and expiry timestamp."""

    key: str
    prompt: str
    response: str
    provider: str
    vector: dict[str, float]
    expires_at: float


class CacheBackendAdapter(Protocol):
    """Redis-compatible storage interface for L1/L2 cache backends."""

    def get(self, key: str) -> CacheEntry | None: ...
    def set(self, key: str, entry: CacheEntry) -> None: ...
    def scan_entries(self) -> list[CacheEntry]: ...
    def delete(self, key: str) -> None: ...


class InMemoryCacheBackend:
    """In-memory implementation of CacheBackendAdapter for local tests and single-node deployments."""

    def __init__(self) -> None:
        self._store: dict[str, CacheEntry] = {}

    def get(self, key: str) -> CacheEntry | None:
        return self._store.get(key)

    def set(self, key: str, entry: CacheEntry) -> None:
        self._store[key] = entry

    def scan_entries(self) -> list[CacheEntry]:
        return list(self._store.values())

    def delete(self, key: str) -> None:
        self._store.pop(key, None)


def _embed_text(text: str) -> dict[str, float]:
    """Deterministic unit-normalized token + character trigram vector for semantic cosine matching."""
    cleaned = re.sub(r"\s+", " ", text.strip().lower())
    tokens = re.findall(r"[a-z0-9]+", cleaned)
    features: Counter[str] = Counter()
    for tok in tokens:
        features[f"w:{tok}"] += 2.0
    padded = f" {cleaned} "
    for i in range(max(0, len(padded) - 2)):
        features[f"c:{padded[i:i + 3]}"] += 1.0
    norm = math.sqrt(sum(v * v for v in features.values()))
    if norm == 0.0:
        return {}
    return {k: v / norm for k, v in features.items()}


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    if len(a) > len(b):
        a, b = b, a
    return max(0.0, min(1.0, sum(val * b.get(k, 0.0) for k, val in a.items())))


class TwoTierSemanticCache:
    """L1 exact SHA-256 lookup + L2 semantic cosine lookup (default threshold 0.92)."""

    def __init__(
        self,
        backend: CacheBackendAdapter | None = None,
        similarity_threshold: float = 0.92,
        ttl_seconds: float = 300.0,
    ) -> None:
        if not (0.0 < similarity_threshold <= 1.0):
            raise ValueError("similarity_threshold must be in (0.0, 1.0]")
        self.backend = backend or InMemoryCacheBackend()
        self.similarity_threshold = similarity_threshold
        self.ttl_seconds = ttl_seconds
        self.l1_hits = 0
        self.l2_hits = 0
        self.misses = 0

    @staticmethod
    def _exact_key(model: str, prompt: str) -> str:
        norm = re.sub(r"\s+", " ", prompt.strip().lower())
        digest = hashlib.sha256(f"{model}::{norm}".encode("utf-8")).hexdigest()
        return f"l1:{model}:{digest}"

    def lookup(self, model: str, prompt: str) -> tuple[CacheTier, CacheEntry | None, float]:
        now = time.time()
        exact_key = self._exact_key(model, prompt)
        exact = self.backend.get(exact_key)
        if exact is not None:
            if exact.expires_at > now:
                self.l1_hits += 1
                return CacheTier.L1_EXACT, exact, 1.0
            self.backend.delete(exact_key)

        q_vec = _embed_text(prompt)
        best_entry: CacheEntry | None = None
        best_sim = 0.0
        for entry in self.backend.scan_entries():
            if not entry.key.startswith(f"l1:{model}:"):
                continue
            if entry.expires_at <= now:
                self.backend.delete(entry.key)
                continue
            sim = _cosine(q_vec, entry.vector)
            if sim > best_sim:
                best_sim = sim
                best_entry = entry

        if best_entry is not None and best_sim >= self.similarity_threshold:
            self.l2_hits += 1
            return CacheTier.L2_SEMANTIC, best_entry, round(best_sim, 6)

        self.misses += 1
        return CacheTier.MISS, None, round(best_sim, 6)

    def store(self, model: str, prompt: str, response: str, provider: str) -> CacheEntry:
        key = self._exact_key(model, prompt)
        entry = CacheEntry(
            key=key,
            prompt=prompt,
            response=response,
            provider=provider,
            vector=_embed_text(prompt),
            expires_at=time.time() + self.ttl_seconds,
        )
        self.backend.set(key, entry)
        return entry

    def stats(self) -> dict[str, int | float]:
        total = self.l1_hits + self.l2_hits + self.misses
        hit_rate = ((self.l1_hits + self.l2_hits) / total) if total else 0.0
        return {
            "l1_hits": self.l1_hits,
            "l2_hits": self.l2_hits,
            "misses": self.misses,
            "hit_rate": round(hit_rate, 4),
        }
