"""
订单API路由
处理订单的CRUD操作
"""
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.deps import get_current_active_user
from ...models.user import User
from ...models.order import Order, OrderItem, OrderStatus
from ...models.product import Product
from ...models.customer import Customer
from ...schemas.order import Order as OrderSchema, OrderCreate, OrderUpdate, OrderItem as OrderItemSchema

router = APIRouter()


def generate_order_number() -> str:
    """生成订单号"""
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


def calculate_order_totals(order_items: List[OrderItem]) -> tuple:
    """计算订单总额"""
    subtotal = sum(item.total_price for item in order_items)
    tax_amount = subtotal * 0.1  # 10%税率
    shipping_amount = 0.0  # 免费配送
    total_amount = subtotal + tax_amount + shipping_amount
    return subtotal, tax_amount, shipping_amount, total_amount


@router.get("/", response_model=List[OrderSchema])
def get_orders(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    status_filter: Optional[OrderStatus] = Query(None, description="订单状态过滤"),
    customer_id: Optional[int] = Query(None, description="客户ID过滤"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取订单列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数
        status_filter: 订单状态过滤
        customer_id: 客户ID过滤
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        List[OrderSchema]: 订单列表
    """
    query = db.query(Order)
    
    # 状态过滤
    if status_filter:
        query = query.filter(Order.status == status_filter)
    
    # 客户过滤
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    
    # 按创建时间倒序排列
    query = query.order_by(Order.created_at.desc())
    
    # 分页
    orders = query.offset(skip).limit(limit).all()
    
    return orders


@router.post("/", response_model=OrderSchema)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建新订单
    
    Args:
        order_data: 订单创建数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        OrderSchema: 创建的订单信息
        
    Raises:
        HTTPException: 客户不存在或产品不存在时抛出
    """
    # 验证客户是否存在
    customer = db.query(Customer).filter(Customer.id == order_data.customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # 创建订单
    order_number = generate_order_number()
    db_order = Order(
        order_number=order_number,
        customer_id=order_data.customer_id,
        status=order_data.status,
        notes=order_data.notes,
        shipping_address=order_data.shipping_address,
        billing_address=order_data.billing_address,
        expected_delivery_date=order_data.expected_delivery_date
    )
    
    db.add(db_order)
    db.flush()  # 获取订单ID
    
    # 创建订单项
    order_items = []
    for item_data in order_data.order_items:
        # 验证产品是否存在
        product = db.query(Product).filter(Product.id == item_data.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with id {item_data.product_id} not found"
            )
        
        # 检查库存
        if product.stock_quantity < item_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for product {product.name}"
            )
        
        # 创建订单项
        total_price = item_data.unit_price * item_data.quantity
        order_item = OrderItem(
            order_id=db_order.id,
            product_id=item_data.product_id,
            product_name=product.name,
            product_sku=product.sku,
            quantity=item_data.quantity,
            unit_price=item_data.unit_price,
            total_price=total_price
        )
        
        db.add(order_item)
        order_items.append(order_item)
        
        # 更新库存
        product.stock_quantity -= item_data.quantity
    
    # 计算订单总额
    subtotal, tax_amount, shipping_amount, total_amount = calculate_order_totals(order_items)
    
    # 更新订单金额
    db_order.subtotal = subtotal
    db_order.tax_amount = tax_amount
    db_order.shipping_amount = shipping_amount
    db_order.total_amount = total_amount
    
    db.commit()
    db.refresh(db_order)
    
    return db_order


@router.get("/{order_id}", response_model=OrderSchema)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取单个订单
    
    Args:
        order_id: 订单ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        OrderSchema: 订单信息
        
    Raises:
        HTTPException: 订单不存在时抛出
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order


@router.put("/{order_id}", response_model=OrderSchema)
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新订单
    
    Args:
        order_id: 订单ID
        order_update: 订单更新数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        OrderSchema: 更新后的订单信息
        
    Raises:
        HTTPException: 订单不存在时抛出
    """
    # 获取订单
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if db_order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # 更新订单
    update_data = order_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_order, field, value)
    
    db.commit()
    db.refresh(db_order)
    
    return db_order


@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除订单
    
    Args:
        order_id: 订单ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        dict: 删除结果
        
    Raises:
        HTTPException: 订单不存在时抛出
    """
    # 获取订单
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if db_order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # 检查订单状态
    if db_order.status not in [OrderStatus.PENDING, OrderStatus.CANCELLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete order that is not pending or cancelled"
        )
    
    # 恢复库存
    for order_item in db_order.order_items:
        product = db.query(Product).filter(Product.id == order_item.product_id).first()
        if product:
            product.stock_quantity += order_item.quantity
    
    # 删除订单
    db.delete(db_order)
    db.commit()
    
    return {"message": "Order deleted successfully"}


@router.get("/{order_id}/items", response_model=List[OrderItemSchema])
def get_order_items(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取订单项列表
    
    Args:
        order_id: 订单ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        List[OrderItemSchema]: 订单项列表
        
    Raises:
        HTTPException: 订单不存在时抛出
    """
    # 验证订单是否存在
    order = db.query(Order).filter(Order.id == order_id).first()
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    return order.order_items 