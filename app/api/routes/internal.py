from fastapi import APIRouter, Depends, HTTPException

from app.api.schemas.gemini_request import CentralBankStatementRequest, PairAnalysisRequest, XauAnalysisRequest
from app.core.config import Settings, get_settings
from app.services.gemini_service import analyze_cb_statement, generate_pair_analysis, generate_xau_analysis

router = APIRouter(prefix="/internal/v1", tags=["Internal AI analysis"])


@router.post("/analyze/central-bank-statement")
async def analyze_statement(payload: CentralBankStatementRequest, settings: Settings = Depends(get_settings)):
    try:
        return await analyze_cb_statement(settings, payload.currency, payload.statement_text, payload.current_rate, payload.rate_decision)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, "Gemini statement analysis failed") from exc


@router.post("/analyze/pair")
async def analyze_pair(payload: PairAnalysisRequest, settings: Settings = Depends(get_settings)):
    try:
        return {"analysis": await generate_pair_analysis(settings, payload.pair_data, payload.base_data, payload.quote_data)}
    except Exception as exc:
        raise HTTPException(502, "Gemini pair analysis failed") from exc


@router.post("/analyze/xau")
async def analyze_xau(payload: XauAnalysisRequest, settings: Settings = Depends(get_settings)):
    try:
        return {"analysis": await generate_xau_analysis(settings, payload.pair_data, payload.xau_data, payload.usd_data)}
    except Exception as exc:
        raise HTTPException(502, "Gemini XAU analysis failed") from exc
