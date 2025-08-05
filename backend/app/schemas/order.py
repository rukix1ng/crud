"""
订单相关的Pydantic模式
用于API数据验证和序列化
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from ..models.order import OrderStatus


class OrderItemBase(BaseModel):
    """订单项基础模式"""
    product_id: int
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)


class OrderItemCreate(OrderItemBase):
    """创建订单项模式"""
    pass


class OrderItem(OrderItemBase):
    """订单项响应模式"""
    id: int
    order_id: int
    product_name: str
    product_sku: str
    total_price: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderBase(BaseModel):
    """订单基础模式"""
    customer_id: int
    status: OrderStatus = OrderStatus.PENDING
    subtotal: float = Field(0.0, ge=0)
    tax_amount: float = Field(0.0, ge=0)
    shipping_amount: float = Field(0.0, ge=0)
    total_amount: float = Field(0.0, ge=0)
    notes: Optional[str] = None
    shipping_address: Optional[str] = None
    billing_address: Optional[str] = None
    expected_delivery_date: Optional[datetime] = None


class OrderCreate(OrderBase):
    """创建订单模式"""
    order_items: List[OrderItemCreate]


class OrderUpdate(BaseModel):
    """更新订单模式"""
    customer_id: Optional[int] = None
    status: Optional[OrderStatus] = None
    subtotal: Optional[float] = Field(None, ge=0)
    tax_amount: Optional[float] = Field(None, ge=0)
    shipping_amount: Optional[float] = Field(None, ge=0)
    total_amount: Optional[float] = Field(None, ge=0)
    notes: Optional[str] = None
    shipping_address: Optional[str] = None
    billing_address: Optional[str] = None
    expected_delivery_date: Optional[datetime] = None
    actual_delivery_date: Optional[datetime] = None


class Order(OrderBase):
    """订单响应模式"""
    id: int
    order_number: str
    order_date: datetime
    actual_delivery_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    order_items: List[OrderItem] = []
    
    class Config:
        from_attributes = True


class OrderWithCustomer(Order):
    """包含客户信息的订单响应模式"""
    customer_name: str
    customer_email: str


class OrderInDB(Order):
    """数据库中的订单模式"""
    pass 