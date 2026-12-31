import pytest

from llm_gateway_cache_reflexion_kit.schemas import (
    CacheTier,
    CircuitState,
    GatewayRequest,
    ProviderMode,
    ReflexionDimensionScore,
    TelemetrySpan,
)


def test_gateway_request_byok_validation() -> None:
    req = GatewayRequest(
        prompt="Summarize SLA metrics",
        model="enterprise-fast",
        provider_order=("primary-cloud", "secondary-cloud"),
        mode=ProviderMode.BYOK_STRICT,
        byok_key_id="tenant-key-01",
    )
    assert req.mode == ProviderMode.BYOK_STRICT

    with pytest.raises(ValueError, match="byok_key_id"):
        GatewayRequest(
            prompt="Summarize SLA metrics",
            model="enterprise-fast",
            provider_order=("primary-cloud",),
            mode=ProviderMode.BYOK_STRICT,
        )

    with pytest.raises(ValueError, match="provider_order"):
        GatewayRequest(prompt="Hi", model="m1", provider_order=())


def test_reflexion_score_and_span_bounds() -> None:
    s = ReflexionDimensionScore(dimension="grounding", score=0.92, feedback="All claims cited.")
    assert s.score == 0.92
    with pytest.raises(ValueError, match="score"):
        ReflexionDimensionScore(dimension="grounding", score=1.5, feedback="invalid")

    span = TelemetrySpan(trace_id="t1", span_id="s1", name="gateway.complete", start_ns=100, end_ns=250)
    assert span.status == "OK"
    assert CacheTier.L2_SEMANTIC.value == "l2_semantic"
    assert CircuitState.OPEN.value == "open"
    with pytest.raises(ValueError, match="end_ns"):
        TelemetrySpan(trace_id="t1", span_id="s1", name="bad", start_ns=300, end_ns=100)
