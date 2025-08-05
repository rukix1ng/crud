"""
数据模型包
导入所有数据模型以确保它们被正确注册
"""
from .user import User
from .product import Product
from .customer import Customer
from .order import Order, OrderItem, OrderStatus

# 导出所有模型
__all__ = [
    "User",
    "Product", 
    "Customer",
    "Order",
    "OrderItem",
    "OrderStatus"
]


