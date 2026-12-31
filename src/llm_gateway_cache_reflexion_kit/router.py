"""Circuit-breaker failover router with strict BYOK zero-fallback enforcement."""

from __future__ import annotations

import time
from typing import Callable

from .cache import TwoTierSemanticCache
from .schemas import CacheTier, CircuitState, GatewayRequest, GatewayResponse, ProviderMode
from .tracing import OtelCompatibleTracer


class ByokZeroFallbackError(RuntimeError):
    """Raised when a strict BYOK primary provider fails and fallback is forbidden."""


class AllProvidersFailedError(RuntimeError):
    """Raised when every candidate provider fails or has an open circuit."""


class CircuitBreaker:
    """Per-provider three-state circuit breaker."""

    def __init__(self, failure_threshold: int = 2, recovery_timeout_s: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout_s = recovery_timeout_s
        self.state = CircuitState.CLOSED
        self.consecutive_failures = 0
        self._opened_at: float | None = None

    def allow_request(self, now: float | None = None) -> bool:
        ts = now if now is not None else time.time()
        if self.state == CircuitState.CLOSED:
            return True
        if self.state == CircuitState.OPEN:
            if self._opened_at is not None and (ts - self._opened_at) >= self.recovery_timeout_s:
                self.state = CircuitState.HALF_OPEN
                return True
            return False
        return True

    def record_success(self) -> None:
        self.consecutive_failures = 0
        self.state = CircuitState.CLOSED
        self._opened_at = None

    def record_failure(self, now: float | None = None) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self._opened_at = now if now is not None else time.time()


ProviderCallable = Callable[[GatewayRequest], str]


class ProviderRouter:
    """Routes completion requests across providers with L1/L2 cache, circuit breaking, and BYOK rules."""

    def __init__(
        self,
        providers: dict[str, ProviderCallable],
        cache: TwoTierSemanticCache | None = None,
        tracer: OtelCompatibleTracer | None = None,
        failure_threshold: int = 2,
        recovery_timeout_s: float = 30.0,
    ) -> None:
        self._providers = dict(providers)
        self.cache = cache or TwoTierSemanticCache()
        self.tracer = tracer or OtelCompatibleTracer()
        self.circuits: dict[str, CircuitBreaker] = {
            name: CircuitBreaker(failure_threshold=failure_threshold, recovery_timeout_s=recovery_timeout_s)
            for name in providers
        }

    def complete(self, request: GatewayRequest) -> GatewayResponse:
        start = time.perf_counter()
        trace_id = request.trace_id or self.tracer.new_trace_id()
        with self.tracer.span("gateway.complete", trace_id=trace_id, attributes={"model": request.model, "mode": request.mode.value}) as sp:
            if request.cache_enabled:
                tier, hit, sim = self.cache.lookup(request.model, request.prompt)
                if hit is not None:
                    sp.attributes["cache.tier"] = tier.value
                    return GatewayResponse(
                        content=hit.response,
                        provider=hit.provider,
                        cache_tier=tier,
                        similarity=sim,
                        latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
                        fallback_used=False,
                        trace_id=trace_id,
                    )

            candidates = (request.provider_order[0],) if request.mode == ProviderMode.BYOK_STRICT else request.provider_order
            errors: list[str] = []

            for idx, provider_name in enumerate(candidates):
                fn = self._providers.get(provider_name)
                if fn is None:
                    errors.append(f"{provider_name}: unregistered")
                    continue
                circuit = self.circuits[provider_name]
                if not circuit.allow_request():
                    errors.append(f"{provider_name}: circuit_open")
                    continue
                try:
                    output = fn(request)
                    circuit.record_success()
                    if request.cache_enabled:
                        self.cache.store(request.model, request.prompt, output, provider_name)
                    sp.attributes["provider"] = provider_name
                    sp.attributes["fallback_used"] = idx > 0
                    return GatewayResponse(
                        content=output,
                        provider=provider_name,
                        cache_tier=CacheTier.MISS,
                        similarity=0.0,
                        latency_ms=round((time.perf_counter() - start) * 1000.0, 3),
                        fallback_used=idx > 0,
                        trace_id=trace_id,
                    )
                except Exception as exc:
                    circuit.record_failure()
                    errors.append(f"{provider_name}: {exc}")
                    if request.mode == ProviderMode.BYOK_STRICT:
                        sp.status = "ERROR"
                        raise ByokZeroFallbackError(
                            f"Strict BYOK primary provider '{provider_name}' failed; cross-provider fallback is prohibited."
                        ) from exc

            sp.status = "ERROR"
            raise AllProvidersFailedError(f"All providers failed: {'; '.join(errors)}")
