from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models.api_key import APIKey, generate_api_key
from app.schemas.api_key import APIKeyCreate, APIKeyResponse
from app.core.security import get_password_hash

router = APIRouter(prefix="/keys", tags=["API Key 管理"])


@router.get("", response_model=List[APIKeyResponse])
async def list_keys(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(APIKey))
    return result.scalars().all()


@router.post("", response_model=APIKeyResponse)
async def create_key(key_data: APIKeyCreate, user_id: int = 1, db: AsyncSession = Depends(get_db)):
    api_key = generate_api_key()
    key = APIKey(
        user_id=user_id,
        key_hash=get_password_hash(api_key),
        key_prefix=api_key[:20],
        name=key_data.name,
        monthly_limit=key_data.monthly_limit,
    )
    db.add(key)
    await db.commit()
    await db.refresh(key)
    return key


@router.delete("/{key_id}")
async def delete_key(key_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(APIKey).where(APIKey.id == key_id))
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=404, detail="API Key not found")

    await db.delete(key)
    await db.commit()
