"""
产品数据模型
定义产品表的结构
"""
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime
from sqlalchemy.sql import func
from ..core.database import Base


class Product(Base):
    """产品模型"""
    __tablename__ = "products"
    
    # 主键
    id = Column(Integer, primary_key=True, index=True)
    
    # 产品基本信息
    name = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    sku = Column(String(50), unique=True, index=True, nullable=False)  # 库存单位
    category = Column(String(100), nullable=True)
    
    # 价格信息
    price = Column(Float, nullable=False)
    cost_price = Column(Float, nullable=True)  # 成本价
    
    # 库存信息
    stock_quantity = Column(Integer, default=0)
    min_stock_level = Column(Integer, default=0)  # 最低库存水平
    
    # 产品状态
    is_active = Column(Boolean, default=True)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', sku='{self.sku}')>" 