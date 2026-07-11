# pyrefly: ignore [missing-import]
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
import datetime

# MenuItem schemas
class MenuItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: str
    price: float
    is_vegetarian: bool = False
    is_non_vegetarian: bool = False
    is_spicy: bool = False
    is_available: bool = True

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemResponse(MenuItemBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# OrderItem schemas
class OrderItemBase(BaseModel):
    menu_item_id: int
    quantity: int

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(BaseModel):
    id: int
    menu_item_id: int
    quantity: int
    price_at_order: float
    menu_item: MenuItemResponse

    model_config = ConfigDict(from_attributes=True)

# Order schemas
class OrderCreate(BaseModel):
    items: List[OrderItemCreate]

class OrderResponse(BaseModel):
    id: int
    status: str
    total_price: float
    created_at: datetime.datetime
    items: List[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)

class OrderStatusUpdate(BaseModel):
    status: str # Placed, Confirmed, Preparing, Ready, Picked Up

# Dashboard schemas
class PopularItem(BaseModel):
    id: int
    name: str
    order_count: int

class OrderStatusCount(BaseModel):
    status: str
    count: int

class DashboardResponse(BaseModel):
    total_revenue_today: float
    popular_items: List[PopularItem]
    orders_by_status: List[OrderStatusCount]
