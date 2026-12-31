import pytest

from llm_gateway_cache_reflexion_kit.cache import TwoTierSemanticCache
from llm_gateway_cache_reflexion_kit.reflexion import BoundedReflexionEngine, FIVE_DIMENSIONS
from llm_gateway_cache_reflexion_kit.router import ByokZeroFallbackError, ProviderRouter
from llm_gateway_cache_reflexion_kit.schemas import (
    CacheTier,
    CircuitState,
    GatewayRequest,
    ProviderMode,
    ReflexionDimensionScore,
)
from llm_gateway_cache_reflexion_kit.tracing import OtelCompatibleTracer


def test_two_tier_semantic_cache_l1_and_l2() -> None:
    cache = TwoTierSemanticCache(similarity_threshold=0.92)
    cache.store("m1", "What is the Halifax transit transfer window policy?", "90 minutes.", "primary")

    tier1, hit1, sim1 = cache.lookup("m1", "What is the Halifax transit transfer window policy?")
    assert tier1 == CacheTier.L1_EXACT and hit1 is not None and sim1 == 1.0

    tier2, hit2, sim2 = cache.lookup("m1", "What is the Halifax transit transfer window policy")
    assert tier2 == CacheTier.L1_EXACT or (tier2 == CacheTier.L2_SEMANTIC and sim2 >= 0.92)
    assert hit2 is not None

    tier3, hit3, _ = cache.lookup("m1", "Completely unrelated aerospace telemetry question")
    assert tier3 == CacheTier.MISS and hit3 is None


def test_circuit_breaker_failover_and_strict_byok_zero_fallback() -> None:
    def failing_primary(_req: GatewayRequest) -> str:
        raise RuntimeError("primary 503")

    def healthy_secondary(req: GatewayRequest) -> str:
        return f"served:{req.prompt}"

    tracer = OtelCompatibleTracer()
    router = ProviderRouter(
        providers={"primary": failing_primary, "secondary": healthy_secondary},
        tracer=tracer,
        failure_threshold=2,
    )

    managed = GatewayRequest(
        prompt="Route status",
        model="fast",
        provider_order=("primary", "secondary"),
        mode=ProviderMode.PLATFORM_MANAGED,
        cache_enabled=False,
    )
    res1 = router.complete(managed)
    assert res1.provider == "secondary" and res1.fallback_used is True

    # Second failure opens primary circuit
    router.complete(managed)
    assert router.circuits["primary"].state == CircuitState.OPEN

    # Strict BYOK must NEVER fall back to secondary
    router_byok = ProviderRouter(
        providers={"primary": failing_primary, "secondary": healthy_secondary},
        failure_threshold=2,
    )
    byok_req = GatewayRequest(
        prompt="Confidential tenant query",
        model="fast",
        provider_order=("primary", "secondary"),
        mode=ProviderMode.BYOK_STRICT,
        byok_key_id="byok-tenant-9",
        cache_enabled=False,
    )
    with pytest.raises(ByokZeroFallbackError):
        router_byok.complete(byok_req)

    otlp = tracer.export_otlp_json()
    assert len(otlp["resourceSpans"][0]["scopeSpans"][0]["spans"]) == 2


def test_bounded_five_dimension_reflexion_improves_score() -> None:
    engine = BoundedReflexionEngine(target_score=0.88, max_iterations=3)

    def gen(prompt: str, iteration: int, _feedback) -> str:
        if iteration == 1:
            return "draft-v1"
        return f"grounded-revised-v{iteration}: {prompt}"

    def critic(_prompt: str, draft: str) -> tuple[ReflexionDimensionScore, ...]:
        base = 0.225 if "v1" in draft else 0.9043
        return tuple(ReflexionDimensionScore(dimension=d, score=base, feedback="checked") for d in FIVE_DIMENSIONS)

    result = engine.run("Explain SLA policy", gen, critic)
    assert result.converged is True
    assert result.initial_score == 0.225
    assert result.final_score == 0.9043
    assert len(result.rounds) == 2
