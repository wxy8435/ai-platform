# AI Platform 开发指南

## 项目概述

**项目名称**: AI Platform (LLM API Gateway)

**核心定位**: 统一管理多个 LLM Provider，提供 API 网关、计费管理、Key 管理、用量统计功能。

**支持的 LLM Provider**:
- OpenAI (GPT-4, GPT-3.5)
- Ollama (本地部署)
- 智谱 AI (GLM-4, GLM-3)
- 阿里云 (Qwen)
- 腾讯混元 (Hunyuan)
- Moonshot (Kimi)

---

## 快速命令

### 后端

```bash
cd backend

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
pytest tests/ -v
pytest tests/test_providers.py -v
pytest tests/test_providers.py::TestProviderCreate::test_create -v

# 代码检查
ruff check app/

# 数据库迁移
alembic upgrade head
alembic revision --autogenerate -m "描述"
```

### 前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm start

# 生产构建
npm run build
```

---

## 技术栈

### 后端

- **Framework**: FastAPI
- **ORM**: SQLAlchemy AsyncSession
- **Validation**: Pydantic v2
- **Auth**: Python-Jose (JWT)
- **Database**: SQLite (开发) / PostgreSQL (生产)
- **Migrations**: Alembic
- **Linting**: Ruff

### 前端

- **Framework**: React 18 + TypeScript
- **UI Library**: Ant Design 5.x
- **HTTP Client**: Axios
- **State**: React Context + Hooks

---

## 代码规范

### Python (FastAPI)

```
导入顺序: stdlib → third-party → local
命名规范: snake_case (文件/函数), PascalCase (类), UPPER_SNAKE_CASE (常量)
DB 操作: 使用 SQLAlchemy AsyncSession with async/await
日期处理: SQLite = func.strftime(), PostgreSQL = func.date_trunc()
JSON 存储: 序列化 dict 为 JSON 字符串后再存入数据库
```

### TypeScript (React)

```
导入顺序: react → antd → icons → api → types
命名规范: PascalCase (组件), camelCase (函数/变量)
API 调用: 集中在 services/ 目录
```

---

## 项目结构

```
ai_platform/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI 应用入口
│   │   ├── config.py             # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── routers/              # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py           # 认证相关
│   │   │   ├── providers.py      # Provider 管理
│   │   │   ├── models.py         # Model 管理
│   │   │   ├── keys.py           # API Key 管理
│   │   │   ├── usage.py          # 用量统计
│   │   │   └── chat.py           # 对话接口 (网关核心)
│   │   ├── models/               # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── provider.py
│   │   │   ├── llm_model.py
│   │   │   ├── api_key.py
│   │   │   └── usage_log.py
│   │   ├── schemas/              # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── provider.py
│   │   │   ├── llm_model.py
│   │   │   ├── api_key.py
│   │   │   └── chat.py
│   │   ├── services/             # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── llm_gateway.py    # LLM 网关核心
│   │   │   ├── openai_client.py
│   │   │   ├── ollama_client.py
│   │   │   ├── zhipu_client.py
│   │   │   ├── alibaba_client.py
│   │   │   ├── tencent_client.py
│   │   │   └── moonshot_client.py
│   │   └── core/                 # 核心工具
│   │       ├── __init__.py
│   │       ├── security.py       # JWT/密码工具
│   │       └── exceptions.py     # 自定义异常
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   └── tests/
│       ├── conftest.py
│       ├── test_providers.py
│       ├── test_auth.py
│       └── test_chat.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Providers.tsx
│   │   │   ├── Keys.tsx
│   │   │   └── Usage.tsx
│   │   ├── components/
│   │   │   ├── Layout.tsx
│   │   │   └── ...
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   └── auth.ts
│   │   └── types/
│   │       └── index.ts
│   ├── package.json
│   └── tsconfig.json
└── data/
    ├── sqlite/
    └── redis/
