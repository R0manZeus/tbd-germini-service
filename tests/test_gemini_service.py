import json

import pytest

from app.core.config import Settings
from app.services import gemini_service


@pytest.mark.asyncio
async def test_central_bank_analysis_validates_provider_json(monkeypatch):
    async def fake_generate(settings, prompt):
        assert "Federal Reserve (Fed)" in prompt
        return json.dumps({
            "tone": "HAWKISH", "rate_direction": "HIKING", "forward_guidance": "TIGHTENING",
            "confidence_score": 88, "key_themes": ["inflation", "labour", "rates"],
            "summary": "The Fed maintains a hawkish stance. Policy remains restrictive.",
        })

    monkeypatch.setattr(gemini_service, "_generate", fake_generate)
    result = await gemini_service.analyze_cb_statement(
        Settings(app_env="test", gemini_api_key="test"), "USD", "A sufficiently long central bank statement.", 5.5, "hold"
    )
    assert result["tone"] == "hawkish"
    assert result["confidence_score"] == 88


@pytest.mark.asyncio
async def test_pair_prompt_uses_original_pair_fields(monkeypatch):
    captured = {}

    async def fake_generate(settings, prompt):
        captured["prompt"] = prompt
        return "Long EUR/USD."

    monkeypatch.setattr(gemini_service, "_generate", fake_generate)
    await gemini_service.generate_pair_analysis(
        Settings(app_env="test", gemini_api_key="test"),
        {"pair": "EUR/USD", "bias": "Long", "conviction_label": "High", "conviction_score": 80,
         "score_divergence": 20, "base_currency": "EUR", "quote_currency": "USD"},
        {"overall_score": 70, "cb_score": 75, "macro_score": 65, "cot_score": 60,
         "current_rate": 4.0, "tone": "hawkish", "guidance": "tightening", "cpi": 2.0,
         "gdp_growth": 1.5, "unemployment": 4.0, "cb_source_date": "2026-12-01", "macro_source_date": "2026-11-15"},
        {"overall_score": 50, "cb_score": 50, "macro_score": 50, "cot_score": 50,
         "current_rate": 3.0, "tone": "neutral", "guidance": "neutral", "cpi": 2.5,
         "gdp_growth": 1.0, "unemployment": 4.5, "cb_source_date": "2026-12-02", "macro_source_date": "2026-11-16"},
    )
    assert "Overall score: 70 (CB: 75, Macro: 65, COT: 60)" in captured["prompt"]
    assert "Overall score: 50 (CB: 50, Macro: 50, COT: 50)" in captured["prompt"]
    assert "CB data as of 2026-12-01" in captured["prompt"]


def test_invalid_central_bank_analysis_is_rejected():
    with pytest.raises(Exception):
        gemini_service.CentralBankAnalysis.model_validate({
            "tone": "positive", "rate_direction": "hiking", "forward_guidance": "tightening",
            "confidence_score": 101, "key_themes": ["one"], "summary": "bad",
        })


def test_production_settings_require_gemini_key():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(app_env="production", gemini_api_key="")
