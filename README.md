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

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **LLM Gateway Semantic Cache, Failover & Reflexion Budget** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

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
