from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.sql import extract
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.models.usage_log import UsageLog
from app.schemas.usage import UsageLogResponse, UsageSummary
from app.config import get_settings
from app.database import Base
from sqlalchemy import create_sync_engine

router = APIRouter(prefix="/usage", tags=["用量统计"])
settings = get_settings()


@router.get("/logs", response_model=list[UsageLogResponse])
async def get_usage_logs(
    limit: int = Query(100, le=1000),
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(UsageLog)
        .order_by(UsageLog.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/summary", response_model=UsageSummary)
async def get_usage_summary(
    user_id: Optional[int] = None,
    api_key_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(
        func.count(UsageLog.id).label("total_requests"),
        func.sum(UsageLog.total_tokens).label("total_tokens"),
        func.sum(UsageLog.cost).label("total_cost")
    )

    if user_id:
        query = query.where(UsageLog.user_id == user_id)
    if api_key_id:
        query = query.where(UsageLog.api_key_id == api_key_id)

    result = await db.execute(query)
    summary = result.one()

    by_model_query = select(
        UsageLog.model_id,
        func.count(UsageLog.id).label("count"),
        func.sum(UsageLog.total_tokens).label("tokens"),
        func.sum(UsageLog.cost).label("cost")
    )
    if user_id:
        by_model_query = by_model_query.where(UsageLog.user_id == user_id)
    if api_key_id:
        by_model_query = by_model_query.where(UsageLog.api_key_id == api_key_id)

    by_model_result = await db.execute(
        by_model_query.group_by(UsageLog.model_id)
    )

    by_model = {}
    for row in by_model_result:
        by_model[row.model_id] = {
            "count": row.count,
            "tokens": int(row.tokens or 0),
            "cost": float(row.cost or 0)
        }

    return UsageSummary(
        total_requests=summary.total_requests or 0,
        total_tokens=int(summary.total_tokens or 0),
        total_cost=summary.total_cost or 0,
        by_model=by_model
    )
