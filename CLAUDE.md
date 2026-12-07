# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A multi-tenant LLM gateway (FastAPI) built as a 7-day sprint; each "day" adds a capability (see README.md roadmap: routing/circuit-breaker fallbacks, tenant quotas & caching, guardrails/PII scrubbing, OpenTelemetry/FinOps, golden-dataset evals + CI gate, chaos testing). Day 1 (core proxy + streaming) is done. `tests/` and `evals/` exist but are empty so far.

## Commands

Python 3.13, managed with `uv` (`[tool.uv] package = false` — the app is not installed as a package; run from repo root so `app.*` imports resolve).

```bash
uv sync                                         # install deps
uv run uvicorn app.main:app --reload            # run gateway (default :8000)
uv run pytest -q                                # run tests
uv run pytest tests/test_x.py::test_name -q     # single test
make doc-preview DAY=2 TITLE="Smart Routing"    # generate docs/day-02-smart-routing.md from git diff
make finish DAY=2 TITLE="Smart Routing"         # pytest (failures ignored) + docgen + `git add .` + commit
```

Note: `make finish` runs `git add .` and commits everything — don't invoke it unless the user asks.

## Runtime dependencies

- **Ollama** at `http://localhost:11434/v1` (OpenAI-compatible API) is the upstream provider. Models: `llama3.1:8b` (primary) and `qwen2.5:3b` (fallback). Requires `ollama pull` of both.
- **Redis** at `redis://localhost:6379/0` is configured (for upcoming quota/caching work) but not yet used.

All settings live in `app/core/config.py` (`pydantic-settings`, so overridable via env vars like `PRIMARY_MODEL`, `READ_TIMEOUT_SEC`). `read_timeout_sec` is currently set very low (0.5s), likely intentionally to exercise timeout/fallback behavior.

## Architecture

Request flow: `app/main.py` → `app/providers/ollama_client.py` → Ollama.

- `POST /v1/chat/completions` accepts an OpenAI-style `ChatCompletionRequest` (`app/core/schemas.py`) plus an `X-Tenant-ID` header (defaults to `default-tenant`). If `model` is omitted, `settings.primary_model` is used. Upstream errors are mapped to HTTP 502.
- `ProviderClient` holds a single shared `httpx.AsyncClient` (module-level singleton in `main.py`, closed in the FastAPI `lifespan`) with explicit connect/read timeouts and connection pool limits.
- **Non-streaming**: response is the upstream JSON with an added `gateway_meta` object (request_id, tenant_id, routed_model, latency_ms).
- **Streaming**: SSE lines are re-emitted without buffering. The client sets `stream_options.include_usage` so the final chunk carries token usage, measures TTFT on the first line, and injects an extra `data: {"gateway_meta": ...}` event (with ttft_ms / total_latency_ms) immediately **before** `data: [DONE]`. `X-Request-ID` / `X-Tenant-ID` are returned as response headers.
- `stream_chat_completion1` in the provider is a dead earlier (raw-bytes passthrough) version.

## Docs workflow

`scripts/docgen.py` sends the current `git diff HEAD` (+ untracked `.py` files) to local Ollama (`qwen2.5:3b`) and writes an LLM-generated study guide to `docs/day-NN-<slug>.md`. README links each day's doc — keep the link filename in sync with the generated slug.
