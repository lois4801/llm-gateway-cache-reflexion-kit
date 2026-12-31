import json

from llm_gateway_cache_reflexion_kit.audit import run_audit
from llm_gateway_cache_reflexion_kit.cli import main


def test_audit_report_passes() -> None:
    report = run_audit()
    assert report["passed"] is True
    assert report["router"]["byok_zero_fallback_enforced"] is True
    assert report["reflexion"]["converged"] is True
    assert report["telemetry"]["otlp_spans_exported"] >= 4


def test_cli_audit_emits_valid_json(capsys) -> None:
    code = main(["audit"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["suite"] == "llm-gateway-cache-reflexion-kit"
    assert payload["passed"] is True
