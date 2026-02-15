from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import json
from app.database import get_db
from app.models.provider import Provider
from app.models.user import User, UserRole
from app.schemas.provider import ProviderCreate, ProviderUpdate, ProviderResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/providers", tags=["Provider 管理"])


@router.get("", response_model=List[ProviderResponse])
async def list_providers(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Provider))
    return result.scalars().all()


@router.get("/{provider_id}", response_model=ProviderResponse)
async def get_provider(
    provider_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    provider = result.scalar_one_or_none()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@router.post("", response_model=ProviderResponse, status_code=status.HTTP_201_CREATED)
async def create_provider(
    provider_data: ProviderCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Provider).where(Provider.name == provider_data.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Provider name already exists")

    provider = Provider(
        user_id=current_user.id,
        name=provider_data.name,
        display_name=provider_data.display_name,
        provider_type=provider_data.provider_type,
        api_base=provider_data.api_base,
        api_key=provider_data.api_key,
        is_enabled=provider_data.is_enabled,
        config_json=json.dumps(provider_data.config) if provider_data.config else None,
    )
    db.add(provider)
    await db.commit()
    await db.refresh(provider)
    return provider


@router.put("/{provider_id}", response_model=ProviderResponse)
async def update_provider(
    provider_id: int, 
    provider_data: ProviderUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    provider = result.scalar_one_or_none()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    is_owner = provider.user_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN
    
    if not is_owner and not is_admin:
        raise HTTPException(status_code=403, detail="只能修改自己的Provider")

    update_data = provider_data.model_dump(exclude_unset=True)
    if "config" in update_data and update_data["config"]:
        update_data["config_json"] = json.dumps(update_data.pop("config"))

    for key, value in update_data.items():
        setattr(provider, key, value)

    await db.commit()
    await db.refresh(provider)
    return provider


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_provider(
    provider_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    provider = result.scalar_one_or_none()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    is_owner = provider.user_id == current_user.id
    is_admin = current_user.role == UserRole.ADMIN
    
    if not is_owner and not is_admin:
        raise HTTPException(status_code=403, detail="只能删除自己的Provider")

    await db.delete(provider)
    await db.commit()
