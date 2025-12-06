from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class CartItem(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price: float

class CheckoutRequest(BaseModel):
    items: List[CartItem]
    discount_code: Optional[str] = None

class DiscountCode(BaseModel):
    code: str
    order_number: int
    used: bool = False
    created_at: datetime = None

class Order(BaseModel):
    order_id: str
    order_number: int
    items: List[CartItem]
    subtotal: float
    discount_code: Optional[str]
    discount_amount: float
    total: float
    created_at: datetime

class Stats(BaseModel):
    total_items_purchased: int
    total_purchase_amount: float
    discount_codes: List[dict]
    total_discount_amount: float