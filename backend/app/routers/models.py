from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models.llm_model import LLMModel
from app.models.provider import Provider
from app.schemas.llm_model import LLMModelCreate, LLMModelUpdate, LLMModelResponse

router = APIRouter(prefix="/models", tags=["Model 管理"])


@router.get("/provider/{provider_id}", response_model=List[LLMModelResponse])
async def list_models_by_provider(provider_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMModel).where(LLMModel.provider_id == provider_id))
    return result.scalars().all()


@router.get("/{model_id}", response_model=LLMModelResponse)
async def get_model(model_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMModel).where(LLMModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@router.post("/provider/{provider_id}", response_model=LLMModelResponse)
async def create_model(provider_id: int, model_data: LLMModelCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Provider not found")

    model = LLMModel(
        provider_id=provider_id,
        model_id=model_data.model_id,
        model_name=model_data.model_name,
        is_enabled=model_data.is_enabled,
        input_price=model_data.input_price,
        output_price=model_data.output_price,
        context_window=model_data.context_window,
    )
    db.add(model)
    await db.commit()
    await db.refresh(model)
    return model


@router.put("/{model_id}", response_model=LLMModelResponse)
async def update_model(model_id: int, model_data: LLMModelUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMModel).where(LLMModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    update_data = model_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(model, key, value)

    await db.commit()
    await db.refresh(model)
    return model


@router.delete("/{model_id}")
async def delete_model(model_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMModel).where(LLMModel.id == model_id))
    model = result.scalar_one_or_none()
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")

    await db.delete(model)
    await db.commit()
