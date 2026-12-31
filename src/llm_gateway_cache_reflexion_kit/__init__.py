"""Pure-Python LLM Gateway primitives: L1/L2 Semantic Cache, Circuit-Breaker Failover, BYOK, Reflexion, and OTel."""

from .audit import run_audit
from .cache import CacheBackendAdapter, CacheEntry, InMemoryCacheBackend, TwoTierSemanticCache
from .reflexion import BoundedReflexionEngine, FIVE_DIMENSIONS
from .router import AllProvidersFailedError, ByokZeroFallbackError, CircuitBreaker, ProviderRouter
from .schemas import (
    CacheTier,
    CircuitState,
    GatewayRequest,
    GatewayResponse,
    ProviderMode,
    ReflexionDimensionScore,
    ReflexionResult,
    ReflexionRound,
    TelemetrySpan,
)
from .tracing import OtelCompatibleTracer

__version__ = "0.1.0"
__all__ = [
    "__version__",
    "AllProvidersFailedError",
    "BoundedReflexionEngine",
    "ByokZeroFallbackError",
    "CacheBackendAdapter",
    "CacheEntry",
    "CacheTier",
    "CircuitBreaker",
    "CircuitState",
    "FIVE_DIMENSIONS",
    "GatewayRequest",
    "GatewayResponse",
    "InMemoryCacheBackend",
    "OtelCompatibleTracer",
    "ProviderMode",
    "ProviderRouter",
    "ReflexionDimensionScore",
    "ReflexionResult",
    "ReflexionRound",
    "TelemetrySpan",
    "TwoTierSemanticCache",
    "run_audit",
]
