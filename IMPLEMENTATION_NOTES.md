# Gemini service implementation notes

- Extracted `analyze_cb_statement` from the monolith Gemini service and the pair/XAU generation prompts from `pair_analysis_service.py`.
- Preserved the monolith's prompt content and model identifier (`gemini-3.5-flash-lite`), adding response validation and explicit treatment of statement text as untrusted source material.
- Removed CB score calculation and `cb_scores` persistence from Gemini; Central Bank owns both.
- Pair/XAU generation is provider-only. Scoring retains pair analysis orchestration, regeneration threshold and `pair_analysis` persistence.
- No database, migration, user-profile lookup, business scoring, scheduler or public ingress is included.
- Production calls are intended to arrive through Dapr service invocation; platform network policy must prevent direct untrusted pod access and public ingress.

Validation in this build: 4 mocked/unit tests pass; Python compile and FastAPI route import checks pass. No live Gemini request, quota/billing test, Docker build, Ruff run or Dapr invocation has been performed. Confirm model access with the deployed Google AI project before rollout.
