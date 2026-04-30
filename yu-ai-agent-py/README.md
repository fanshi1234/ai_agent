# Yu-AI-Agent 项目说明书

> 一份"可交接、可上手、可运行"的全面项目指南

---

## 目录

1. [项目概览](#1-项目概览)
2. [技术栈与关键依赖](#2-技术栈与关键依赖)
3. [目录结构与模块职责](#3-目录结构与模块职责)
4. [启动方式](#4-启动方式)
5. [配置与环境变量清单](#5-配置与环境变量清单)
6. [运行链路与数据流](#6-运行链路与数据流)
7. [外部依赖与可替代方案](#7-外部依赖与可替代方案)
8. [常见问题与排错指南](#8-常见问题与排错指南)
9. [改进建议](#9-改进建议)
10. [快速上手（5 分钟）](#10-快速上手 5 分钟)

---

## 1. 项目概览

### 1.1 项目定位

**Yu-AI-Agent** 是一个基于 Python FastAPI 的 AI 超级智能体系统，集成了多种 AI 能力，提供企业级 AI 应用解决方案。

### 1.2 核心能力

| 功能模块 | 描述 | 使用场景 |
|---------|------|---------|
| **恋爱大师** | 深耕恋爱心理领域的 AI 咨询专家 | 情感咨询、恋爱建议 |
| **健康大师** | 专业健康管理 AI 顾问 | 健康咨询、养生建议 |
| **超级智能体 YuManus** | 自主任务执行的 AI 智能体 | 复杂任务自动化、文件处理、网络搜索 |
| **RAG 知识库** | 基于文档检索的增强问答系统 | 企业知识库、私有数据问答 |
| **MCP 服务** | Model Context Protocol 集成 | 图片搜索、外部服务扩展 |
| **用户系统** | 完整的用户认证与管理 | 多用户隔离、权限管理 |

### 1.3 典型使用路径

#### 场景 1：用户咨询（恋爱/健康大师）

```
用户输入 → 前端 Vue 界面 → FastAPI 路由 → LoveApp/HealthApp → 
DashScope 模型 → 流式响应 → 前端展示
```

#### 场景 2：复杂任务执行（YuManus）

```
用户任务描述 → YuManus Agent → 思考 - 行动循环 → 
调用工具（搜索/文件/PDF） → 多步执行 → 返回结果
```

#### 场景 3：知识库问答（RAG）

```
用户提问 → 查询重写 → 向量检索 → 关键词增强 → 
检索相关文档 → LLM 生成答案 → 返回结果
```

---

## 2. 技术栈与关键依赖

### 2.1 后端技术栈

#### Web 框架层

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `fastapi` | 0.109.0 | 高性能 Web 框架 | 可替换 | 中等（需重写路由） |
| `uvicorn` | 0.27.0 | ASGI 服务器 | 可替换 | 低（可用 gunicorn） |
| `python-multipart` | 0.0.6 | 表单数据处理 | 必需 | 低 |
| `pydantic` | 2.5.3 | 数据验证 | 可替换 | 中等（可用 marshmallow） |
| `pydantic-settings` | 2.1.0 | 配置管理 | 可替换 | 低（可用 python-decouple） |

#### AI 相关

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `langchain` | 0.1.0 | AI 应用框架 | 可替换 | 高（需重写 Agent 逻辑） |
| `langchain-community` | 0.0.10 | 社区组件 | 依赖 langchain | 高 |
| `dashscope` | 1.14.0 | 阿里云通义千问 SDK | **可替换** | 中（需适配其他 LLM API） |

**可替换方案：**
- 通义千问 → 文心一言/智谱 AI/ChatGPT
- 需修改：`app/llm/chat_client.py` 中的 `DashScopeChatClient`

#### 数据库层

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `sqlalchemy` | 2.0.23 | ORM 框架 | 可替换 | 中等（可用 tortoise-orm） |
| `PyMySQL` | 1.1.0 | MySQL 驱动 | 可替换 | 低（可用 pymysql 替代品） |
| `cryptography` | 41.0.7 | 加密库 | 必需 | 低 |

**可替换方案：**
- MySQL → PostgreSQL/SQLite
- 需修改：`app/db/base.py` 中的数据库连接字符串

#### MCP 服务

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `mcp` | 1.0.0 | MCP 协议支持 | 可替换 | 中等（需重写 MCP 集成） |

#### HTTP 请求

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `httpx` | 0.26.0 | 异步 HTTP | 可替换 | 低（可用 aiohttp） |
| `requests` | 2.31.0 | 同步 HTTP | 可替换 | 低 |
| `aiohttp` | 3.9.1 | 异步 HTTP | 可替换 | 低 |

#### 认证与安全

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `pyjwt` | 2.8.0 | JWT 认证 | 可替换 | 低（可用 python-jose） |

#### 工具库

| 依赖 | 版本 | 用途 | 可替换性 | 替换成本 |
|-----|------|------|---------|---------|
| `python-dotenv` | 1.0.0 | 环境变量管理 | 可替换 | 低 |
| `pyyaml` | 6.0.1 | YAML 解析 | 可替换 | 低 |
| `loguru` | 0.7.2 | 日志库 | 可替换 | 低（可用 logging） |
| `reportlab` | 4.0.8 | PDF 生成 | 可替换 | 中（可用 fpdf） |

#### 开发工具

| 依赖 | 版本 | 用途 |
|-----|------|------|
| `pytest` | 7.4.3 | 单元测试 |
| `black` | 23.12.1 | 代码格式化 |
| `flake8` | 7.0.0 | 代码检查 |
| `isort` | 5.13.2 | 导入排序 |

### 2.2 前端技术栈

| 依赖 | 版本 | 用途 |
|-----|------|------|
| `vue` | ^3.2.47 | 前端框架 |
| `vue-router` | ^4.1.6 | 路由管理 |
| `axios` | ^1.3.6 | HTTP 客户端 |
| `element-plus` | ^2.13.5 | UI 组件库 |
| `@vueuse/head` | ^2.0.0 | 头部管理 |
| `vite` | ^4.3.9 | 构建工具 |

---

## 3. 目录结构与模块职责

### 3.1 项目根结构

```
e:\yu-ai-agent\yu-ai-agent-py\
├── app/                          # 后端主目录
├── frontend/                     # 前端主目录
├── scripts/                      # 爬虫脚本和工具
├── tests/                        # 测试目录（无法从代码中确认是否存在）
├── .env                          # 环境变量配置（需创建）
├── .env.example                  # 环境变量示例（无法从代码中确认是否存在）
├── requirements.txt              # Python 依赖
├── pyproject.toml                # 项目配置（已移动到 scripts/）
├── docker-compose.yml            # Docker 编排（已移动到 scripts/）
└── Readme.md                     # 本文件
```

### 3.2 app/ 目录详解

```
app/
├── main.py                       # 应用入口
├── __init__.py                   # 包初始化
├── agent/                        # 智能体模块
├── advisor/                      # 增强器模块
├── app/                          # 应用实例（LoveApp/HealthApp）
├── chatmemory/                   # 对话记忆模块
├── constant/                     # 常量定义
├── controller/                   # 控制器层（API 路由）
├── db/                           # 数据库模块
├── llm/                          # LLM 调用模块
├── mcp/                          # MCP 服务集成
├── rag/                          # RAG 知识库模块
├── service/                      # 服务层（业务逻辑）
└── tools/                        # 工具模块
```

### 3.3 模块详细职责

#### 3.3.1 app/main.py - 应用入口

**职责：**
- FastAPI 应用创建与配置
- 生命周期管理（启动/关闭事件）
- 路由注册
- CORS 配置
- 日志配置
- 静态文件挂载

**关键代码：**
```python
@app.async_lifespan
async def lifespan(app: FastAPI):
    # 启动事件
    yield
    # 关闭事件
```

**依赖关系：**
- 被 `uvicorn` 调用启动
- 导入所有控制器路由

---

#### 3.3.2 app/agent/ - 智能体模块

**职责：** 实现 AI 智能体的核心逻辑，支持自主任务执行

**文件结构：**
```
agent/
├── __init__.py                   # 导出所有 Agent 类
├── agent_state.py                # 状态枚举
├── base_agent.py                 # 抽象基类
├── react_agent.py                # ReAct 模式 Agent
├── tool_call_agent.py            # 工具调用 Agent
└── yu_manus.py                   # 超级智能体
```

**关键类与职责：**

| 文件 | 类 | 职责 |
|-----|-----|------|
| `agent_state.py` | `AgentState` | 定义 Agent 状态（IDLE/RUNNING/FINISHED/ERROR） |
| `base_agent.py` | `BaseAgent` | 抽象基类，定义 run() 流程和状态管理 |
| `react_agent.py` | `ReActAgent` | 实现思考 - 行动循环（ReAct 模式） |
| `tool_call_agent.py` | `ToolCallAgent` | 支持工具调用，解析 AI 决策并执行 |
| `yu_manus.py` | `YuManus` | 超级智能体，max_steps=20，支持多种工具 |

**依赖关系：**
- **被调用：** `app/ai_controller.py` 中的 `/api/ai/manus/chat` 接口
- **调用：** `app/tools/` 中的所有工具类
- **调用：** `app/llm/chat_client.py` 进行模型调用

**关键方法：**
```python
# BaseAgent.run()
async def run(self, user_prompt: str) -> str:
    # 1. 状态校验
    # 2. 切换到 RUNNING
    # 3. 执行循环（max_steps 次）
    # 4. 清理资源

# ReActAgent.step()
async def step(self) -> str:
    # 1. think() - 决定是否需要行动
    # 2. act() - 执行具体行动

# ToolCallAgent._execute_tools()
async def _execute_tools(self, tool_calls: List[ToolCall]) -> List[str]:
    # 遍历工具调用
    # 查找并执行对应工具
    # 收集结果
```

---

#### 3.3.3 app/controller/ - 控制器层

**职责：** 定义 API 路由，处理 HTTP 请求

**文件结构：**
```
controller/
├── __init__.py
├── ai_controller.py              # AI 功能路由
├── health_controller.py          # 健康检查路由
└── user_controller.py            # 用户管理路由
```

##### ai_controller.py

**路由前缀：** `/api/ai`

**接口清单：**

| 方法 | 路径 | 功能 | 认证 |
|-----|------|------|------|
| GET | `/love_app/chat/sync` | 恋爱大师同步对话 | 否 |
| GET | `/love_app/chat/sse` | 恋爱大师流式对话 | 否 |
| POST | `/love_app/chat/clear` | 清空恋爱大师对话 | 否 |
| GET | `/health_app/chat/sync` | 健康大师同步对话 | 否 |
| GET | `/health_app/chat/sse` | 健康大师流式对话 | 否 |
| POST | `/health_app/chat/clear` | 清空健康大师对话 | 否 |
| GET | `/manus/chat` | YuManus 流式对话 | 否 |

**实现模式：**
```python
# 单例模式缓存应用实例
love_app = None

@router.get("/love_app/chat/sync")
async def love_chat_sync(query: str, conversation_id: str = "default"):
    global love_app
    if love_app is None:
        love_app = LoveApp()
    return await love_app.do_chat(query, conversation_id)
```

**依赖关系：**
- **调用：** `app/app/love_app.py` 和 `health_app.py`
- **调用：** `app/agent/yu_manus.py`

---

##### user_controller.py

**路由前缀：** `/api/user`

**接口清单：**

| 方法 | 路径 | 功能 | 认证 |
|-----|------|------|------|
| POST | `/register` | 用户注册 | 否 |
| POST | `/login` | 用户登录 | 否 |
| DELETE | `/delete` | 删除账户 | 是 |
| GET | `/me` | 获取当前用户 | 是 |
| POST | `/change-password` | 修改密码 | 是 |

**认证机制：**
```python
# JWT Token 认证
security = HTTPBearer()

async def get_current_user(
    security: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    session: AsyncSession = Depends(get_db)
) -> User:
    # 解析 JWT Token
    # 验证用户
    return user
```

**依赖关系：**
- **调用：** `app/service/user_service.py`
- **调用：** `app/db/models/user.py`
- **使用：** `pyjwt` 进行 Token 生成/验证

---

##### health_controller.py

**路由前缀：** `/api`

**接口清单：**

| 方法 | 路径 | 功能 |
|-----|------|------|
| GET | `/health` | 服务健康检查 |
| GET | `/ping` | Ping 测试 |

---

#### 3.3.4 app/service/ - 服务层

**职责：** 封装业务逻辑，提供原子化服务

**文件结构：**
```
service/
└── user_service.py               # 用户服务
```

##### user_service.py

**类：** `UserService`

**方法清单：**

| 方法 | 功能 | 返回值 |
|-----|------|--------|
| `create_user()` | 创建新用户 | User 对象 |
| `authenticate_user()` | 验证用户登录 | User 对象或 None |
| `get_user_by_username()` | 按用户名查询 | User 对象或 None |
| `delete_user()` | 删除用户 | bool |
| `update_user()` | 更新用户信息 | User 对象 |
| `change_password()` | 修改密码 | bool |

**关键实现：**
```python
def hash_password(password: str) -> str:
    """密码加密（SHA-256）"""
    return hashlib.sha256(password.encode()).hexdigest()
```

**依赖关系：**
- **调用：** `app/db/base.py` 获取数据库会话
- **调用：** `app/db/models/user.py` 进行 ORM 操作

---

#### 3.3.5 app/rag/ - RAG 知识库模块

**职责：** 实现文档检索增强生成（RAG）功能

**文件结构：**
```
rag/
├── __init__.py
├── split.py                      # 文档切片与索引构建
├── query_rewriter.py             # 查询重写器
└── my_keyword_enricher.py        # 关键词增强器
```

##### split.py

**核心功能：** 基于 LlamaIndex 实现文档索引构建

**支持的切片策略：**

| 策略 | 类 | 描述 | 适用场景 |
|-----|-----|------|---------|
| 句子切片 | `SentenceSplitter` | 按句子边界分割 | 通用文档 |
| 窗口切片 | `SentenceWindowNodeParser` | 当前句 + 前后 N 句上下文 | 需要上下文的场景 |
| 语义切片 | `SemanticSplitterNodeParser` | 基于语义相似度自动分段 | 长文档 |
| Markdown 切片 | `MarkdownNodeParser` | 按标题层级切分 | Markdown 文档 |

**索引构建流程：**
```python
# 1. 加载文档
documents = SimpleDirectoryReader(input_dir).load_data()

# 2. 应用解析器进行切片
nodes = parser.get_nodes_from_documents(documents)

# 3. 向量化
embed_model = DashScopeEmbedding(model_name="text-embedding-v2")

# 4. 构建索引
index = VectorStoreIndex(nodes, embed_model=embed_model)

# 5. 持久化
index.storage_context.persist(persist_dir="./storage")
```

**查询引擎创建：**
```python
# 通用查询引擎
query_engine = index.as_query_engine(
    similarity_top_k=3,
    llm=OpenAILike(...)  # 使用 qwen3.5-397b-a17b
)

# 带窗口上下文的查询引擎
query_engine = index.as_query_engine(
    node_postprocessors=[
        MetadataReplacementPostProcessor(target_metadata_key="window")
    ]
)
```

**依赖关系：**
- **被调用：** `app/app/love_app.py` 中的 `do_chat_with_rag()`
- **调用：** `langchain` 和 `llama_index` 库
- **调用：** `dashscope` 进行向量化

---

##### query_rewriter.py

**类：** `QueryRewriter`

**功能：** 重写用户查询以优化检索效果

**当前实现：**
```python
async def rewrite(self, query: str) -> str:
    # 当前为简化实现
    # 实际应调用 AI 模型进行重写
    return query
```

**TODO：** 需要接入 AI 模型实现真正的查询重写

---

##### my_keyword_enricher.py

**类：** `MyKeywordEnricher`

**功能：** 为文档提取关键词元数据，增强检索效果

**核心方法：**
```python
def _extract_keywords(self, content: str) -> List[str]:
    """使用 AI 模型提取 top-k 关键词"""
    prompt = f"请从以下文档中提取前{self.top_k}个关键词..."
    response = self.chat_client.invoke(prompt)
    # 解析关键词列表
    return keywords
```

**失败回退：**
```python
except Exception as e:
    # 回退到简单分词
    words = content.split()
    return words[:self.top_k]
```

**依赖关系：**
- **被调用：** `split.py` 中的文档处理流程
- **调用：** `app/llm/chat_client.py` 进行关键词提取

---

#### 3.3.6 app/llm/ - LLM 调用模块

**职责：** 封装大语言模型调用，提供统一的 ChatClient 接口

**文件结构：**
```
llm/
├── __init__.py                   # 导出所有类和函数
├── chat_client.py                # 聊天客户端实现
└── model_config.py               # 模型配置管理
```

##### chat_client.py

**核心类：**

| 类 | 职责 |
|-----|------|
| `ChatResponse` | 响应数据类（content + raw） |
| `ChatClient` | 协议接口（定义 invoke 方法） |
| `DashScopeChatClient` | 阿里云 DashScope 实现 |

**DashScopeChatClient 配置：**
```python
class DashScopeChatClient(ChatClient):
    def __init__(
        self,
        model: str = "qwen3.5",
        temperature: float = 0.7,
        top_p: float = 0.8,
        max_tokens: int = 2000
    ):
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
```

**调用方法：**
```python
def invoke(self, prompt: str) -> ChatResponse:
    response = dashscope.Generation.call(
        model=self.model,
        messages=[{"role": "user", "content": prompt}],
        result_format="message",
        temperature=self.temperature,
        top_p=self.top_p,
        max_tokens=self.max_tokens,
    )
    # 解析响应
    return ChatResponse(content=text, raw=response)
```

**依赖关系：**
- **被调用：** 所有需要 LLM 调用的模块
- **调用：** `dashscope` SDK

---

##### model_config.py

**功能：** 管理不同场景的模型配置

**配置类：**
```python
@dataclass
class ModelConfig:
    model_name: str
    temperature: float = 0.7
    top_p: float = 0.8
    max_tokens: int = 2000
```

**模型映射表：**

| 场景 | 环境变量 | 默认值 | 说明 |
|-----|---------|--------|------|
| love | `LOVE_MODEL` | `qwen3.5-plus` | 恋爱大师 |
| health | `HEALTH_MODEL` | `qwen3.5-plus-2026-02-15` | 健康大师 |
| rag | `RAG_MODEL` | `qwen3.5-397b-a17b` | RAG 知识库 |
| default | `AI_MODEL` | `qwen3.5-flash-2026-02-23` | 默认模型 |

**便捷函数：**
```python
def get_love_model_config() -> ModelConfig:
    model_name = os.getenv("LOVE_MODEL", "qwen3.5-plus")
    return ModelConfig(model_name=model_name)

def get_health_model_config() -> ModelConfig:
    model_name = os.getenv("HEALTH_MODEL", "qwen3.5-plus-2026-02-15")
    return ModelConfig(model_name=model_name)

def get_rag_model_config() -> ModelConfig:
    model_name = os.getenv("RAG_MODEL", "qwen3.5-397b-a17b")
    return ModelConfig(model_name=model_name)
```

---

#### 3.3.7 app/app/ - 应用实例

**职责：** 实现具体的 AI 应用（恋爱大师、健康大师）

**文件结构：**
```
app/
├── __init__.py
├── love_app.py                   # 恋爱大师应用
└── health_app.py                 # 健康大师应用
```

##### love_app.py

**系统提示词：**
```python
system_prompt = """你是一位深耕恋爱心理领域的 AI 咨询专家..."""
```

**核心方法：**

| 方法 | 功能 | 返回值 |
|-----|------|--------|
| `do_chat()` | 同步对话 | dict |
| `do_chat_sse()` | SSE 流式对话 | AsyncGenerator |
| `do_chat_with_rag()` | RAG 知识库对话 | dict |
| `do_chat_with_tools()` | 工具调用对话 | dict |
| `do_chat_with_mcp()` | MCP 服务对话 | dict |

**对话管理：**
```python
# 内存存储对话历史
self.chat_memory = {}  # conversation_id -> messages

def get_or_create_memory(self, conversation_id: str):
    if conversation_id not in self.chat_memory:
        self.chat_memory[conversation_id] = []
    return self.chat_memory[conversation_id]
```

**依赖关系：**
- **被调用：** `app/controller/ai_controller.py`
- **调用：** `app/llm/model_config.py` 获取模型配置
- **调用：** `app/rag/split.py` 进行知识库检索
- **调用：** `app/tools/` 中的工具类

---

##### health_app.py

**功能：** 与 LoveApp 类似，专注于健康领域

**系统提示词：**
```python
system_prompt = """你是一位专业健康管理 AI 顾问..."""
```

**重要声明：**
```python
# 明确声明建议不能替代专业医疗诊断
"""注意：我的建议不能替代专业医疗诊断..."""
```

---

#### 3.3.8 app/mcp/ - MCP 服务集成

**职责：** 实现 Model Context Protocol（MCP）集成

**文件结构：**
```
mcp/
├── __init__.py
├── config.yaml                   # MCP 配置文件
├── mcp_server.py                 # MCP 服务器
└── image_search_tool.py          # 图片搜索工具
```

##### mcp_server.py

**服务配置：**
- 默认端口：`8127`
- 服务名称：`Yu Image Search MCP Server`

**接口清单：**

| 方法 | 路径 | 功能 |
|-----|------|------|
| GET | `/api/mcp/image/search` | 图片搜索 |
| GET | `/api/mcp/health` | 健康检查 |

**依赖关系：**
- **被调用：** `app/tools/resource_download_tool.py`
- **调用：** `app/mcp/image_search_tool.py`

---

##### image_search_tool.py

**类：** `ImageSearchTool`

**功能：** 集成 Pexels API 搜索图片

**核心方法：**
```python
def search_image(self, query: str) -> str:
    """搜索图片，返回逗号分隔的 URL 列表"""
    # 调用 Pexels API
    # 提取中等尺寸图片 URL
    return ",".join(image_urls)
```

**环境变量：**
```python
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
```

---

#### 3.3.9 app/tools/ - 工具模块

**职责：** 提供 AI 智能体可调用的工具

**文件结构：**
```
tools/
├── __init__.py                   # 导出所有工具类
├── tool_registration.py          # 工具注册管理
├── web_search_tool.py            # 网络搜索工具
├── web_scraping_tool.py          # 网页抓取工具
├── file_operation_tool.py        # 文件操作工具
├── pdf_generation_tool.py        # PDF 生成工具
├── image_search_tool.py          # 图片搜索工具
├── terminal_operation_tool.py    # 终端操作工具
├── resource_download_tool.py     # 资源下载工具
└── terminate_tool.py             # 终止工具
```

**工具清单：**

| 工具类 | 功能 | 示例用法 |
|-------|------|---------|
| `WebSearchTool` | 百度搜索（SearchAPI） | 搜索最新信息 |
| `WebScrapingTool` | 网页抓取 | 提取网页内容 |
| `FileOperationTool` | 文件读写删除 | 保存结果到文件 |
| `PDFGenerationTool` | PDF 生成 | 生成报告 |
| `ImageSearchTool` | 图片搜索（Pexels） | 查找相关图片 |
| `TerminalOperationTool` | 终端命令执行 | 执行系统命令 |
| `ResourceDownloadTool` | 资源下载 | 下载文件 |
| `TerminateTool` | 终止工具 | 结束任务 |

**工具注册机制：**
```python
class ToolRegistration:
    def __init__(self):
        self._tools = {}
    
    def register_tool(self, name: str, tool: Any):
        self._tools[name] = tool
    
    def get_tool(self, name: str) -> Any:
        return self._tools.get(name)
```

---

#### 3.3.10 app/chatmemory/ - 对话记忆模块

**职责：** 实现对话历史的持久化存储

**文件结构：**
```
chatmemory/
└── file_based_chat_memory.py     # 文件基础对话记忆
```

##### file_based_chat_memory.py

**类：** `FileBasedChatMemory`

**持久化方式：** Pickle 序列化

**存储路径：** 可配置的目录，每个对话保存为 `.pkl` 文件

**核心方法：**
```python
def add(self, conversation_id: str, messages: List[dict]):
    """添加消息到对话"""
    filepath = self._get_filepath(conversation_id)
    # 使用 Pickle 保存

def get(self, conversation_id: str) -> List[dict]:
    """获取对话历史"""
    filepath = self._get_filepath(conversation_id)
    # 使用 Pickle 加载

def clear(self, conversation_id: str):
    """清空对话"""
    filepath = self._get_filepath(conversation_id)
    if os.path.exists(filepath):
        os.remove(filepath)
```

**依赖关系：**
- **被调用：** `app/app/love_app.py` 和 `health_app.py`
- **调用：** `pickle` 模块进行序列化

---

#### 3.3.11 app/advisor/ - 增强器模块

**职责：** 提供 AI 调用的增强功能（日志、重读策略）

**文件结构：**
```
advisor/
├── __init__.py
├── my_logger_advisor.py          # 日志增强器
└── re_reading_advisor.py         # 重读增强器
```

##### my_logger_advisor.py

**类：** `MyLoggerAdvisor`

**功能：**
- 记录 AI 请求/响应日志
- 支持同步和流式调用增强
- 提示词截取（前 200 字符）

**日志格式：**
```python
logger.info(f"[REQUEST] {prompt[:200]}...")
logger.info(f"[RESPONSE] {response.content[:200]}...")
```

---

##### re_reading_advisor.py

**类：** `ReReadingAdvisor`

**功能：**
- 复杂度检测（长度、关键词、结构等）
- 对复杂问题自动应用"重读"策略
- 生成检索友好的查询
- 计算查询指纹

**复杂度评分维度：**
1. 长度信号（字符数、token 数、句子数）
2. 关键词信号（多任务、高认知、约束）
3. 结构信号（列表、代码块、表格）
4. 不确定性信号
5. 多步骤任务信号

**评分阈值：**
```python
if complexity_score >= 5.0:
    # 应用重读策略
    rewritten_query = self._generate_rewritten_query(query)
```

---

#### 3.3.12 app/db/ - 数据库模块

**职责：** 数据库配置和模型定义

**文件结构：**
```
db/
├── __init__.py                   # 导出 engine, SessionLocal, Base
├── base.py                       # 数据库配置
└── models/
    └── user.py                   # 用户模型
```

##### base.py

**数据库配置：**
```python
# 从环境变量读取数据库连接字符串
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/yu_ai_agent")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,      # 连接检测
    pool_recycle=300,        # 连接回收间隔
    echo=True                # SQL 日志（生产环境应关闭）
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
```

---

##### models/user.py

**表名：** `users`

**模型定义：**
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, index=True)
    phone = Column(String(20))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

---

#### 3.3.13 app/constant/ - 常量定义

**职责：** 定义项目中的常量

**文件结构：**
```
constant/
└── file_constant.py            # 文件相关常量
```

##### file_constant.py

**常量定义：**
```python
# 文件路径常量
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STORAGE_DIR = os.path.join(BASE_DIR, "storage")
```

---

#### 3.3.14 frontend/ - 前端目录

**职责：** Vue 3 前端应用

**文件结构：**
```
frontend/
├── public/
│   └── vite.svg
├── src/
│   ├── api/
│   │   └── index.js            # API 调用封装
│   ├── assets/
│   │   └── vue.svg
│   ├── components/
│   │   ├── AiAvatarFallback.vue  # AI 头像
│   │   ├── ChatRoom.vue          # 聊天室组件
│   │   └── HelloWorld.vue
│   ├── router/
│   │   └── index.js            # 路由配置
│   ├── views/
│   │   ├── Auth.vue            # 认证页面
│   │   ├── HealthMaster.vue    # 健康大师页面
│   │   ├── Home.vue            # 首页
│   │   └── LoveMaster.vue      # 恋爱大师页面
│   ├── App.vue                 # 根组件
│   └── main.js                 # 入口文件
├── index.html
├── package.json
└── vite.config.js
```

**路由配置：**
```javascript
const routes = [
  { path: '/', component: Home },
  { path: '/auth', component: Auth },
  { path: '/love', component: LoveMaster },
  { path: '/health', component: HealthMaster }
]
```

**API 调用封装：**
```javascript
// src/api/index.js
import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export const chatAPI = {
  loveChat: (query, conversationId) => 
    api.get('/ai/love_app/chat/sync', { params: { query, conversation_id: conversationId } }),
  healthChat: (query, conversationId) => 
    api.get('/ai/health_app/chat/sync', { params: { query, conversation_id: conversationId } })
}
```

---

## 4. 启动方式

### 4.1 本地启动

#### 步骤 1：环境准备

**必需软件：**
- Python 3.9+（无法从代码中确认具体版本，建议使用 3.9+）
- Node.js 16+（前端构建）
- MySQL 5.7+ 或 8.0+

#### 步骤 2：安装依赖

```bash
# 后端依赖
cd e:\yu-ai-agent\yu-ai-agent-py
pip install -r requirements.txt

# 前端依赖
cd frontend
npm install
```

#### 步骤 3：配置环境变量

创建 `.env` 文件（参考第 5 节配置清单）：

```bash
# 根目录创建 .env 文件
touch .env
# 或使用记事本
notepad .env
```

**必需配置：**
```env
# 数据库配置
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/yu_ai_agent

# DashScope API Key
DASHSCOPE_API_KEY=your_dashscope_api_key

# JWT 密钥
JWT_SECRET_KEY=your_jwt_secret_key

# Pexels API Key（图片搜索）
PEXELS_API_KEY=your_pexels_api_key

# 模型配置（可选，有默认值）
LOVE_MODEL=qwen3.5-plus
HEALTH_MODEL=qwen3.5-plus-2026-02-15
RAG_MODEL=qwen3.5-397b-a17b
```

#### 步骤 4：初始化数据库

```python
# 创建数据库表
python -c "from app.db.base import Base, engine; Base.metadata.create_all(bind=engine)"
```

或使用 SQL 命令：
```sql
CREATE DATABASE IF NOT EXISTS yu_ai_agent CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 步骤 5：启动后端

```bash
# 方式 1：使用 uvicorn 直接启动
cd e:\yu-ai-agent\yu-ai-agent-py
uvicorn app.main:app --host 0.0.0.0 --port 8122 --reload

# 方式 2：使用 Python 启动
python -m uvicorn app.main:app --host 0.0.0.0 --port 8122 --reload
```

**启动成功标志：**
```
INFO:     Uvicorn running on http://0.0.0.0:8122 (Press CTRL+C to quit)
INFO:     Started reloader process [2.1.0]
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

#### 步骤 6：启动前端（开发模式）

```bash
cd frontend
npm run dev
```

**访问地址：**
- 后端 API 文档：http://localhost:8122/docs
- 前端开发服务器：http://localhost:5173（Vite 默认端口）

#### 步骤 7：生产环境部署

**构建前端：**
```bash
cd frontend
npm run build
# 构建产物输出到 frontend/dist/
```

**启动后端（生产模式）：**
```bash
# 关闭调试模式，关闭热重载
uvicorn app.main:app --host 0.0.0.0 --port 8122 --reload False
```

**访问地址：**
- 前端页面：http://localhost:8122/
- API 文档：http://localhost:8122/docs

---

### 4.2 Docker 启动

**存在 Docker 配置文件：**
- `scripts/docker-compose.yml`（已移动到 scripts 目录）
- 无法从代码中确认是否存在 Dockerfile

#### 使用 docker-compose 启动

```bash
cd scripts
docker-compose up -d
```

**服务清单（无法从代码中确认，需检查 docker-compose.yml）：**
- `backend` - FastAPI 后端服务
- `frontend` - Nginx 前端服务
- `mysql` - MySQL 数据库
- `redis` - Redis 缓存（如果配置）

**端口映射（需检查 docker-compose.yml 确认）：**
- 后端：`8122:8122`
- 前端：`80:80` 或 `3000:80`
- 数据库：`3306:3306`

**查看日志：**
```bash
docker-compose logs -f
```

**停止服务：**
```bash
docker-compose down
```

**重启服务：**
```bash
docker-compose restart
```

---

### 4.3 首次启动校验

#### 健康检查接口

```bash
# 健康检查
curl http://localhost:8122/api/health

# Ping 测试
curl http://localhost:8122/api/ping
```

**预期响应：**
```json
{
  "status": "ok",
  "timestamp": "2026-03-13T10:00:00"
}
```

#### Smoke Test 命令

```bash
# 1. 测试用户注册
curl -X POST http://localhost:8122/api/user/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "test123", "email": "test@example.com"}'

# 2. 测试用户登录
curl -X POST http://localhost:8122/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "test123"}'

# 3. 测试恋爱大师对话
curl "http://localhost:8122/api/ai/love_app/chat/sync?query=你好&conversation_id=test"

# 4. 测试健康大师对话
curl "http://localhost:8122/api/ai/health_app/chat/sync?query=如何保持健康&conversation_id=test"
```

#### 数据库连接检查

```python
# 测试数据库连接
python -c "
from app.db.base import SessionLocal
session = SessionLocal()
try:
    result = session.execute('SELECT 1')
    print('数据库连接成功！')
except Exception as e:
    print(f'数据库连接失败：{e}')
finally:
    session.close()
"
```

---

## 5. 配置与环境变量清单

### 5.1 环境变量总览

| 环境变量 | 必填 | 默认值 | 示例值 | 影响模块 | 配置位置 |
|---------|-----|--------|--------|---------|---------|
| `DATABASE_URL` | **是** | 无 | `mysql+pymysql://root:pass@localhost:3306/yu_ai_agent` | 数据库 | `app/db/base.py` |
| `DASHSCOPE_API_KEY` | **是** | 无 | `sk-xxxxxxxx` | LLM 调用 | `app/llm/chat_client.py` |
| `JWT_SECRET_KEY` | **是** | 无 | `your-secret-key-here` | 用户认证 | `app/controller/user_controller.py` |
| `PEXELS_API_KEY` | **是** | 无 | `xxxxxxxxxxxxxxxx` | 图片搜索 | `app/mcp/image_search_tool.py` |
| `LOVE_MODEL` | 否 | `qwen3.5-plus` | `qwen3.5-plus` | 恋爱大师 | `app/llm/model_config.py` |
| `HEALTH_MODEL` | 否 | `qwen3.5-plus-2026-02-15` | `qwen3.5-plus-2026-02-15` | 健康大师 | `app/llm/model_config.py` |
| `RAG_MODEL` | 否 | `qwen3.5-397b-a17b` | `qwen3.5-397b-a17b` | RAG 知识库 | `app/llm/model_config.py` |
| `AI_MODEL` | 否 | `qwen3.5-flash-2026-02-23` | `qwen3.5-flash-2026-02-23` | 默认模型 | `app/llm/model_config.py` |
| `SEARCHAPI_API_KEY` | 否 | 无 | `xxxxxxxx` | 网络搜索 | `app/tools/web_search_tool.py` |
| `LOG_LEVEL` | 否 | `INFO` | `DEBUG` | 日志 | `app/main.py` |

### 5.2 配置加载位置

#### app/db/base.py

```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/yu_ai_agent"
)
```

#### app/llm/chat_client.py

```python
api_key = os.getenv("DASHSCOPE_API_KEY")
```

#### app/llm/model_config.py

```python
model_name = os.getenv("LOVE_MODEL", "qwen3.5-plus")
model_name = os.getenv("HEALTH_MODEL", "qwen3.5-plus-2026-02-15")
model_name = os.getenv("RAG_MODEL", "qwen3.5-397b-a17b")
model_name = os.getenv("AI_MODEL", "qwen3.5-flash-2026-02-23")
```

#### app/controller/user_controller.py

```python
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default-secret-key")
```

#### app/mcp/image_search_tool.py

```python
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY")
```

#### app/tools/web_search_tool.py

```python
SEARCHAPI_API_KEY = os.getenv("SEARCHAPI_API_KEY")
```

#### app/main.py

```python
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
```

### 5.3 .env 文件示例

创建 `.env` 文件：

```bash
# e:\yu-ai-agent\yu-ai-agent-py\.env

# ==================== 数据库配置 ====================
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/yu_ai_agent

# ==================== AI 模型配置 ====================
DASHSCOPE_API_KEY=sk-your-dashscope-api-key-here

# ==================== 认证配置 ====================
JWT_SECRET_KEY=your-super-secret-jwt-key-here

# ==================== 第三方服务配置 ====================
PEXELS_API_KEY=your-pexels-api-key-here
SEARCHAPI_API_KEY=your-searchapi-api-key-here

# ==================== 模型选择（可选）====================
LOVE_MODEL=qwen3.5-plus
HEALTH_MODEL=qwen3.5-plus-2026-02-15
RAG_MODEL=qwen3.5-397b-a17b
AI_MODEL=qwen3.5-flash-2026-02-23

# ==================== 日志配置 ====================
LOG_LEVEL=INFO
```

### 5.4 配置文件

#### app/mcp/config.yaml

**用途：** MCP 服务配置

**内容（无法从代码中确认具体内容，需读取文件）：**
```yaml
# MCP 服务器配置
server:
  port: 8127
  name: Yu Image Search MCP Server

# 图片搜索配置
image_search:
  provider: pexels
  max_results: 10
```

---

## 6. 运行链路与数据流

### 6.1 请求处理链路

#### 场景 1：用户对话请求（恋爱大师）

```
┌──────────┐      ┌──────────────┐      ┌─────────────┐      ┌──────────┐
│  Frontend│      │ AI Controller│      │  LoveApp    │      │DashScope │
│  (Vue 3) │─────>│ /api/ai/...  │─────>│ do_chat()   │─────>│   API    │
└──────────┘      └──────────────┘      └─────────────┘      └──────────┘
     │                    │                     │                    │
     │ 1.用户输入问题     │                     │                    │
     │───────────────────>│                     │                    │
     │                    │                     │                    │
     │                    │ 2.获取/创建应用实例  │                    │
     │                    │────────────────────>│                    │
     │                    │                     │                    │
     │                    │                     │ 3.构建对话历史     │
     │                    │                     │ 4.调用模型         │
     │                    │                     │───────────────────>│
     │                    │                     │                    │
     │                    │                     │ 5.返回响应         │
     │                    │                     │<───────────────────│
     │                    │                     │                    │
     │                    │ 6.返回结果          │                    │
     │                    │<────────────────────│                    │
     │                    │                     │                    │
     │ 7.渲染响应         │                     │                    │
     │<───────────────────│                     │                    │
```

**代码路径：**
```
frontend/src/views/LoveMaster.vue
  → src/api/index.js (chatAPI.loveChat)
    → app/controller/ai_controller.py (love_chat_sync)
      → app/app/love_app.py (do_chat)
        → app/llm/chat_client.py (invoke)
          → dashscope.Generation.call()
```

---

#### 场景 2：YuManus 执行复杂任务

```
┌──────────┐      ┌──────────────┐      ┌──────────┐      ┌─────────┐
│  Frontend│      │ AI Controller│      │ YuManus  │      │ Tools   │
│          │─────>│ /api/ai/manus│─────>│  run()   │─────>│         │
└──────────┘      └──────────────┘      └──────────┘      └─────────┘
     │                    │                     │                    │
     │ 1.用户描述任务     │                     │                    │
     │───────────────────>│                     │                    │
     │                    │                     │                    │
     │                    │                     │ 2.思考 - 行动循环  │
     │                    │                     │ (max 20 steps)     │
     │                    │                     │                    │
     │                    │                     │ 3.决定使用工具     │
     │                    │                     │───────────────────>│
     │                    │                     │                    │
     │                    │                     │ 4.执行工具         │
     │                    │                     │ (搜索/文件/PDF)    │
     │                    │                     │                    │
     │                    │                     │ 5.收集结果         │
     │                    │                     │<───────────────────│
     │                    │                     │                    │
     │                    │                     │ 6.判断是否完成     │
     │                    │                     │                    │
     │                    │ 7.返回最终结果      │                    │
     │                    │<────────────────────│                    │
     │                    │                     │                    │
     │ 8.流式展示结果     │                     │                    │
     │<───────────────────│                     │                    │
```

**代码路径：**
```
frontend/src/components/ChatRoom.vue
  → src/api/index.js
    → app/controller/ai_controller.py (manus_chat)
      → app/agent/yu_manus.py (run_stream)
        → app/agent/tool_call_agent.py (_execute_tools)
          → app/tools/*.py (具体工具)
```

---

#### 场景 3：RAG 知识库问答

```
┌──────────┐      ┌──────────────┐      ┌──────────┐      ┌─────────┐
│  Frontend│      │ AI Controller│      │ LoveApp  │      │  RAG    │
│          │─────>│ /api/ai/...  │─────>│do_chat_  │─────>│ Index   │
│          │      │              │      │with_rag()│      │         │
└──────────┘      └──────────────┘      └──────────┘      └─────────┘
     │                    │                     │                    │
     │ 1.用户提问         │                     │                    │
     │───────────────────>│                     │                    │
     │                    │                     │                    │
     │                    │                     │ 2.查询重写         │
     │                    │                     │ (QueryRewriter)    │
     │                    │                     │                    │
     │                    │                     │ 3.向量检索         │
     │                    │                     │───────────────────>│
     │                    │                     │                    │
     │                    │                     │ 4.返回相关文档     │
     │                    │                     │<───────────────────│
     │                    │                     │                    │
     │                    │                     │ 5.关键词增强       │
     │                    │                     │ (KeywordEnricher)  │
     │                    │                     │                    │
     │                    │                     │ 6.构建提示词       │
     │                    │                     │ (文档 + 问题)       │
     │                    │                     │                    │
     │                    │                     │ 7.调用 LLM 生成答案 │
     │                    │                     │                    │
     │                    │ 8.返回答案          │                    │
     │                    │<────────────────────│                    │
     │                    │                     │                    │
     │ 9.展示答案         │                     │                    │
     │<───────────────────│                     │                    │
```

**代码路径：**
```
app/app/love_app.py (do_chat_with_rag)
  → app/rag/query_rewriter.py (rewrite)
  → app/rag/split.py (create_query_engine)
    → VectorStoreIndex.similarity_search()
  → app/rag/my_keyword_enricher.py (add_metadata)
  → app/llm/chat_client.py (invoke)
```

---

### 6.2 RAG 数据流

#### 文档入库流程

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌─────────┐
│  文档文件 │      │ 文档加载 │      │ 文档切片 │      │向量化    │
│ (PDF/TXT)│─────>│SimpleDir │─────>│ Splitter │─────>│Embedding│
│          │      │Reader    │      │          │      │         │
└──────────┘      └──────────┘      └──────────┘      └─────────┘
                                                              │
                                                              │
┌──────────┐      ┌──────────┐                                │
│  索引    │<─────│ 构建索引 │<───────────────────────────────┘
│VectorStore│     │Index     │
└──────────┘      └──────────┘
```

**详细步骤：**

**步骤 1：文档加载**
```python
from llama_index import SimpleDirectoryReader

documents = SimpleDirectoryReader(input_dir="./docs").load_data()
# 加载 ./docs 目录下的所有文档
```

**步骤 2：文档切片**
```python
from llama_index.node_parser import SentenceSplitter

splitter = SentenceSplitter(chunk_size=512, chunk_overlap=50)
nodes = splitter.get_nodes_from_documents(documents)
# 将文档切分为 512 字符的块，重叠 50 字符
```

**步骤 3：向量化**
```python
from llama_index.embeddings.dashscope import DashScopeEmbedding

embed_model = DashScopeEmbedding(model_name="text-embedding-v2")
# 使用通义千问 embedding 模型进行向量化
```

**步骤 4：构建索引**
```python
from llama_index import VectorStoreIndex

index = VectorStoreIndex(nodes, embed_model=embed_model)
# 构建向量索引
```

**步骤 5：持久化**
```python
index.storage_context.persist(persist_dir="./storage")
# 保存索引到本地
```

---

#### 查询检索流程

```
┌──────────┐      ┌──────────┐      ┌──────────┐      ┌─────────┐
│  用户提问 │      │ 查询重写 │      │ 向量检索 │      │关键词增强│
│          │─────>│Rewriter  │─────>│similarity│─────>│Enricher │
│          │      │          │      │_search() │      │         │
└──────────┘      └──────────┘      └──────────┘      └─────────┘
                                                              │
                                                              │
┌──────────┐      ┌──────────┐      ┌──────────┐              │
│  生成答案 │<─────│ LLM 调用  │<─────│构建提示词 │<─────────────┘
│          │      │          │      │(文档 + 问题)│
└──────────┘      └──────────┘      └──────────┘
```

**详细步骤：**

**步骤 1：查询重写**
```python
from app.rag.query_rewriter import QueryRewriter

rewriter = QueryRewriter()
rewritten_query = await rewriter.rewrite(user_query)
# 重写查询以优化检索效果
```

**步骤 2：向量检索**
```python
query_engine = index.as_query_engine(similarity_top_k=3)
response = query_engine.query(rewritten_query)
# 检索最相关的 3 个文档块
```

**步骤 3：关键词增强**
```python
from app.rag.my_keyword_enricher import MyKeywordEnricher

enricher = MyKeywordEnricher(chat_client=chat_client)
enriched_nodes = enricher.add_metadata(retrieved_nodes)
# 为检索到的文档块添加关键词元数据
```

**步骤 4：构建提示词**
```python
context = "\n\n".join([node.text for node in enriched_nodes])
prompt = f"基于以下文档内容回答问题:\n{context}\n\n问题：{user_query}"
```

**步骤 5：LLM 生成答案**
```python
response = chat_client.invoke(prompt)
answer = response.content
```

---

### 6.3 关键接口/对象注入点

#### chat_client 注入点

**位置 1：MyKeywordEnricher**
```python
# app/rag/my_keyword_enricher.py
class MyKeywordEnricher:
    def __init__(self, chat_client: ChatClient):
        self.chat_client = chat_client
```

**位置 2：QueryRewriter**
```python
# app/rag/query_rewriter.py
class QueryRewriter:
    def __init__(self, chat_client: ChatClient = None):
        self.chat_client = chat_client or DashScopeChatClient()
```

**位置 3：LoveApp/HealthApp**
```python
# app/app/love_app.py
class LoveApp:
    def __init__(self):
        config = get_love_model_config()
        self.chat_client = DashScopeChatClient(
            model=config.model_name,
            temperature=config.temperature,
            top_p=config.top_p,
            max_tokens=config.max_tokens
        )
```

---

#### MCP 调用点

**位置 1：ResourceDownloadTool**
```python
# app/tools/resource_download_tool.py
class ResourceDownloadTool:
    async def execute(self, query: str):
        # 调用 MCP 图片搜索服务
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://localhost:8127/api/mcp/image/search",
                params={"query": query}
            )
```

**位置 2：LoveApp/HealthApp**
```python
# app/app/love_app.py
async def do_chat_with_mcp(self, query: str):
    # 调用 MCP 服务
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8127/api/mcp/image/search",
            params={"query": query}
        )
```

---

#### 知识库读取点

**位置 1：LoveApp.do_chat_with_rag()**
```python
# app/app/love_app.py
async def do_chat_with_rag(self, query: str, conversation_id: str):
    # 加载索引
    index = VectorStoreIndex.from_documents(
        documents,
        embed_model=DashScopeEmbedding(model_name="text-embedding-v2")
    )
    
    # 创建查询引擎
    query_engine = index.as_query_engine(similarity_top_k=3)
    
    # 执行检索
    retrieved_nodes = query_engine.retrieve(query)
```

**位置 2：split.py 中的查询引擎创建**
```python
# app/rag/split.py
def create_query_engine(index):
    return index.as_query_engine(
        similarity_top_k=3,
        llm=OpenAILike(
            model="qwen3.5-397b-a17b",
            api_base="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )
    )
```

---

## 7. 外部依赖与可替代方案

### 7.1 数据库依赖

#### MySQL

**用途：** 存储用户信息、对话历史（可选）

**缺失影响：**
- 用户注册/登录失败
- 用户管理功能不可用
- 报错：`sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server")`

**Mock 方案：**
```python
# 使用 SQLite 替代
DATABASE_URL = "sqlite:///./yu_ai_agent.db"
```

**降级运行：**
```python
# 在 app/main.py 中捕获数据库连接异常
try:
    from app.db.base import engine, Base
    Base.metadata.create_all(bind=engine)
except Exception as e:
    logger.warning(f"数据库初始化失败：{e}，使用内存存储")
    # 使用内存存储替代
```

**可替代方案：**

| 数据库 | 替换成本 | 说明 |
|-------|---------|------|
| PostgreSQL | 低 | 修改连接字符串，需安装 psycopg2 |
| SQLite | 低 | 无需安装，适合开发测试 |
| MongoDB | 中 | 需重写 ORM 层，使用 Motor |

---

#### pgvector（无法从代码中确认是否使用）

**用途：** 向量相似度搜索（如果 RAG 使用 PostgreSQL）

**缺失影响：**
- RAG 知识库功能不可用
- 报错：`sqlalchemy.exc.ProgrammingError: extension "vector" does not exist`

**安装方法：**
```sql
-- PostgreSQL 中启用 pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;
```

**可替代方案：**

| 方案 | 替换成本 | 说明 |
|-----|---------|------|
| FAISS | 中 | Facebook 向量搜索库，本地存储 |
| Chroma | 中 | 轻量级向量数据库 |
| Milvus | 高 | 专业向量数据库，需单独部署 |
| DashScope 向量检索 | 低 | 使用阿里云向量检索服务 |

---

### 7.2 模型服务依赖

#### DashScope（阿里云通义千问）

**用途：** LLM 调用、Embedding 向量化

**缺失影响：**
- 所有 AI 对话功能不可用
- RAG 知识库不可用
- 报错：`dashscope.error.APIError: Invalid API key`

**Mock 方案：**
```python
# 创建 Mock ChatClient
class MockChatClient(ChatClient):
    def invoke(self, prompt: str) -> ChatResponse:
        return ChatResponse(
            content="这是一个 Mock 响应，用于测试",
            raw=None
        )

# 在测试环境中注入
chat_client = MockChatClient()
```

**降级运行：**
```python
# 使用本地小模型
from langchain.llms import Ollama

llm = Ollama(model="llama2", base_url="http://localhost:11434")
```

**可替代方案：**

| 服务商 | 替换成本 | 说明 |
|-------|---------|------|
| 文心一言 | 中 | 修改 chat_client.py 中的 API 调用 |
| 智谱 AI | 中 | 使用 zhipuai SDK |
| ChatGPT | 中 | 使用 openai SDK |
| Ollama（本地）| 中 | 本地运行 Llama2/Mistral |

**适配示例：**
```python
# 适配 ChatGPT
from openai import OpenAI

class OpenAIChatClient(ChatClient):
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def invoke(self, prompt: str) -> ChatResponse:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return ChatResponse(
            content=response.choices[0].message.content,
            raw=response
        )
```

---

### 7.3 MCP 服务依赖

#### Pexels API（图片搜索）

**用途：** 图片搜索服务

**缺失影响：**
- 图片搜索功能不可用
- 报错：`HTTP 401 Unauthorized`（无 API Key）

**Mock 方案：**
```python
# Mock 图片搜索
class MockImageSearchTool:
    def search_image(self, query: str) -> str:
        return "https://via.placeholder.com/300x200?text=Mock+Image"
```

**可替代方案：**

| 方案 | 替换成本 | 说明 |
|-----|---------|------|
| Unsplash API | 低 | 修改 image_search_tool.py |
| Pixabay API | 低 | 类似 Pexels |
| 百度图片搜索 | 中 | 需爬取或调用第三方 API |

---

### 7.4 网络搜索依赖

#### SearchAPI（百度搜索）

**用途：** 网络搜索工具

**缺失影响：**
- YuManus 无法进行网络搜索
- 报错：`HTTP 401 Unauthorized`

**可替代方案：**

| 方案 | 替换成本 | 说明 |
|-----|---------|------|
| Google Custom Search | 中 | 使用 Google Search API |
| Bing Search API | 中 | 使用微软 Bing API |
| 爬虫爬取 | 高 | 自行实现搜索引擎爬虫 |

---

### 7.5 完整依赖缺失时的错误信息

| 依赖 | 错误信息 | 定位文件 |
|-----|---------|---------|
| MySQL | `sqlalchemy.exc.OperationalError: (2003, "Can't connect to MySQL server")` | `app/db/base.py` |
| DashScope | `dashscope.error.APIError: Invalid API key` | `app/llm/chat_client.py` |
| JWT Secret | `JWT 解码失败` | `app/controller/user_controller.py` |
| Pexels API | `HTTP 401 Unauthorized` | `app/mcp/image_search_tool.py` |
| SearchAPI | `HTTP 401 Unauthorized` | `app/tools/web_search_tool.py` |

---

## 8. 常见问题与排错指南

### 8.1 启动失败

#### 问题 1：端口占用

**错误信息：**
```
OSError: [Errno 98] Address already in use
```

**排查命令：**
```bash
# Windows
netstat -ano | findstr :8122

# Linux/Mac
lsof -i :8122
```

**解决方案：**
```bash
# 杀死占用端口的进程
# Windows
taskkill /F /PID <PID>

# Linux/Mac
kill -9 <PID>

# 或修改端口
uvicorn app.main:app --port 8123
```

---

#### 问题 2：环境变量缺失

**错误信息：**
```
ValueError: Missing required environment variable: DATABASE_URL
```

**排查命令：**
```bash
# 检查环境变量
echo $DATABASE_URL  # Linux/Mac
echo %DATABASE_URL%  # Windows

# 检查.env 文件
cat .env  # Linux/Mac
type .env  # Windows
```

**解决方案：**
```bash
# 创建.env 文件
touch .env
echo "DATABASE_URL=mysql+pymysql://root:password@localhost:3306/yu_ai_agent" >> .env
echo "DASHSCOPE_API_KEY=sk-xxxxxxxx" >> .env
```

---

#### 问题 3：数据库连接失败

**错误信息：**
```
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003, "Can't connect to MySQL server")
```

**排查命令：**
```bash
# 检查 MySQL 服务状态
# Windows
services.msc | findstr MySQL

# Linux
systemctl status mysql

# 测试连接
mysql -h localhost -u root -p
```

**解决方案：**
```bash
# 启动 MySQL 服务
# Windows
net start MySQL

# Linux
sudo systemctl start mysql

# 创建数据库
mysql -u root -p
CREATE DATABASE yu_ai_agent CHARACTER SET utf8mb4;
```

---

### 8.2 pgvector 安装/启用失败

#### 问题：extension not available

**错误信息：**
```
sqlalchemy.exc.ProgrammingError: extension "vector" does not exist
```

**排查命令：**
```sql
-- 检查是否安装 pgvector
SELECT * FROM pg_extension WHERE extname = 'vector';
```

**解决方案：**
```bash
# 安装 pgvector（Ubuntu）
sudo apt install postgresql-14-pgvector

# 启用扩展
psql -d yu_ai_agent -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

**替代方案：**
```python
# 使用 FAISS 替代
from llama_index.vector_stores import FAISSVectorStore

vector_store = FAISSVectorStore.from_persist_dir("./storage")
```

---

### 8.3 模型调用失败

#### 问题 1：API Key 无效

**错误信息：**
```
dashscope.error.APIError: Invalid API key
```

**排查命令：**
```bash
# 检查环境变量
echo $DASHSCOPE_API_KEY

# 测试 API Key
curl -X POST https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3.5", "input": {"messages": [{"role": "user", "content": "你好"}]}}'
```

**解决方案：**
```bash
# 更新.env 文件
echo "DASHSCOPE_API_KEY=sk-新的 API 密钥" >> .env

# 重启服务
```

---

#### 问题 2：超时错误

**错误信息：**
```
dashscope.error.APIError: Request timeout
```

**排查命令：**
```bash
# 测试网络连通性
ping dashscope.aliyuncs.com

# 检查防火墙
# Windows
netsh advfirewall show allprofiles

# Linux
sudo ufw status
```

**解决方案：**
```python
# 增加超时时间
# app/llm/chat_client.py
response = dashscope.Generation.call(
    model=self.model,
    messages=messages,
    timeout=60  # 增加超时时间到 60 秒
)
```

---

#### 问题 3：限流错误

**错误信息：**
```
dashscope.error.APIError: Rate limit exceeded
```

**解决方案：**
```python
# 添加重试机制
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def invoke_with_retry(self, prompt: str):
    return self.invoke(prompt)
```

---

### 8.4 前端构建失败

#### 问题 1：Node.js 版本不兼容

**错误信息：**
```
Error: Your Node.js version is not compatible with this project
```

**排查命令：**
```bash
node --version
npm --version
```

**解决方案：**
```bash
# 使用 nvm 切换 Node.js 版本
nvm install 18
nvm use 18

# 重新安装依赖
rm -rf node_modules package-lock.json
npm install
```

---

#### 问题 2：跨域错误

**错误信息：**
```
Access to XMLHttpRequest at 'http://localhost:8122/api/ai/love_app/chat/sync' from origin 'http://localhost:5173' has been blocked by CORS policy
```

**解决方案：**
```python
# app/main.py 中检查 CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### 8.5 日志定位

#### 日志文件位置

**无法从代码中确认日志文件位置，需检查 loguru 配置**

**排查命令：**
```bash
# 查看日志配置
grep -r "loguru" app/main.py

# 查看实时日志
tail -f logs/app.log  # 如果配置了文件日志
```

#### 调整日志级别

```bash
# 设置环境变量
export LOG_LEVEL=DEBUG

# 或在.env 文件中
echo "LOG_LEVEL=DEBUG" >> .env
```

---

### 8.6 排错流程图

```
启动失败
    │
    ├─> 检查端口占用
    │   └─> netstat -ano | findstr :8122
    │
    ├─> 检查环境变量
    │   └─> cat .env
    │
    ├─> 检查数据库连接
    │   └─> mysql -h localhost -u root -p
    │
    └─> 检查依赖安装
        └─> pip list | grep fastapi
```

---

## 9. 改进建议

### 9.1 架构改进

#### 9.1.1 依赖注入

**当前问题：**
- 使用全局变量缓存应用实例（如 `love_app = None`）
- 难以测试和维护

**改进方案：**
```python
# 使用 FastAPI 的依赖注入
from fastapi import Depends

def get_love_app() -> LoveApp:
    if not hasattr(get_love_app, "instance"):
        get_love_app.instance = LoveApp()
    return get_love_app.instance

@router.get("/love_app/chat/sync")
async def love_chat_sync(
    query: str,
    conversation_id: str,
    love_app: LoveApp = Depends(get_love_app)
):
    return await love_app.do_chat(query, conversation_id)
```

**收益：**
- 更好的可测试性
- 更清晰的依赖关系
- 更符合 FastAPI 最佳实践

---

#### 9.1.2 配置管理

**当前问题：**
- 环境变量分散在多个文件中
- 缺少配置验证

**改进方案：**
```python
# 使用 pydantic-settings 统一管理
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    dashscope_api_key: str
    jwt_secret_key: str
    pexels_api_key: str
    love_model: str = "qwen3.5-plus"
    health_model: str = "qwen3.5-plus-2026-02-15"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

**使用方式：**
```python
# 在任何模块中导入
from app.core.config import settings

chat_client = DashScopeChatClient(model=settings.love_model)
```

**收益：**
- 配置集中管理
- 类型安全
- 自动验证

---

#### 9.1.3 模块边界

**当前问题：**
- Controller 直接调用 App 类
- Service 层职责不清晰

**改进方案：**
```
Controller 层（仅处理 HTTP 请求/响应）
    ↓
Service 层（业务逻辑编排）
    ↓
Repository 层（数据访问）
    ↓
Model 层（领域模型）
```

**示例：**
```python
# app/service/love_service.py
class LoveService:
    def __init__(self, chat_client: ChatClient):
        self.chat_client = chat_client
    
    async def chat(self, query: str, conversation_id: str) -> dict:
        # 业务逻辑编排
        messages = self._get_conversation_history(conversation_id)
        response = await self.chat_client.invoke(query)
        self._save_conversation(conversation_id, query, response)
        return {"answer": response.content}

# app/controller/ai_controller.py
@router.get("/love_app/chat/sync")
async def love_chat_sync(
    query: str,
    conversation_id: str,
    love_service: LoveService = Depends(get_love_service)
):
    return await love_service.chat(query, conversation_id)
```

---

### 9.2 可测试性改进

#### 9.2.1 Mock ChatClient

**当前问题：**
- 测试依赖真实 API 调用
- 测试成本高

**改进方案：**
```python
# tests/mocks/mock_chat_client.py
class MockChatClient(ChatClient):
    def __init__(self, responses: List[str] = None):
        self.responses = responses or ["Mock response"]
        self.call_count = 0
    
    def invoke(self, prompt: str) -> ChatResponse:
        response = self.responses[self.call_count % len(self.responses)]
        self.call_count += 1
        return ChatResponse(content=response, raw=None)
```

**测试用例：**
```python
# tests/test_love_app.py
def test_love_chat():
    mock_client = MockChatClient(responses=["我爱你"])
    love_app = LoveApp(chat_client=mock_client)
    
    result = asyncio.run(love_app.do_chat("你好", "test"))
    
    assert result["answer"] == "我爱你"
    assert mock_client.call_count == 1
```

---

#### 9.2.2 Mock MCP 服务

```python
# tests/mocks/mock_mcp_server.py
from unittest.mock import AsyncMock

class MockMCPServer:
    def __init__(self):
        self.image_search = AsyncMock(return_value="https://mock.image.jpg")
```

---

#### 9.2.3 单元测试入口

**建议添加的测试文件：**
```
tests/
├── __init__.py
├── conftest.py                   # pytest 配置
├── test_agent/
│   ├── test_base_agent.py
│   ├── test_react_agent.py
│   └── test_yu_manus.py
├── test_controller/
│   ├── test_ai_controller.py
│   └── test_user_controller.py
├── test_rag/
│   ├── test_split.py
│   └── test_query_rewriter.py
├── test_service/
│   └── test_user_service.py
└── test_tools/
    ├── test_web_search_tool.py
    └── test_file_operation_tool.py
```

---

### 9.3 工程化改进

#### 9.3.1 CI/CD

**建议添加 GitHub Actions 工作流：**

```yaml
# .github/workflows/ci.yml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: 3.9
      - run: pip install -r requirements.txt
      - run: pytest tests/
  
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install black flake8 isort
      - run: black --check app/
      - run: flake8 app/
      - run: isort --check-only app/
```

---

#### 9.3.2 Type Hints

**当前问题：**
- 部分函数缺少类型注解

**改进建议：**
```python
# 添加完整的类型注解
from typing import List, Dict, Optional, AsyncGenerator

async def do_chat(
    self,
    query: str,
    conversation_id: str = "default"
) -> Dict[str, str]:
    ...

async def do_chat_sse(
    self,
    query: str,
    conversation_id: str = "default"
) -> AsyncGenerator[str, None]:
    ...
```

---

#### 9.3.3 日志规范

**当前问题：**
- 日志格式不统一
- 缺少结构化日志

**改进方案：**
```python
# app/core/logger.py
from loguru import logger
import sys

def setup_logger(log_level: str = "INFO"):
    logger.remove()
    logger.add(
        sys.stdout,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )
    logger.add(
        "logs/app.log",
        rotation="10 MB",
        retention="7 days",
        level="DEBUG"
    )
```

---

### 9.4 安全改进

#### 9.4.1 密钥管理

**当前问题：**
- API Key 硬编码在代码中（无法从代码中确认）
- 缺少密钥轮换机制

**改进建议：**
```bash
# 使用密钥管理服务（如 AWS Secrets Manager）
# 或使用 HashiCorp Vault
```

**环境变量加密：**
```bash
# 使用 dotenv-vault 加密.env 文件
npm install -g dotenv-vault
dotenv-vault init
```

---

#### 9.4.2 鉴权改进

**当前问题：**
- AI 对话接口没有认证（从代码中看到 `/api/ai/` 接口没有认证）

**改进建议：**
```python
# 为 AI 接口添加认证
@router.get("/love_app/chat/sync")
async def love_chat_sync(
    query: str,
    conversation_id: str,
    current_user: User = Depends(get_current_user)  # 添加认证
):
    ...
```

---

#### 9.4.3 CORS 配置

**当前问题：**
- 开发环境允许所有来源（`allow_origins=["*"]`）

**改进建议：**
```python
# 生产环境限制来源
if os.getenv("ENV") == "production":
    allow_origins = ["https://yourdomain.com"]
else:
    allow_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    ...
)
```

---

#### 9.4.4 输入验证

**改进建议：**
```python
# 添加输入验证
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    conversation_id: str = Field(default="default", max_length=50)
```

---

## 10. 快速上手（5 分钟）

### 10.1 最短路径从 0 到跑起来

#### 前提条件

- 已安装 Python 3.9+
- 已安装 Node.js 16+
- 已安装 MySQL 5.7+

#### 步骤 1：克隆项目（如果需要）

```bash
cd e:\yu-ai-agent\yu-ai-agent-py
```

#### 步骤 2：安装依赖

```bash
# 后端依赖
pip install -r requirements.txt

# 前端依赖
cd frontend
npm install
cd ..
```

#### 步骤 3：配置环境变量

```bash
# 创建.env 文件
notepad .env
```

**粘贴以下内容（替换为你的 API Key）：**
```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/yu_ai_agent
DASHSCOPE_API_KEY=sk-your-dashscope-api-key
JWT_SECRET_KEY=your-jwt-secret-key
PEXELS_API_KEY=your-pexels-api-key
```

#### 步骤 4：初始化数据库

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS yu_ai_agent CHARACTER SET utf8mb4;"

# 创建表
python -c "from app.db.base import Base, engine; Base.metadata.create_all(bind=engine)"
```

#### 步骤 5：启动后端

```bash
# 启动 FastAPI 服务
uvicorn app.main:app --host 0.0.0.0 --port 8122 --reload
```

**看到以下信息表示成功：**
```
INFO:     Uvicorn running on http://0.0.0.0:8122
INFO:     Application startup complete.
```

#### 步骤 6：启动前端（可选）

```bash
cd frontend
npm run dev
```

**访问地址：**
- 前端：http://localhost:5173
- API 文档：http://localhost:8122/docs

#### 步骤 7：测试功能

**测试健康检查：**
```bash
curl http://localhost:8122/api/health
```

**测试恋爱大师：**
```bash
curl "http://localhost:8122/api/ai/love_app/chat/sync?query=你好&conversation_id=test"
```

**测试健康大师：**
```bash
curl "http://localhost:8122/api/ai/health_app/chat/sync?query=如何保持健康&conversation_id=test"
```

---

### 10.2 常见坑点

#### 坑点 1：环境变量未生效

**解决方案：**
```bash
# 重启服务确保环境变量加载
# 关闭 uvicorn（Ctrl+C）
# 重新启动
uvicorn app.main:app --port 8122
```

#### 坑点 2：数据库连接失败

**解决方案：**
```bash
# 检查 MySQL 服务
net start MySQL

# 检查数据库是否存在
mysql -u root -p -e "SHOW DATABASES LIKE 'yu_ai_agent';"
```

#### 坑点 3：端口占用

**解决方案：**
```bash
# 查找占用端口的进程
netstat -ano | findstr :8122

# 杀死进程
taskkill /F /PID <PID>
```

#### 坑点 4：前端跨域错误

**解决方案：**
```bash
# 确保后端启动时配置了 CORS
# 或使用前端代理
cd frontend
# 修改 vite.config.js，添加 proxy 配置
npm run dev
```

---

### 10.3 下一步学习路径

1. **阅读源代码**
   - 从 `app/main.py` 开始
   - 理解请求处理流程
   - 学习 Agent 架构设计

2. **尝试修改功能**
   - 修改系统提示词
   - 添加新的工具
   - 调整模型参数

3. **运行测试**
   - 编写单元测试
   - 运行 pytest
   - 确保功能正常

4. **部署到生产**
   - 使用 Docker 容器化
   - 配置 Nginx 反向代理
   - 设置 HTTPS

---

## 附录 A：需要补充的信息

以下信息无法从代码中确认，需要项目所有者补充：

1. **测试目录结构**
   - 是否存在 `tests/` 目录？
   - 测试覆盖率如何？

2. **Docker 配置**
   - 是否存在 Dockerfile？
   - `docker-compose.yml` 的详细配置？

3. **环境变量示例文件**
   - 是否存在 `.env.example` 文件？

4. **日志配置**
   - 日志文件存储位置？
   - 日志轮转策略？

5. **RAG 知识库文档**
   - 文档存储路径？
   - 是否已有预置知识库？

6. **MCP 配置文件**
   - `app/mcp/config.yaml` 的详细内容？

7. **部署文档**
   - 是否有生产环境部署文档？
   - 是否有 Kubernetes 配置？

---

## 附录 B：关键文件索引

| 文件路径 | 功能 | 重要程度 |
|---------|------|---------|
| `app/main.py` | 应用入口 | ⭐⭐⭐⭐⭐ |
| `app/llm/chat_client.py` | LLM 调用 | ⭐⭐⭐⭐⭐ |
| `app/llm/model_config.py` | 模型配置 | ⭐⭐⭐⭐ |
| `app/agent/yu_manus.py` | 超级智能体 | ⭐⭐⭐⭐⭐ |
| `app/rag/split.py` | RAG 索引构建 | ⭐⭐⭐⭐ |
| `app/controller/ai_controller.py` | API 路由 | ⭐⭐⭐⭐⭐ |
| `app/app/love_app.py` | 恋爱大师 | ⭐⭐⭐⭐ |
| `app/service/user_service.py` | 用户服务 | ⭐⭐⭐ |
| `app/db/base.py` | 数据库配置 | ⭐⭐⭐⭐ |
| `frontend/src/api/index.js` | 前端 API 调用 | ⭐⭐⭐⭐ |

---

## 附录 C：常用命令速查

```bash
# 启动后端
uvicorn app.main:app --port 8122 --reload

# 启动前端
cd frontend && npm run dev

# 初始化数据库
python -c "from app.db.base import Base, engine; Base.metadata.create_all(bind=engine)"

# 运行测试
pytest tests/

# 代码格式化
black app/
isort app/
flake8 app/

# 查看依赖
pip list
pipdeptree

# Docker 操作
docker-compose up -d
docker-compose logs -f
docker-compose down
```

---

**文档版本：** v1.0  
**最后更新：** 2026-03-13  
**维护者：** Yu-AI-Agent 团队
