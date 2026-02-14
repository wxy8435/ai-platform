from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class UsageLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    api_key_id: int
    user_id: int
    provider_id: int
    model_id: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: Optional[int]
    cost: Decimal
    status: str
    error_message: Optional[str]
    created_at: datetime


class UsageSummary(BaseModel):
    total_requests: int
    total_tokens: int
    total_cost: Decimal
    by_model: dict
