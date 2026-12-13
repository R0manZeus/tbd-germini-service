"""Stateless Gemini provider adapter. Keep this service private behind Dapr service invocation."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api.routes import internal
from app.core.config import get_settings
from app.core.logging_config import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.settings = settings
    yield


app = FastAPI(
    title="TradedByDesign Gemini Provider Service", version="1.0.0",
    description="Private, stateless Gemini generation and response validation. No business-data persistence.",
    lifespan=lifespan,
)
app.include_router(internal.router)


@app.get("/health/live", include_in_schema=False)
async def live():
    return {"status": "alive", "service": "gemini"}


@app.get("/health/ready", include_in_schema=False)
async def ready():
    settings = get_settings()
    if settings.app_env in {"staging", "production"} and not settings.gemini_api_key:
        return JSONResponse({"status": "Gemini API key unavailable"}, status_code=503)
    return {"status": "ready", "service": "gemini"}
