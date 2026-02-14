from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class APIKeyBase(BaseModel):
    name: Optional[str] = None


class APIKeyCreate(APIKeyBase):
    monthly_limit: Optional[float] = None


class APIKeyResponse(APIKeyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    key_prefix: str
    is_active: bool
    monthly_limit: Optional[Decimal]
    monthly_usage: Decimal
    created_at: datetime
    last_used_at: Optional[datetime]
