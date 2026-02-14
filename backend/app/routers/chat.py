from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.schemas.chat import ChatCompletionRequest, ChatCompletionResponse
from app.services.llm_gateway import llm_gateway

router = APIRouter(prefix="/v1/chat", tags=["对话"])


@router.post("/completions", response_model=ChatCompletionResponse)
async def chat_completions(
    request: ChatCompletionRequest,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(LLMModel).where(LLMModel.model_id == request.model)
    )
    model = result.scalar_one_or_none()

    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    if not model.is_enabled:
        raise HTTPException(status_code=400, detail="Model is disabled")

    result = await db.execute(
        select(Provider).where(Provider.id == model.provider_id)
    )
    provider = result.scalar_one_or_none()

    if not provider or not provider.is_enabled:
        raise HTTPException(status_code=400, detail="Provider is disabled")

    messages = [{"role": m.role, "content": m.content} for m in request.messages]

    try:
        response = await llm_gateway.chat(
            provider_type=provider.provider_type,
            model=request.model,
            messages=messages,
            temperature=request.temperature,
            top_p=request.top_p,
            max_tokens=request.max_tokens,
            stop=request.stop,
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM request failed: {str(e)}")
