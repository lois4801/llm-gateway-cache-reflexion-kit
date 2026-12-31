"""End-to-end audit runner verifying L1/L2 cache, failover, BYOK zero-fallback, Reflexion, and OTLP."""

from __future__ import annotations

from typing import Any

from .cache import TwoTierSemanticCache
from .reflexion import BoundedReflexionEngine, FIVE_DIMENSIONS
from .router import ByokZeroFallbackError, ProviderRouter
from .schemas import CacheTier, CircuitState, GatewayRequest, ProviderMode, ReflexionDimensionScore
from .tracing import OtelCompatibleTracer


def run_audit() -> dict[str, Any]:
    cache = TwoTierSemanticCache(similarity_threshold=0.92)
    tracer = OtelCompatibleTracer()

    def failing_primary(_req: GatewayRequest) -> str:
        raise RuntimeError("upstream_timeout")

    def healthy_secondary(req: GatewayRequest) -> str:
        return f"Grounded response for: {req.prompt}"

    router = ProviderRouter(
        providers={"primary": failing_primary, "secondary": healthy_secondary},
        cache=cache,
        tracer=tracer,
        failure_threshold=2,
    )

    q = "What is the Halifax transit transfer window policy?"
    r1 = router.complete(GatewayRequest(prompt=q, model="enterprise-fast", provider_order=("primary", "secondary")))
    r2 = router.complete(GatewayRequest(prompt=q, model="enterprise-fast", provider_order=("primary", "secondary")))
    r3 = router.complete(
        GatewayRequest(
            prompt="What is the Halifax transit transfer window policy",
            model="enterprise-fast",
            provider_order=("primary", "secondary"),
        )
    )
    # Trigger second primary failure with cache disabled to open circuit
    router.complete(
        GatewayRequest(
            prompt="uncached status check",
            model="enterprise-fast",
            provider_order=("primary", "secondary"),
            cache_enabled=False,
        )
    )

    byok_blocked = False
    byok_router = ProviderRouter(providers={"primary": failing_primary, "secondary": healthy_secondary})
    try:
        byok_router.complete(
            GatewayRequest(
                prompt="Tenant private audit",
                model="enterprise-fast",
                provider_order=("primary", "secondary"),
                mode=ProviderMode.BYOK_STRICT,
                byok_key_id="byok-key-01",
                cache_enabled=False,
            )
        )
    except ByokZeroFallbackError:
        byok_blocked = True

    reflexion = BoundedReflexionEngine(target_score=0.88, max_iterations=3).run(
        "Summarize SLA policy",
        generator=lambda prompt, it, _fb: "v1-brief" if it == 1 else f"v{it}-grounded: {prompt}",
        critic=lambda _p, draft: tuple(
            ReflexionDimensionScore(dimension=d, score=(0.225 if "v1" in draft else 0.9043), feedback="ok")
            for d in FIVE_DIMENSIONS
        ),
    )
    otlp = tracer.export_otlp_json()
    span_count = len(otlp["resourceSpans"][0]["scopeSpans"][0]["spans"])

    passed = (
        r1.fallback_used is True
        and r2.cache_tier == CacheTier.L1_EXACT
        and r3.cache_tier in (CacheTier.L1_EXACT, CacheTier.L2_SEMANTIC)
        and router.circuits["primary"].state == CircuitState.OPEN
        and byok_blocked is True
        and reflexion.converged is True
        and reflexion.final_score > reflexion.initial_score
        and span_count >= 4
    )
    return {
        "suite": "llm-gateway-cache-reflexion-kit",
        "passed": passed,
        "cache": cache.stats(),
        "router": {
            "managed_failover_provider": r1.provider,
            "primary_circuit_state": router.circuits["primary"].state.value,
            "byok_zero_fallback_enforced": byok_blocked,
        },
        "reflexion": {
            "initial_score": reflexion.initial_score,
            "final_score": reflexion.final_score,
            "iterations": len(reflexion.rounds),
            "converged": reflexion.converged,
        },
        "telemetry": {"otlp_spans_exported": span_count},
    }
