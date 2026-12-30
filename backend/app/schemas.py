from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# -------------------------
# Client schemas
# -------------------------

class ClientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    industry: str = Field(min_length=2, max_length=100)


class ClientResponse(BaseModel):
    id: int
    name: str
    industry: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Campaign schemas
# -------------------------

class CampaignCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    channel: Literal["search", "youtube", "display"]
    budget: float = Field(gt=0)
    client_id: int = Field(gt=0)


class CampaignResponse(BaseModel):
    id: int
    name: str
    channel: str
    budget: float
    status: str
    client_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# Ad event schemas
# -------------------------

class AdEventCreate(BaseModel):
    event_id: str = Field(min_length=1, max_length=100)
    event_type: Literal["impression", "click", "conversion"]
    user_id: str | None = Field(default=None, max_length=100)
    campaign_id: int = Field(gt=0)
    conversion_value: float = Field(default=0.0, ge=0)


class AdEventResponse(BaseModel):
    id: int
    event_id: str
    event_type: str
    user_id: str | None
    campaign_id: int
    conversion_value: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)