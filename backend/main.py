"""
FastAPI主应用
配置应用、中间件、路由等
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import create_tables
from app.api.auth.auth import router as auth_router
from app.api.v1 import products_router, customers_router, orders_router

# 创建FastAPI应用实例
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="订单管理系统API",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth_router, prefix="/auth", tags=["认证"])

# API v1路由
app.include_router(
    products_router,
    prefix=f"{settings.api_v1_prefix}/products",
    tags=["产品管理"]
)

app.include_router(
    customers_router,
    prefix=f"{settings.api_v1_prefix}/customers",
    tags=["客户管理"]
)

app.include_router(
    orders_router,
    prefix=f"{settings.api_v1_prefix}/orders",
    tags=["订单管理"]
)


@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print("🚀 启动订单管理系统...")
    # 创建数据库表
    create_tables()
    print("✅ 数据库表创建完成")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    print("🛑 关闭订单管理系统...")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用订单管理系统API",
        "version": settings.app_version,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "message": "系统运行正常"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 