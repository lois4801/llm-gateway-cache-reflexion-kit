<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="llm-gateway-cache-reflexion-kit — Semantic Cache, Circuit-Breaker Failover, BYOK, Reflexion, and OTel Tracing" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-4338CA?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-B45309?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live Gateway](https://img.shields.io/badge/Live%20App-AI%20Gateway-4F46E5?style=flat-square)](https://jay-lois-ai-gateway-production.up.railway.app/health)

<p>A pure-Python reliability toolkit for <strong>Large Language Model (LLM) Gateways</strong>: L1 Exact + L2 Semantic Cosine Caching (<code>0.92</code> threshold, Redis-ready adapter), <strong>Circuit-Breaker Failover</strong> with strict <strong>Bring Your Own Key (BYOK)</strong> zero-fallback isolation, <strong>Bounded 5-Dimension Reflexion</strong>, and <strong>OpenTelemetry (OTel)</strong>-compatible JSON span export.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** review the 4 small [Merged Pull Requests](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) is green, then ping the live [Lodeeka AI Gateway health endpoint](https://jay-lois-ai-gateway-production.up.railway.app/health).

## 1. What This Repository Is For (Plain English)

Calling a single model provider directly in production creates four immediate risks: duplicate requests burn budget, provider outages break customer workflows, enterprise tenants using their own API keys must never have confidential prompts rerouted to a third-party fallback, and weak first-draft answers need structured self-critique before reaching users.

`llm-gateway-cache-reflexion-kit` solves all four in a clean, zero-dependency Python package:

1. **Two-Tier L1/L2 Semantic Cache**: Checks exact SHA-256 hash matches first (L1), then cosine similarity across normalized token + character-trigram vectors at a `0.92` threshold (L2), behind a Redis-ready `CacheBackendAdapter` protocol.
2. **Circuit-Breaker Failover + Strict BYOK Zero-Fallback**: Automatically fails over to secondary providers in `PLATFORM_MANAGED` mode when a primary trips its circuit breaker (`CLOSED → OPEN → HALF_OPEN`), while raising `ByokZeroFallbackError` in `BYOK_STRICT` mode so tenant data never leaves the chosen provider.
3. **Bounded 5-Dimension Reflexion Loop**: Runs `generate → critique → revise` across 5 explicit dimensions (`grounding`, `completeness`, `clarity`, `policy_safety`, `conciseness`) with an early-stop score threshold and hard iteration cap.
4. **OpenTelemetry-Compatible Span Exporter**: Captures nested execution spans and exports OTLP-shaped `resourceSpans` JSON with zero external SDK overhead.

---

## 2. Workflow Process (Animated Visual)

<div align="center">
  <img src="assets/workflow-process.gif" alt="LLM Gateway Semantic Cache, Circuit Breaker, BYOK, and 5D Reflexion Workflow Process" width="900">
</div>

**Plain-English Explanation:** Every completion request entering **Lodeeka AI Gateway** is assigned a trace ID and checked against the **L1 Exact / L2 Semantic Cache** (`0.92` threshold). Cache hits return immediately without paying upstream latency or token cost. On a cache miss, the **Provider Router** enforces either platform-managed circuit-breaker failover or strict **BYOK zero-fallback**. High-stakes outputs can then pass through the **Bounded 5-Dimension Reflexion** loop (improving weak drafts from `0.2250 → 0.9043`), while every step emits structured **OpenTelemetry (OTel)** spans for **Trueline AI** observability.

---

## 3. Architecture & Data Flow (Animated Visual)

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="LLM Gateway Reliability and Telemetry Data Flow" width="900">
</div>

**Plain-English Explanation:** Typed requests from Lodeeka applications flow through a pluggable cache adapter (in-memory for unit tests, Redis-compatible in production), then through per-provider three-state circuit breakers (`CLOSED`, `OPEN`, `HALF_OPEN`). The critic engine scores drafts across five explicit quality dimensions and halts as soon as the target threshold or iteration cap is reached. Finally, all execution traces are serialized into standard OTLP JSON for downstream inspection and CI audit verification.

---

## 4. Where It Is Applied in the Live Lodeeka Suite

> [!IMPORTANT]
> This public repository extracts the generic gateway reliability primitives used in **Lodeeka AI Gateway**. Private application credentials, provider keys, and commercial source code are never stored here.

| Live Lodeeka App | Role in Ecosystem | How This Layer Applies | Live URL |
| --- | --- | --- | --- |
| **Lodeeka AI Gateway** | Multi-Provider Routing & Caching | Live L1/L2 semantic cache (`/api/cache/stats`), circuit breakers (`/api/router/circuits`), strict BYOK policy, and 5-dimension Reflexion (`/api/gateway/reflexion`). | [jay-lois-ai-gateway-production.up.railway.app/health](https://jay-lois-ai-gateway-production.up.railway.app/health) |
| **Trueline AI** | Quality & Observability | Consumes OpenTelemetry-compatible trace spans and evaluation metrics for release readiness. | [trueline.lodeeka.com](https://trueline.lodeeka.com) |
| **Jay Lois Portfolio Hub** | Live Engineering Showcase | Full architecture, role-aligned proof matrix, and interactive benchmarks. | [engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com) |

---

## 5. Quickstart & Sample Audit Output

```bash
pip install -e ".[dev]"
pytest -v
llm-gateway-kit audit
```

<details>
<summary><strong>Click to inspect sample JSON audit report emitted by <code>llm-gateway-kit audit</code></strong></summary>

```json
{
  "suite": "llm-gateway-cache-reflexion-kit",
  "passed": true,
  "cache": {
    "l1_hits": 1,
    "l2_hits": 1,
    "misses": 1,
    "hit_rate": 0.6667
  },
  "router": {
    "managed_failover_provider": "secondary",
    "primary_circuit_state": "open",
    "byok_zero_fallback_enforced": true
  },
  "reflexion": {
    "initial_score": 0.225,
    "final_score": 0.9043,
    "iterations": 2,
    "converged": true
  },
  "telemetry": {
    "otlp_spans_exported": 4
  }
}
```

</details>

---

## 6. Design Decisions, Tradeoffs & Known Limitations

- **Strict BYOK isolation over availability**: In `BYOK_STRICT` mode, failing fast with `ByokZeroFallbackError` is an intentional security boundary—silently routing a tenant's BYOK prompt to another provider would violate enterprise data-residency contracts.
- **Pluggable `CacheBackendAdapter` protocol**: Ships with `InMemoryCacheBackend` for zero-setup testing while matching Redis `get`/`set`/`scan`/`delete` semantics for multi-replica deployments.
- **Honest scope note**: The built-in L2 semantic vectorizer uses deterministic token + character-trigram embeddings so unit tests run offline with zero model downloads; production gateways can plug in neural embeddings behind the same `0.92` cosine threshold.

---

## 7. Logical Pull Request (PR) Breakdown

| PR | Branch | Scope | Link |
| --- | --- | --- | --- |
| **PR #1** | `feat/core-schemas` | Typed schemas for cache tiers, circuit states, BYOK requests, 5D Reflexion, and OTel spans | [View PR #1](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/pull/1) |
| **PR #2** | `feat/core-engine` | L1/L2 semantic cache, circuit-breaker + BYOK router, bounded 5D Reflexion, and OTLP JSON tracer | [View PR #2](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/pull/2) |
| **PR #3** | `feat/cli-and-audit` | End-to-end JSON audit runner, `llm-gateway-kit` CLI entrypoint, and integration tests | [View PR #3](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive README | [View PR #4](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/pull/4) |
