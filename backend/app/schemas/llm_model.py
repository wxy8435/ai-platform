from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class LLMModelBase(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    model_id: str = Field(..., max_length=50)
    model_name: str = Field(..., max_length=100)
    is_enabled: Optional[bool] = True


class LLMModelCreate(LLMModelBase):
    provider_id: Optional[int] = None
    input_price: Optional[float] = None
    output_price: Optional[float] = None
    context_window: Optional[int] = None


class LLMModelUpdate(BaseModel):
    model_name: Optional[str] = None
    is_enabled: Optional[bool] = None
    input_price: Optional[float] = None
    output_price: Optional[float] = None
    context_window: Optional[int] = None


class LLMModelResponse(LLMModelBase):
    id: int
    provider_id: int
    input_price: Optional[Decimal]
    output_price: Optional[Decimal]
    context_window: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]
