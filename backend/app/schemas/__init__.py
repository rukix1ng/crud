"""
Pydantic模式包
导入所有数据验证模式
"""
from .user import User, UserCreate, UserUpdate, UserLogin, Token, TokenData
from .product import Product, ProductCreate, ProductUpdate
from .customer import Customer, CustomerCreate, CustomerUpdate
from .order import Order, OrderCreate, OrderUpdate, OrderItem, OrderItemCreate

# 导出所有模式
__all__ = [
    # 用户相关
    "User", "UserCreate", "UserUpdate", "UserLogin", "Token", "TokenData",
    # 产品相关
    "Product", "ProductCreate", "ProductUpdate",
    # 客户相关
    "Customer", "CustomerCreate", "CustomerUpdate",
    # 订单相关
    "Order", "OrderCreate", "OrderUpdate", "OrderItem", "OrderItemCreate"
]


