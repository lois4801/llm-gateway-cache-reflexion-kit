"""Typed schemas for LLM Gateway caching, circuit-breaking, BYOK, Reflexion, and tracing."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class CacheTier(str, Enum):
    """Cache resolution tier for a gateway request."""

    L1_EXACT = "l1_exact"
    L2_SEMANTIC = "l2_semantic"
    MISS = "miss"


class CircuitState(str, Enum):
    """Three-state circuit breaker lifecycle."""

    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class ProviderMode(str, Enum):
    """Routing policy mode controlling cross-provider failover."""

    PLATFORM_MANAGED = "platform_managed"
    BYOK_STRICT = "byok_strict"


@dataclass(frozen=True)
class GatewayRequest:
    """Normalized completion request entering the gateway."""

    prompt: str
    model: str
    provider_order: tuple[str, ...]
    mode: ProviderMode = ProviderMode.PLATFORM_MANAGED
    byok_key_id: str | None = None
    cache_enabled: bool = True
    trace_id: str = ""

    def __post_init__(self) -> None:
        if not self.prompt or not self.prompt.strip():
            raise ValueError("prompt must be non-empty")
        if not self.model or not self.model.strip():
            raise ValueError("model must be non-empty")
        if not self.provider_order:
            raise ValueError("provider_order must contain at least one provider")
        if self.mode == ProviderMode.BYOK_STRICT and not self.byok_key_id:
            raise ValueError("byok_key_id is required when mode is BYOK_STRICT")


@dataclass(frozen=True)
class GatewayResponse:
    """Response metadata and output produced by the gateway."""

    content: str
    provider: str
    cache_tier: CacheTier
    similarity: float
    latency_ms: float
    fallback_used: bool
    trace_id: str


@dataclass(frozen=True)
class ReflexionDimensionScore:
    """Single-dimension critique score inside a bounded Reflexion round."""

    dimension: str
    score: float
    feedback: str

    def __post_init__(self) -> None:
        if not self.dimension.strip():
            raise ValueError("dimension must be non-empty")
        if not (0.0 <= self.score <= 1.0):
            raise ValueError("score must be within [0.0, 1.0]")


@dataclass(frozen=True)
class ReflexionRound:
    """Recorded draft, 5-dimension scores, and convergence flag for one iteration."""

    iteration: int
    draft: str
    dimension_scores: tuple[ReflexionDimensionScore, ...]
    aggregate_score: float
    passed: bool

    def __post_init__(self) -> None:
        if self.iteration < 1:
            raise ValueError("iteration must be >= 1")
        if not (0.0 <= self.aggregate_score <= 1.0):
            raise ValueError("aggregate_score must be within [0.0, 1.0]")


@dataclass(frozen=True)
class ReflexionResult:
    """End-to-end outcome of a bounded Reflexion self-critique loop."""

    final_output: str
    rounds: tuple[ReflexionRound, ...]
    initial_score: float
    final_score: float
    converged: bool


@dataclass(frozen=True)
class TelemetrySpan:
    """OpenTelemetry-compatible execution span."""

    trace_id: str
    span_id: str
    name: str
    start_ns: int
    end_ns: int
    parent_span_id: str | None = None
    attributes: dict[str, Any] = field(default_factory=dict)
    status: str = "OK"

    def __post_init__(self) -> None:
        if self.end_ns < self.start_ns:
            raise ValueError("end_ns must be >= start_ns")