```

---

## MVP 功能模块

### Phase 1: 基础框架

1. **用户系统**
   - 用户注册/登录 (用户名 + 密码)
   - JWT Token 认证
   - 角色: Admin / User

2. **Provider 管理**
   - Provider 增删改查
   - 支持 Provider: OpenAI, Ollama, 智谱, 阿里, 腾讯, Moonshot
   - Provider 启用/禁用

3. **Model 管理**
   - 为每个 Provider 添加可用模型
   - 模型价格配置 (输入/输出 token 价格)

### Phase 2: 网关核心

4. **API Key 管理**
   - 创建/删除 API Key
   - 绑定到用户
   - 查看 Key 列表

5. **对话接口 (核心)**
   - 统一 `/v1/chat/completions` 接口
   - 根据 model 参数路由到对应 Provider
   - API Key 认证

6. **用量统计**
   - 请求日志记录 (token 数量、延迟、成本)
   - 用户/Key 用量汇总

### Phase 3: 扩展功能

7. **计费管理**
   - 预算设置 (按用户/Key)
   - 超出预算自动禁用

8. **Key 管理**
   - 轮转建议
   - 额度监控

---

## 关键模式

### 多数据库兼容

```python
from app.config import get_settings

settings = get_settings()
_is_sqlite = settings.DATABASE_URL.startswith("sqlite")

def _get_day_group_expr(field):
    if _is_sqlite:
        return func.strftime('%Y-%m-%d', field)
    return func.date_trunc('day', field)
```

### JSON 字段存储 (SQLite)

```python
import json

class Provider(Base):
    config_json = Column(Text, nullable=True)
    
    @property
    def config(self) -> dict:
        return json.loads(self.config_json) if self.config_json else {}
    
    @config.setter
    def config(self, value: dict):
        self.config_json = json.dumps(value) if value else None
```

### Pydantic v2 命名冲突

```python
class UsageResponse(BaseModel):
    model_config = {'protected_namespaces': ()}  # 避免 model_id/model_name 冲突
    model_id: str
    model_name: str
```

### LLM Client 统一接口

```python
from abc import ABC, abstractmethod

class LLMClient(ABC):
    @abstractmethod
    async def chat(self, model: str, messages: list, **kwargs) -> dict:
        pass
    
    @abstractmethod
    async def get_models(self) -> list[str]:
        pass
```

---

## API 接口设计

### 认证

| Method | Path | 描述 |
|--------|------|------|
| POST | `/api/auth/register` | 用户注册 |
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/refresh` | 刷新 Token |

### Provider 管理

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/providers` | 获取 Provider 列表 |
| POST | `/api/providers` | 创建 Provider |
| PUT | `/api/providers/{id}` | 更新 Provider |
| DELETE | `/api/providers/{id}` | 删除 Provider |

### Model 管理

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/providers/{id}/models` | 获取模型列表 |
| POST | `/api/providers/{id}/models` | 添加模型 |
| PUT | `/api/models/{id}` | 更新模型 |
| DELETE | `/api/models/{id}` | 删除模型 |

### API Key

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/keys` | 获取 Key 列表 |
| POST | `/api/keys` | 创建 Key |
| DELETE | `/api/keys/{id}` | 删除 Key |

### 对话 (网关核心)

| Method | Path | 描述 |
|--------|------|------|
| POST | `/v1/chat/completions` | 对话接口 (兼容 OpenAI) |

### 用量统计

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/usage` | 用量统计 |
| GET | `/api/usage/logs` | 请求日志 |

---

## 测试 Fixtures (conftest.py)

```python
@pytest.fixture
async def db_session():
    """数据库会话"""
    ...

@pytest.fixture
async def test_user(db_session):
    """测试用户"""
    ...

@pytest.fixture
async def test_provider(db_session):
    """测试 Provider"""
    ...

@pytest.fixture
async def auth_client(test_user):
    """已认证的测试客户端"""
    ...

@pytest.fixture
async def test_api_key(db_session, test_user):
    """测试 API Key"""
    ...
```

---

## 常见问题

| 错误 | 解决方案 |
|------|----------|
| `422 Unprocessable Entity` | 检查 Pydantic schema 必填字段 |
| `dict not supported` | 序列化 dict 为 JSON 字符串后再存入 DB |
| `no such function: date_trunc` | SQLite 使用 `func.strftime()` |
| `model namespace conflict` | 添加 `model_config = {'protected_namespaces': ()}` |

---

## 开发流程

1. **创建分支**: `git checkout -b feature/xxx`
2. **实现功能**: 编写代码
3. **编写测试**: 确保测试覆盖
4. **代码检查**: `ruff check app/`
5. **提交**: `git commit -m "feat: 添加 xxx 功能"`
6. **推送**: `git push -u origin feature/xxx`
