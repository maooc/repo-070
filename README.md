# BE-001 多租户轻量 CRM API

一个基于 FastAPI + SQLAlchemy 2.x + SQLite 的多租户轻量级 CRM 后端服务。

## 技术栈

- **Python 3.x**
- **FastAPI** - Web 框架
- **SQLAlchemy 2.x** - ORM
- **SQLite** - 数据库
- **Pydantic** - 请求/响应模型
- **Alembic** - 数据库迁移
- **pytest** - 测试框架

## 核心功能

### 数据模型

1. **Tenant (租户)** - 多租户隔离的基础
2. **User (用户)** - 系统用户，归属于租户
3. **Customer (客户)** - 客户信息，支持状态管理
4. **Contact (联系人)** - 客户下的联系人
5. **Activity (跟进记录)** - 跟进记录，支持电话、邮件、会议、备注四种类型

### 租户隔离

- 使用 `X-Tenant-Id` 请求头进行租户识别
- 所有业务数据都带有 `tenant_id` 字段
- 查询时自动过滤当前租户数据

### API 接口

#### 客户管理

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/customers/ | 创建客户 |
| GET | /api/customers/ | 客户列表（支持搜索、筛选、分页） |
| GET | /api/customers/{id} | 客户详情 |
| PUT | /api/customers/{id} | 更新客户 |
| POST | /api/customers/{id}/archive | 归档客户 |

#### 联系人管理

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/customers/{customer_id}/contacts/ | 创建联系人 |
| GET | /api/customers/{customer_id}/contacts/ | 联系人列表 |
| GET | /api/customers/{customer_id}/contacts/{id} | 联系人详情 |

#### 跟进记录管理

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/activities/ | 创建跟进记录 |
| GET | /api/activities/?customer_id={id} | 跟进记录列表 |
| GET | /api/activities/{id} | 跟进记录详情 |

### 客户列表筛选

- **keyword**: 关键词搜索（名称、邮箱、电话、行业）
- **status**: 状态筛选（active/archived）
- **responsible_id**: 负责人筛选
- **page**: 页码（默认 1）
- **page_size**: 每页数量（默认 10，最大 100）

### 跟进记录类型

- `phone` - 电话
- `email` - 邮件
- `meeting` - 会议
- `note` - 备注

## 快速开始

### Docker 启动

使用 Docker 单文件部署：

```bash
# 构建镜像
docker build -t fastapi-crm:070 .

# 运行容器（使用端口 18070）
docker run -d -p 18070:8000 --name docker-question-070 fastapi-crm:070
```

服务启动后访问：
- API 文档: http://127.0.0.1:18070/docs
- 健康检查: http://127.0.0.1:18070/health

### 验证命令

```bash
# 健康检查
curl -fsS http://127.0.0.1:18070/health

# 验证 git status
docker exec docker-question-070 git status --short

# 运行测试
docker exec docker-question-070 pytest -q
```

## API 使用示例

### 创建客户

```bash
curl -X POST http://127.0.0.1:18070/api/customers/ \
  -H "X-Tenant-Id: 1" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Corporation",
    "email": "info@acme.com",
    "phone": "123-456-7890",
    "industry": "Technology"
  }'
```

### 搜索客户

```bash
curl "http://127.0.0.1:18070/api/customers/?keyword=Acme" \
  -H "X-Tenant-Id: 1"
```

### 客户详情

```bash
curl http://127.0.0.1:18070/api/customers/1 \
  -H "X-Tenant-Id: 1"
```

### 创建跟进记录

```bash
curl -X POST http://127.0.0.1:18070/api/activities/ \
  -H "X-Tenant-Id: 1" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "type": "phone",
    "content": "Follow-up phone call with John Smith"
  }'
```

## 架构说明

### 分层架构

1. **Routers (路由层)**: 处理 HTTP 请求，参数验证，调用 Service
2. **Services (服务层)**: 业务逻辑，数据转换，事务管理
3. **Repositories (数据访问层)**: 数据库操作，CRUD，复杂查询
4. **Models (模型层)**: SQLAlchemy ORM 模型定义
5. **Schemas (模式层)**: Pydantic 请求/响应模型

### 设计原则

- **单一职责**: 每层只负责特定功能
- **依赖倒置**: 上层依赖下层抽象
- **租户隔离**: 所有数据操作自动带上 tenant_id
- **统一错误处理**: 所有接口返回统一错误结构

## License

MIT
