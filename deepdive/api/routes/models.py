"""Model listing API routes."""

from fastapi import APIRouter

from api.schemas import ModelInfo, ModelListResponse
from config import get_settings

router = APIRouter(prefix="/api/models", tags=["models"])

# Registry of supported models
AVAILABLE_MODELS = [
    ModelInfo(
        id="mimo-v2.5-pro",
        name="MiMo v2.5 Pro",
        provider="openai-compatible",
        is_default=True,
    ),
    ModelInfo(
        id="claude-sonnet-4-5",
        name="Claude Sonnet 4.5",
        provider="anthropic",
    ),
    ModelInfo(
        id="gemini-3-pro",
        name="Gemini 3 Pro",
        provider="google",
    ),
    ModelInfo(
        id="gpt-4o",
        name="GPT-4o",
        provider="openai",
    ),
]


@router.get("", response_model=ModelListResponse)
async def list_models():
    """List available LLM models."""
    settings = get_settings()
    return ModelListResponse(
        models=AVAILABLE_MODELS,
        current=settings.llm_model,
    )
