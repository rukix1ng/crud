"""
客户API路由
处理客户的CRUD操作
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.deps import get_current_active_user
from ...models.user import User
from ...models.customer import Customer
from ...schemas.customer import Customer as CustomerSchema, CustomerCreate, CustomerUpdate

router = APIRouter()


@router.get("/", response_model=List[CustomerSchema])
def get_customers(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    customer_type: Optional[str] = Query(None, description="客户类型"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取客户列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数
        search: 搜索关键词
        customer_type: 客户类型
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        List[CustomerSchema]: 客户列表
    """
    query = db.query(Customer)
    
    # 搜索过滤
    if search:
        query = query.filter(
            Customer.name.contains(search) | 
            Customer.email.contains(search) |
            Customer.phone.contains(search)
        )
    
    # 客户类型过滤
    if customer_type:
        query = query.filter(Customer.customer_type == customer_type)
    
    # 只返回活跃客户
    query = query.filter(Customer.is_active == True)
    
    # 分页
    customers = query.offset(skip).limit(limit).all()
    
    return customers


@router.post("/", response_model=CustomerSchema)
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建新客户
    
    Args:
        customer: 客户创建数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        CustomerSchema: 创建的客户信息
        
    Raises:
        HTTPException: 邮箱已存在时抛出
    """
    # 检查邮箱是否已存在
    db_customer = db.query(Customer).filter(Customer.email == customer.email).first()
    if db_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )
    
    # 创建新客户
    db_customer = Customer(**customer.dict())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    return db_customer


@router.get("/{customer_id}", response_model=CustomerSchema)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取单个客户
    
    Args:
        customer_id: 客户ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        CustomerSchema: 客户信息
        
    Raises:
        HTTPException: 客户不存在时抛出
    """
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    return customer


@router.put("/{customer_id}", response_model=CustomerSchema)
def update_customer(
    customer_id: int,
    customer_update: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新客户
    
    Args:
        customer_id: 客户ID
        customer_update: 客户更新数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        CustomerSchema: 更新后的客户信息
        
    Raises:
        HTTPException: 客户不存在或邮箱冲突时抛出
    """
    # 获取客户
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # 检查邮箱冲突
    if customer_update.email and customer_update.email != db_customer.email:
        existing_customer = db.query(Customer).filter(Customer.email == customer_update.email).first()
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists"
            )
    
    # 更新客户
    update_data = customer_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    
    db.commit()
    db.refresh(db_customer)
    
    return db_customer


@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除客户（软删除）
    
    Args:
        customer_id: 客户ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        dict: 删除结果
        
    Raises:
        HTTPException: 客户不存在时抛出
    """
    # 获取客户
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if db_customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # 软删除（设置is_active为False）
    db_customer.is_active = False
    db.commit()
    
    return {"message": "Customer deleted successfully"} 