import pytest

from llm_gateway_cache_reflexion_kit.audit import run_audit
from llm_gateway_cache_reflexion_kit.cache import InMemoryCacheBackend, TwoTierSemanticCache
from llm_gateway_cache_reflexion_kit.cli import main as cli_main
from llm_gateway_cache_reflexion_kit.reflexion import BoundedReflexionEngine
from llm_gateway_cache_reflexion_kit.router import (
    AllProvidersFailedError,
    ByokZeroFallbackError,
    CircuitBreaker,
    ProviderRouter,
)
from llm_gateway_cache_reflexion_kit.schemas import (
    CacheTier,
    CircuitState,
    GatewayRequest,
    ProviderMode,
    ReflexionDimensionScore,
)
from llm_gateway_cache_reflexion_kit.tracing import OtelCompatibleTracer


def test_in_memory_cache_set_get_delete_and_scan():
    cache = TwoTierSemanticCache(backend=InMemoryCacheBackend())
    entry = cache.store("m1", "hi", "hello", "p1")
    assert cache.backend.get(entry.key) is not None
    assert len(cache.backend.scan_entries()) == 1
    cache.backend.delete(entry.key)
    assert cache.backend.get(entry.key) is None


def test_two_tier_cache_exact_hit_and_miss():
    cache = TwoTierSemanticCache(backend=InMemoryCacheBackend(), similarity_threshold=0.85)
    tier, entry, _ = cache.lookup("gpt-mini", "reset password")
    assert tier is CacheTier.MISS and entry is None
    cache.store("gpt-mini", "reset password", "Click forgot password.", "p1")
    tier2, entry2, score = cache.lookup("gpt-mini", "reset password")
    assert tier2 is CacheTier.L1_EXACT and entry2 is not None and score == 1.0


def test_two_tier_cache_semantic_near_duplicate_hit():
    cache = TwoTierSemanticCache(backend=InMemoryCacheBackend(), similarity_threshold=0.5)
    cache.store("gpt-mini", "how to reset my account password", "Use the password recovery link.", "p1")
    tier, entry, _ = cache.lookup("gpt-mini", "how do I reset account password")
    assert tier in (CacheTier.L1_EXACT, CacheTier.L2_SEMANTIC) and entry is not None


def test_two_tier_cache_stats_increment():
    cache = TwoTierSemanticCache(backend=InMemoryCacheBackend())
    cache.lookup("m1", "miss-1")
    cache.store("m1", "hit-1", "resp-1", "p1")
    cache.lookup("m1", "hit-1")
    st = cache.stats()
    assert st["misses"] >= 1 and st["l1_hits"] >= 1


def test_circuit_breaker_opens_after_threshold_failures():
    cb = CircuitBreaker(failure_threshold=2, recovery_timeout_s=60.0)
    assert cb.allow_request(now=10.0) is True
    cb.record_failure(now=10.0)
    cb.record_failure(now=11.0)
    assert cb.state is CircuitState.OPEN
    assert cb.allow_request(now=12.0) is False


def test_circuit_breaker_recovers_on_success():
    cb = CircuitBreaker(failure_threshold=1, recovery_timeout_s=0.0)
    cb.record_failure(now=10.0)
    assert cb.allow_request(now=11.0) is True
    cb.record_success()
    assert cb.state is CircuitState.CLOSED


def test_router_byok_zero_fallback_raises_on_primary_failure():
    def fail_primary(_req):
        raise RuntimeError("primary down")
    def ok_backup(_req):
        return "backup-ok"
    router = ProviderRouter(providers={"primary": fail_primary, "backup": ok_backup})
    req = GatewayRequest(prompt="hello", model="m1", provider_order=("primary", "backup"), mode=ProviderMode.BYOK_STRICT, byok_key_id="k-1")
    with pytest.raises(ByokZeroFallbackError):
        router.complete(req)


def test_router_managed_mode_fails_over_to_backup():
    def fail_primary(_req):
        raise RuntimeError("primary down")
    def ok_backup(_req):
        return "backup-ok"
    router = ProviderRouter(providers={"primary": fail_primary, "backup": ok_backup})
    req = GatewayRequest(prompt="hello", model="m1", provider_order=("primary", "backup"), mode=ProviderMode.PLATFORM_MANAGED)
    resp = router.complete(req)
    assert resp.provider == "backup"
    assert resp.content == "backup-ok"


def test_router_all_providers_failed_raises():
    def boom(_req):
        raise RuntimeError("down")
    router = ProviderRouter(providers={"p1": boom, "p2": boom})
    req = GatewayRequest(prompt="hello", model="m1", provider_order=("p1", "p2"), mode=ProviderMode.PLATFORM_MANAGED)
    with pytest.raises(AllProvidersFailedError):
        router.complete(req)


def test_bounded_reflexion_engine_improves_within_bound():
    engine = BoundedReflexionEngine(max_iterations=3, target_score=0.9)
    calls = {"n": 0}
    def gen(_p, iteration, _last):
        calls["n"] = iteration
        return f"Draft {iteration} with clear details."
    def crit(_p, _draft):
        score = min(1.0, 0.5 + 0.2 * calls["n"])
        dims = ("accuracy", "clarity", "completeness", "safety", "conciseness")
        return tuple(ReflexionDimensionScore(dimension=d, score=score, feedback="refine") for d in dims)
    res = engine.run(task_prompt="Explain rate limiting", generator=gen, critic=crit)
    assert len(res.rounds) <= 3
    assert res.final_score >= 0.7


def test_otel_tracer_records_nested_spans_and_exports_dict():
    tracer = OtelCompatibleTracer(service_name="gateway-test")
    with tracer.span("root", attributes={"provider": "primary"}):
        with tracer.span("child"):
            pass
    assert len(tracer.spans) == 2
    exported = tracer.export_otlp_json()
    assert isinstance(exported, dict)


def test_run_audit_returns_structured_dict():
    rep = run_audit()
    assert isinstance(rep, dict) and len(rep) > 0


def test_cli_main_runs_cleanly(capsys):
    rc = cli_main([])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0


def test_otel_tracer_ids_are_unique():
    assert OtelCompatibleTracer.new_trace_id() != OtelCompatibleTracer.new_trace_id()
    assert OtelCompatibleTracer.new_span_id() != OtelCompatibleTracer.new_span_id()
