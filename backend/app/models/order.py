"""
订单数据模型
定义订单主表和订单项表的结构
"""
from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from ..core.database import Base


class OrderStatus(str, enum.Enum):
    """订单状态枚举"""
    PENDING = "pending"      # 待处理
    CONFIRMED = "confirmed"  # 已确认
    PROCESSING = "processing"  # 处理中
    SHIPPED = "shipped"      # 已发货
    DELIVERED = "delivered"  # 已送达
    CANCELLED = "cancelled"  # 已取消
    REFUNDED = "refunded"    # 已退款


class Order(Base):
    """订单主表模型"""
    __tablename__ = "orders"
    
    # 主键
    id = Column(Integer, primary_key=True, index=True)
    
    # 订单基本信息
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # 订单状态
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False)
    
    # 价格信息
    subtotal = Column(Float, nullable=False, default=0.0)  # 小计
    tax_amount = Column(Float, nullable=False, default=0.0)  # 税额
    shipping_amount = Column(Float, nullable=False, default=0.0)  # 运费
    total_amount = Column(Float, nullable=False, default=0.0)  # 总金额
    
    # 订单信息
    notes = Column(Text, nullable=True)
    shipping_address = Column(Text, nullable=True)
    billing_address = Column(Text, nullable=True)
    
    # 时间信息
    order_date = Column(DateTime(timezone=True), server_default=func.now())
    expected_delivery_date = Column(DateTime(timezone=True), nullable=True)
    actual_delivery_date = Column(DateTime(timezone=True), nullable=True)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Order(id={self.id}, order_number='{self.order_number}', status='{self.status}')>"


class OrderItem(Base):
    """订单项模型"""
    __tablename__ = "order_items"
    
    # 主键
    id = Column(Integer, primary_key=True, index=True)
    
    # 外键关联
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    # 商品信息
    product_name = Column(String(200), nullable=False)  # 冗余存储，避免产品删除后丢失信息
    product_sku = Column(String(50), nullable=False)
    
    # 数量和价格
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False)  # 下单时的单价
    total_price = Column(Float, nullable=False)  # 该项总价
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关系
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product")
    
    def __repr__(self):
        return f"<OrderItem(id={self.id}, product_name='{self.product_name}', quantity={self.quantity})>" 