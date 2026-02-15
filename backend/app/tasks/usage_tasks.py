from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import async_session_maker
from app.models.usage_log import UsageLog
from app.models.api_key import APIKey
import logging

logger = logging.getLogger(__name__)


async def sync_monthly_usage():
    """每月同步 API Key 的使用量"""
    async with async_session_maker() as session:
        try:
            result = await session.execute(
                select(
                    UsageLog.api_key_id,
                    func.sum(UsageLog.cost).label("monthly_usage")
                )
                .where(func.strftime('%Y-%m', UsageLog.created_at) == func.strftime('%Y-%m', 'now'))
                .group_by(UsageLog.api_key_id)
            )
            
            for row in result:
                key_result = await session.execute(
                    select(APIKey).where(APIKey.id == row.api_key_id)
                )
                key = key_result.scalar_one_or_none()
                if key:
                    key.monthly_usage = row.monthly_usage or 0
            
            await session.commit()
            logger.info("Monthly usage sync completed")
        except Exception as e:
            logger.error(f"Monthly usage sync failed: {e}")


async def cleanup_old_logs(days: int = 90):
    """清理超过指定天数的日志"""
    async with async_session_maker() as session:
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            result = await session.execute(
                select(UsageLog).where(UsageLog.created_at < cutoff_date)
            )
            logs = result.scalars().all()
            
            for log in logs:
                await session.delete(log)
            
            await session.commit()
            logger.info(f"Cleaned up {len(logs)} old usage logs")
        except Exception as e:
            logger.error(f"Cleanup old logs failed: {e}")


async def generate_daily_report():
    """生成每日用量报告"""
    async with async_session_maker() as session:
        try:
            today = datetime.utcnow().date()
            result = await session.execute(
                select(
                    func.count(UsageLog.id).label("requests"),
                    func.sum(UsageLog.total_tokens).label("tokens"),
                    func.sum(UsageLog.cost).label("cost")
                ).where(func.date(UsageLog.created_at) == today)
            )
            
            stats = result.one()
            logger.info(f"Daily report - Requests: {stats.requests}, Tokens: {stats.tokens}, Cost: {stats.cost}")
            return stats
        except Exception as e:
            logger.error(f"Generate daily report failed: {e}")
