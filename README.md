# tbd-gemini-service

Private, stateless Gemini provider adapter for TradedByDesign.

**Owns:** Gemini SDK client lifecycle, prompts, provider calls, response parsing and validation, and AI-provider operational limits.
**Does not own:** `cb_scores`, `pair_analysis`, scoring formulas, journal data, user entitlements or other business persistence.
**Callers:** Central Bank Intelligence for statement interpretation; Scoring for pair and XAU narrative generation.
**Transport:** Dapr service invocation from trusted in-cluster callers. Do not expose `/internal/v1/*` through a public ingress.

## Extraction map

| Monolith source | This repository | Change |
|---|---|---|
| `services/gemini_service.py` `analyze_cb_statement` | `services/gemini_service.py` | Provider prompt and analysis moved here; response is schema-validated |
| `services/gemini_service.py` `update_cb_score` | Central Bank service | Removed: scoring and `cb_scores` persistence belong to Central Bank |
| `services/pair_analysis_service.py` `generate_pair_analysis` | `services/gemini_service.py` | Prompt/provider call moved here; no `pair_analysis` persistence |
| `services/pair_analysis_service.py` `generate_xau_analysis` | `services/gemini_service.py` | Prompt/provider call moved here; no `xau` persistence |
| `pair_analysis_service.py` `save_pair_analysis` / `ensure_pair_analysis` | Scoring service (later batch) | Persistence, regeneration threshold and orchestration remain with Scoring |

## API

- `POST /internal/v1/analyze/central-bank-statement`
- `POST /internal/v1/analyze/pair`
- `POST /internal/v1/analyze/xau`
- `/health/live`, `/health/ready`

No database, migrations, ORM models, user auth middleware or scheduler are included. The service is designed to be reached through Dapr service invocation with the cluster's service-to-service mTLS boundary. It has no public route requirement.

## Configuration

`GEMINI_API_KEY` is required outside development/test. `GEMINI_MODEL` defaults to the model identifier used by the monolith (`gemini-3.5-flash-lite`). The model identifier and account availability must be confirmed against the actual Google AI project before deployment; this extraction does not claim the model is currently enabled for the user's API key.

## Reliability and safety

Provider calls are executed off the async event loop. Central-bank JSON is validated against strict enums, confidence range and theme count before it reaches Central Bank. Source statement text is explicitly treated as untrusted source material in the prompt. Provider errors return 502 to internal callers; no fake or neutral analysis is fabricated.

## Validation status

Tests mock Gemini and validate response structure and prompt field mapping. No live Gemini request, quota test, billing check or deployed Dapr invocation has been performed. The API should have request-level timeouts, per-caller quotas and concurrency limits at the platform/ingress layer before production rollout.
