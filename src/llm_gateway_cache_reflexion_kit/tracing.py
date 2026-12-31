"""Zero-dependency OpenTelemetry-compatible span recorder and OTLP JSON exporter."""

from __future__ import annotations

import secrets
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Iterator

from .schemas import TelemetrySpan


@dataclass
class _MutableSpan:
    trace_id: str
    span_id: str
    name: str
    start_ns: int
    parent_span_id: str | None = None
    attributes: dict[str, Any] = field(default_factory=dict)
    status: str = "OK"


class OtelCompatibleTracer:
    """Records nested execution spans and exports OTLP-shaped JSON without external SDKs."""

    def __init__(self, service_name: str = "llm-gateway-cache-reflexion-kit") -> None:
        self.service_name = service_name
        self._spans: list[TelemetrySpan] = []

    @staticmethod
    def new_trace_id() -> str:
        return secrets.token_hex(16)

    @staticmethod
    def new_span_id() -> str:
        return secrets.token_hex(8)

    @contextmanager
    def span(
        self,
        name: str,
        trace_id: str | None = None,
        parent_span_id: str | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[_MutableSpan]:
        m = _MutableSpan(
            trace_id=trace_id or self.new_trace_id(),
            span_id=self.new_span_id(),
            name=name,
            start_ns=time.time_ns(),
            parent_span_id=parent_span_id,
            attributes=dict(attributes or {}),
        )
        try:
            yield m
        except Exception:
            m.status = "ERROR"
            raise
        finally:
            self._spans.append(
                TelemetrySpan(
                    trace_id=m.trace_id,
                    span_id=m.span_id,
                    name=m.name,
                    start_ns=m.start_ns,
                    end_ns=max(m.start_ns, time.time_ns()),
                    parent_span_id=m.parent_span_id,
                    attributes=dict(m.attributes),
                    status=m.status,
                )
            )

    @property
    def spans(self) -> tuple[TelemetrySpan, ...]:
        return tuple(self._spans)

    def export_otlp_json(self) -> dict[str, Any]:
        return {
            "resourceSpans": [
                {
                    "resource": {
                        "attributes": [{"key": "service.name", "value": {"stringValue": self.service_name}}]
                    },
                    "scopeSpans": [
                        {
                            "scope": {"name": "llm_gateway_cache_reflexion_kit"},
                            "spans": [
                                {
                                    "traceId": s.trace_id,
                                    "spanId": s.span_id,
                                    "parentSpanId": s.parent_span_id,
                                    "name": s.name,
                                    "startTimeUnixNano": str(s.start_ns),
                                    "endTimeUnixNano": str(s.end_ns),
                                    "status": {"code": s.status},
                                    "attributes": [
                                        {"key": k, "value": {"stringValue": str(v)}}
                                        for k, v in s.attributes.items()
                                    ],
                                }
                                for s in self._spans
                            ],
                        }
                    ],
                }
            ]
        }
