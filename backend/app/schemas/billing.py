from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class SubscriptionResponse(BaseModel):
    plan: str = Field(default="free")
    status: str = Field(default="inactive")
    is_premium: bool = Field(default=False)
    current_period_end: Optional[datetime] = None


class CheckoutSessionResponse(BaseModel):
    checkout_url: str


class DevActivatePremiumRequest(BaseModel):
    enabled: bool = True
