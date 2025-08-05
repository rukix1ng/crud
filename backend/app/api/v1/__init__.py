"""
API v1版本
包含所有v1版本的API路由
"""
from .products import router as products_router
from .customers import router as customers_router
from .orders import router as orders_router

# 导出所有路由
__all__ = [
    "products_router",
    "customers_router", 
    "orders_router"
]


