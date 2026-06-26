from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class OrderStatus(str, Enum):
    new = "new"
    processing = "processing"
    shipped = "shipped"
    cancelled = "cancelled"


class OrderCreate(BaseModel):
    customer: str = Field(..., min_length=1, max_length=120, examples=["Jan Kowalski"])
    product: str = Field(..., min_length=1, max_length=120, examples=["Laptop"])
    quantity: int = Field(..., gt=0, examples=[3])
    status: OrderStatus = Field(default=OrderStatus.new)


class OrderResponse(BaseModel):
    id: int
    customer: str
    product: str
    quantity: int
    status: OrderStatus

    model_config = ConfigDict(from_attributes=True)
