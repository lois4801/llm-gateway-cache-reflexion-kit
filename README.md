<div align="center">

<img src="assets/hero-banner.svg" alt="llm-gateway-cache-reflexion-kit — Volcanic Basalt & Molten Saffron" width="1000">

<br/>

[![CI](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/llm-gateway-cache-reflexion-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-161412?style=flat-square&labelColor=FBBF24)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>LLM Gateway, Semantic Cache & Reflexion Kit</strong> — Two-tier L1/L2 semantic caching, circuit-breaker provider failover with strict BYOK isolation, bounded 5-dimension reflexion loops, and OTel tracing.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="llm-gateway-cache-reflexion-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Shows prompts checking the L1/L2 Semantic Cache first, routing through Circuit-Breaker Provider Failover (respecting BYOK strictness), refining via Bounded Reflexion, and exporting OTel spans.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="llm-gateway-cache-reflexion-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Illustrates cache-hit short-circuiting, automatic failover on provider errors, and bounded reflexion convergence.

---

## 2. Why This Matters

Production LLM gateways must cut repeat token spend with semantic caching, isolate provider outages with circuit breakers, guarantee that BYOK tenant keys never silently fall back to shared accounts, and bound self-critique loops so latency stays predictable. This kit implements all four controls with OTel-compatible span export.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `cache.py` | TwoTierSemanticCache, InMemoryCacheBackend | Exact L1 hash lookup plus L2 token-similarity semantic hit detection with TTL |
| `router.py` | ProviderRouter, CircuitBreaker | Managed multi-provider failover vs. strict BYOK zero-fallback enforcement |
| `reflexion.py` | BoundedReflexionEngine | Iterative 5-dimension generator/critic loop capped by max iterations and target score |
| `tracing.py / cli.py` | OtelCompatibleTracer, llm-gateway-kit CLI | Nested trace/span capture with OTLP JSON export and runnable audit CLI |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
llm-gateway-kit
```

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Volcanic Basalt & Molten Saffron` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
