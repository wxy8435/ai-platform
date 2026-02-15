from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Optional, List
from datetime import datetime, timedelta
from app.database import get_db
from app.models.usage_log import UsageLog
from app.models.user import User, UserRole
from app.models.api_key import APIKey
from app.schemas.usage import UsageLogResponse, UsageSummary, TokenUsageResponse, UserUsageResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/usage", tags=["用量统计"])


@router.get("/logs", response_model=list[UsageLogResponse])
async def get_usage_logs(
    limit: int = Query(100, le=1000),
    offset: int = 0,
    user_id: Optional[int] = None,
    api_key_id: Optional[int] = None,
    provider_id: Optional[int] = None,
    model_id: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = select(UsageLog).order_by(UsageLog.created_at.desc())
    
    if current_user.role != UserRole.ADMIN:
        query = query.where(UsageLog.user_id == current_user.id)
    elif user_id:
        query = query.where(UsageLog.user_id == user_id)
    
    if api_key_id:
        query = query.where(UsageLog.api_key_id == api_key_id)
    if provider_id:
        query = query.where(UsageLog.provider_id == provider_id)
    if model_id:
        query = query.where(UsageLog.model_id == model_id)
    if start_date:
        query = query.where(UsageLog.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.where(UsageLog.created_at <= datetime.fromisoformat(end_date))
    
    result = await db.execute(query.limit(limit).offset(offset))
    return result.scalars().all()


@router.get("/summary", response_model=UsageSummary)
async def get_usage_summary(
    user_id: Optional[int] = None,
    api_key_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        user_id = current_user.id
    
    query = select(
        func.count(UsageLog.id).label("total_requests"),
        func.sum(UsageLog.total_tokens).label("total_tokens"),
        func.sum(UsageLog.cost).label("total_cost")
    )

    conditions = []
    if user_id:
        conditions.append(UsageLog.user_id == user_id)
    if api_key_id:
        conditions.append(UsageLog.api_key_id == api_key_id)
    if start_date:
        conditions.append(UsageLog.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(UsageLog.created_at <= datetime.fromisoformat(end_date))
    
    if conditions:
        query = query.where(and_(*conditions))

    result = await db.execute(query)
    summary = result.one()

    by_model_query = select(
        UsageLog.model_id,
        func.count(UsageLog.id).label("count"),
        func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
        func.sum(UsageLog.completion_tokens).label("completion_tokens"),
        func.sum(UsageLog.total_tokens).label("tokens"),
        func.sum(UsageLog.cost).label("cost")
    )
    if conditions:
        by_model_query = by_model_query.where(and_(*conditions))
    
    by_model_result = await db.execute(by_model_query.group_by(UsageLog.model_id))

    by_model = {}
    for row in by_model_result:
        by_model[row.model_id] = {
            "count": row.count,
            "prompt_tokens": int(row.prompt_tokens or 0),
            "completion_tokens": int(row.completion_tokens or 0),
            "tokens": int(row.tokens or 0),
            "cost": float(row.cost or 0)
        }

    return UsageSummary(
        total_requests=summary.total_requests or 0,
        total_tokens=int(summary.total_tokens or 0),
        total_cost=summary.total_cost or 0,
        by_model=by_model
    )


@router.get("/tokens", response_model=TokenUsageResponse)
async def get_token_usage(
    group_by: str = Query("day", description="day/model/provider"),
    user_id: Optional[int] = None,
    api_key_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        user_id = current_user.id
    
    conditions = []
    if user_id:
        conditions.append(UsageLog.user_id == user_id)
    if api_key_id:
        conditions.append(UsageLog.api_key_id == api_key_id)
    if start_date:
        conditions.append(UsageLog.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(UsageLog.created_at <= datetime.fromisoformat(end_date))
    
    if group_by == "day":
        query = select(
            func.date(UsageLog.created_at).label("period"),
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost")
        )
        if conditions:
            query = query.where(and_(*conditions))
        query = query.group_by(func.date(UsageLog.created_at)).order_by(func.date(UsageLog.created_at))
        
        result = await db.execute(query)
        by_period = []
        for row in result:
            by_period.append({
                "period": str(row.period),
                "prompt_tokens": int(row.prompt_tokens or 0),
                "completion_tokens": int(row.completion_tokens or 0),
                "total_tokens": int(row.total_tokens or 0),
                "cost": float(row.cost or 0)
            })
        
        total_query = select(
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost")
        )
        if conditions:
            total_query = total_query.where(and_(*conditions))
        
        total_result = await db.execute(total_query)
        totals = total_result.one()
        
        return TokenUsageResponse(
            period=f"{start_date or 'all'} to {end_date or 'all'}",
            total_tokens=int(totals.total_tokens or 0),
            total_cost=float(totals.cost or 0),
            by_period=by_period,
            by_model={}
        )
    
    elif group_by == "model":
        query = select(
            UsageLog.model_id,
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost")
        )
        if conditions:
            query = query.where(and_(*conditions))
        query = query.group_by(UsageLog.model_id)
        
        result = await db.execute(query)
        by_model = {}
        for row in result:
            by_model[row.model_id] = {
                "prompt_tokens": int(row.prompt_tokens or 0),
                "completion_tokens": int(row.completion_tokens or 0),
                "total_tokens": int(row.total_tokens or 0),
                "cost": float(row.cost or 0)
            }
        
        total_query = select(
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("cost")
        )
        if conditions:
            total_query = total_query.where(and_(*conditions))
        
        total_result = await db.execute(total_query)
        totals = total_result.one()
        
        return TokenUsageResponse(
            period=f"{start_date or 'all'} to {end_date or 'all'}",
            total_tokens=int(totals.total_tokens or 0),
            total_cost=float(totals.cost or 0),
            by_period=[],
            by_model=by_model
        )
    
    return TokenUsageResponse(
        period=f"{start_date or 'all'} to {end_date or 'all'}",
        total_tokens=0,
        total_cost=0,
        by_period=[],
        by_model={}
    )


@router.get("/user/{target_user_id}", response_model=UserUsageResponse)
async def get_user_usage(
    target_user_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN and current_user.id != target_user_id:
        raise HTTPException(status_code=403, detail="无权查看其他用户用量")
    
    conditions = [UsageLog.user_id == target_user_id]
    if start_date:
        conditions.append(UsageLog.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(UsageLog.created_at <= datetime.fromisoformat(end_date))
    
    result = await db.execute(
        select(
            func.count(UsageLog.id).label("total_requests"),
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("total_cost")
        ).where(and_(*conditions))
    )
    stats = result.one()
    
    keys_result = await db.execute(
        select(APIKey).where(APIKey.user_id == target_user_id)
    )
    keys = keys_result.scalars().all()
    
    by_apikey = {}
    for key in keys:
        key_result = await db.execute(
            select(
                func.sum(UsageLog.total_tokens).label("tokens"),
                func.sum(UsageLog.cost).label("cost")
            ).where(and_(UsageLog.api_key_id == key.id, *conditions))
        )
        key_stats = key_result.one()
        if key_stats.tokens:
            by_apikey[str(key.id)] = {
                "name": key.name or key.key_prefix,
                "tokens": int(key_stats.tokens),
                "cost": float(key_stats.cost or 0)
            }
    
    return UserUsageResponse(
        user_id=target_user_id,
        total_requests=stats.total_requests or 0,
        prompt_tokens=int(stats.prompt_tokens or 0),
        completion_tokens=int(stats.completion_tokens or 0),
        total_tokens=int(stats.total_tokens or 0),
        total_cost=float(stats.total_cost or 0),
        by_apikey=by_apikey
    )


@router.get("/apikey/{api_key_id}", response_model=UserUsageResponse)
async def get_apikey_usage(
    api_key_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    key_result = await db.execute(select(APIKey).where(APIKey.id == api_key_id))
    key = key_result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(status_code=404, detail="API Key not found")
    
    if current_user.role != UserRole.ADMIN and current_user.id != key.user_id:
        raise HTTPException(status_code=403, detail="无权查看此 API Key 用量")
    
    conditions = [UsageLog.api_key_id == api_key_id]
    if start_date:
        conditions.append(UsageLog.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        conditions.append(UsageLog.created_at <= datetime.fromisoformat(end_date))
    
    result = await db.execute(
        select(
            func.count(UsageLog.id).label("total_requests"),
            func.sum(UsageLog.prompt_tokens).label("prompt_tokens"),
            func.sum(UsageLog.completion_tokens).label("completion_tokens"),
            func.sum(UsageLog.total_tokens).label("total_tokens"),
            func.sum(UsageLog.cost).label("total_cost")
        ).where(and_(*conditions))
    )
    stats = result.one()
    
    return UserUsageResponse(
        user_id=key.user_id,
        total_requests=stats.total_requests or 0,
        prompt_tokens=int(stats.prompt_tokens or 0),
        completion_tokens=int(stats.completion_tokens or 0),
        total_tokens=int(stats.total_tokens or 0),
        total_cost=float(stats.total_cost or 0),
        by_apikey={}
    )
