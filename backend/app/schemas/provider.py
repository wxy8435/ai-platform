from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class ProviderBase(BaseModel):
    name: str = Field(..., max_length=50)
    display_name: str = Field(..., max_length=100)
    provider_type: str = Field(..., max_length=20)
    api_base: Optional[str] = None
    is_enabled: Optional[bool] = True


class ProviderCreate(ProviderBase):
    api_key: Optional[str] = None
    config: Optional[dict] = None


class ProviderUpdate(BaseModel):
    display_name: Optional[str] = None
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    is_enabled: Optional[bool] = None
    config: Optional[dict] = None


class ProviderResponse(ProviderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]
