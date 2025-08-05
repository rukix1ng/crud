# 订单管理系统 (Order Management System)

一个基于React + Python FastAPI的完整订单管理系统，用于学习全栈开发流程。

## 项目结构

```
crud/
├── frontend/          # React前端应用
│   ├── src/           # 源代码
│   ├── public/        # 静态资源
│   └── package.json   # 前端依赖配置
├── backend/           # Python后端API
│   ├── app/           # 应用代码
│   ├── requirements.txt # 后端依赖配置
│   └── main.py        # 应用入口
├── database/          # 数据库相关文件
│   ├── migrations/    # 数据库迁移文件
│   └── seeds/         # 种子数据
└── docs/             # 项目文档
```

## 技术栈

### 前端
- React 18
- TypeScript
- Vite (构建工具)
- Ant Design (UI组件库)
- React Router (路由管理)
- Axios (HTTP客户端)

### 后端
- Python 3.8+
- FastAPI (Web框架)
- SQLAlchemy (ORM)
- Pydantic (数据验证)
- SQLite/PostgreSQL (数据库)

## 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd crud
```

### 2. 启动后端服务
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### 3. 启动前端应用
```bash
cd frontend
npm install
npm run dev
```

### 4. 访问应用
- 前端应用: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 功能特性

- ✅ 用户认证 (登录/注册)
- ✅ 订单管理 (CRUD操作)
- ✅ 产品管理
- ✅ 客户管理
- ✅ 数据统计和报表
- ✅ 响应式设计

## 开发指南

详细的开发指南请参考 `docs/` 目录下的文档。

## 贡献

欢迎提交Issue和Pull Request！

## 许可证

MIT License 