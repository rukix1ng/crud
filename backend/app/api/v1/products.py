"""
产品API路由
处理产品的CRUD操作
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.deps import get_current_active_user
from ...models.user import User
from ...models.product import Product
from ...schemas.product import Product as ProductSchema, ProductCreate, ProductUpdate

router = APIRouter()


@router.get("/", response_model=List[ProductSchema])
def get_products(
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    category: Optional[str] = Query(None, description="产品分类"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取产品列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数
        search: 搜索关键词
        category: 产品分类
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        List[ProductSchema]: 产品列表
    """
    query = db.query(Product)
    
    # 搜索过滤
    if search:
        query = query.filter(
            Product.name.contains(search) | 
            Product.description.contains(search) |
            Product.sku.contains(search)
        )
    
    # 分类过滤
    if category:
        query = query.filter(Product.category == category)
    
    # 只返回活跃产品
    query = query.filter(Product.is_active == True)
    
    # 分页
    products = query.offset(skip).limit(limit).all()
    
    return products


@router.post("/", response_model=ProductSchema)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建新产品
    
    Args:
        product: 产品创建数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        ProductSchema: 创建的产品信息
        
    Raises:
        HTTPException: SKU已存在时抛出
    """
    # 检查SKU是否已存在
    db_product = db.query(Product).filter(Product.sku == product.sku).first()
    if db_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU already exists"
        )
    
    # 创建新产品
    db_product = Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.get("/{product_id}", response_model=ProductSchema)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取单个产品
    
    Args:
        product_id: 产品ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        ProductSchema: 产品信息
        
    Raises:
        HTTPException: 产品不存在时抛出
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return product


@router.put("/{product_id}", response_model=ProductSchema)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新产品
    
    Args:
        product_id: 产品ID
        product_update: 产品更新数据
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        ProductSchema: 更新后的产品信息
        
    Raises:
        HTTPException: 产品不存在或SKU冲突时抛出
    """
    # 获取产品
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # 检查SKU冲突
    if product_update.sku and product_update.sku != db_product.sku:
        existing_product = db.query(Product).filter(Product.sku == product_update.sku).first()
        if existing_product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="SKU already exists"
            )
    
    # 更新产品
    update_data = product_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除产品（软删除）
    
    Args:
        product_id: 产品ID
        db: 数据库会话
        current_user: 当前用户
        
    Returns:
        dict: 删除结果
        
    Raises:
        HTTPException: 产品不存在时抛出
    """
    # 获取产品
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if db_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # 软删除（设置is_active为False）
    db_product.is_active = False
    db.commit()
    
    return {"message": "Product deleted successfully"} 