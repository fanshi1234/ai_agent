# Yu-AI-Agent 项目开发规划与任务梳理

> 基于功能审计的全面开发规划，包括任务分解、优先级排序、API 规范、测试计划

---

## 一、功能审计总结

### 1.1 已实现功能清单 ✅

#### 后端 API 接口（15+ 个）

| 模块 | 接口路径 | 方法 | 状态 |
|------|---------|------|------|
| **用户认证** | POST /api/user/register | POST | ✅ 完成 |
|  | POST /api/user/login | POST | ✅ 完成 |
|  | DELETE /api/user/delete | DELETE | ✅ 完成 |
|  | GET /api/user/me | GET | ✅ 完成 |
|  | POST /api/user/change-password | POST | ✅ 完成 |
| **AI 对话** | GET /api/ai/love_app/chat/sync | GET | ✅ 完成 |
|  | GET /api/ai/love_app/chat/sse | GET | ✅ 完成 |
|  | POST /api/ai/love_app/chat/clear | POST | ✅ 完成 |
|  | GET /api/ai/health_app/chat/sync | GET | ✅ 完成 |
|  | GET /api/ai/health_app/chat/sse | GET | ✅ 完成 |
|  | POST /api/ai/health_app/chat/clear | POST | ✅ 完成 |
|  | GET /api/ai/manus/chat | GET | 🟡 部分完成 |
| **健康检查** | GET /api/health | GET | ✅ 完成 |
|  | GET /api/ping | GET | ✅ 完成 |
| **MCP 服务** | GET /api/mcp/image/search | GET | ✅ 完成 |
|  | GET /api/mcp/health | GET | ✅ 完成 |

#### 前端页面（4 个核心页面）

| 页面 | 路由 | 功能 | 状态 |
|------|------|------|------|
| 首页 | `/` | 应用导航 | ✅ 完成 |
| 认证页 | `/auth` | 登录/注册 | ✅ 完成 |
| 恋爱大师 | `/love-master` | AI 恋爱咨询 | ✅ 完成 |
| 健康大师 | `/health-master` | AI 健康咨询 | ✅ 完成 |

#### 核心模块

| 模块 | 功能 | 状态 |
|------|------|------|
| **用户系统** | 完整的用户认证与管理 | ✅ 完成 |
| **AI 对话** | 同步/SSE 流式对话 | ✅ 完成 |
| **基础 Agent** | BaseAgent、ToolCallAgent | ✅ 完成 |
| **RAG 数据库** | PostgreSQL + pgvector 模型 | ✅ 完成 |
| **MCP 服务** | 图片搜索服务 | ✅ 完成 |

---

### 1.2 未实现功能清单 ⚠️

| 功能模块 | 优先级 | 预计工作量 | 依赖关系 |
|---------|--------|-----------|---------|
| **RAG 知识库完整功能** | P0 | 5 天 | 需要 AI 模型集成 |
| **YuManus 智能体完善** | P0 | 3 天 | 需要 DashScope SDK |
| **工具调用深度集成** | P1 | 4 天 | 依赖 RAG 完成 |
| **MCP 服务扩展** | P1 | 3 天 | 无 |
| **前端配置面板功能** | P1 | 4 天 | 依赖后端 API |
| **报告生成功能** | P2 | 2 天 | 无 |
| **查询重写优化** | P2 | 2 天 | 需要 AI 模型 |
| **单元测试覆盖** | P2 | 5 天 | 依赖功能完成 |

---

## 二、开发任务分解

### 2.1 RAG 知识库完整功能（P0 - 最高优先级）

#### 任务 2.1.1：后端 API 开发

**任务 ID：** RAG-BE-001  
**功能：** 知识库管理 API  
**预计工时：** 2 天  
**负责人：** 后端开发

**接口列表：**

```yaml
# 创建知识库
POST /api/rag/knowledge-bases
Request:
  {
    "name": "string",
    "description": "string",
    "is_default": false
  }
Response:
  {
    "id": 1,
    "name": "string",
    "description": "string",
    "username": "wgy",
    "is_default": false,
    "created_at": "2026-03-13T10:00:00Z"
  }

# 获取用户知识库列表
GET /api/rag/knowledge-bases
Response:
  {
    "total": 5,
    "items": [...]
  }

# 获取知识库详情
GET /api/rag/knowledge-bases/{kb_id}

# 更新知识库
PUT /api/rag/knowledge-bases/{kb_id}

# 删除知识库
DELETE /api/rag/knowledge-bases/{kb_id}

# 添加文档到知识库
POST /api/rag/knowledge-bases/{kb_id}/documents
Content-Type: multipart/form-data
FormData:
  - file: File

# 获取文档列表
GET /api/rag/knowledge-bases/{kb_id}/documents

# 删除文档
DELETE /api/rag/documents/{doc_id}

# 检索文档
POST /api/rag/knowledge-bases/{kb_id}/query
Request:
  {
    "query": "string",
    "top_k": 5
  }
Response:
  {
    "results": [
      {
        "content": "string",
        "score": 0.95,
        "metadata": {}
      }
    ]
  }
```

**核心代码文件：**
- `app/controller/rag_controller.py` (新建)
- `app/service/rag_service.py` (新建)
- `app/rag/database.py` (增强)

**实现思路：**

```python
# app/service/rag_service.py
class RAGService:
    def __init__(self, db_session):
        self.db = db_session
        self.vector_store = VectorStore()
    
    async def create_knowledge_base(self, user_id: str, name: str, description: str):
        """创建知识库"""
        kb = KnowledgeBase(
            username=user_id,
            name=name,
            description=description
        )
        self.db.add(kb)
        self.db.commit()
        return kb
    
    async def upload_document(self, kb_id: int, file: UploadFile):
        """上传文档并生成向量"""
        # 1. 保存文件
        # 2. 提取文本（PDF/TXT/DOCX）
        # 3. 文本切分
        # 4. 调用阿里云 API 生成向量
        # 5. 存储到 PostgreSQL
        pass
    
    async def query(self, kb_id: int, query: str, top_k: int = 5):
        """检索相关文档"""
        # 1. 生成查询向量
        # 2. 向量相似度搜索
        # 3. 返回结果
        pass
```

---

#### 任务 2.1.2：前端 UI 组件开发

**任务 ID：** RAG-FE-001  
**功能：** 知识库管理界面  
**预计工时：** 2 天  
**负责人：** 前端开发

**组件列表：**

```
frontend/src/views/
├── KnowledgeBase/
│   ├── Index.vue          # 知识库列表页
│   ├── Detail.vue         # 知识库详情页
│   ├── Create.vue         # 创建知识库
│   └── components/
│       ├── DocumentList.vue    # 文档列表
│       ├── DocumentUpload.vue  # 文档上传
│       └── QueryPanel.vue      # 检索面板
```

**UI 原型：**

```vue
<!-- KnowledgeBase/Index.vue -->
<template>
  <div class="knowledge-base-container">
    <el-header>
      <h2>我的知识库</h2>
      <el-button type="primary" @click="showCreateDialog">
        + 新建知识库
      </el-button>
    </el-header>
    
    <el-main>
      <el-row :gutter="20">
        <el-col :span="8" v-for="kb in knowledgeBases" :key="kb.id">
          <el-card shadow="hover">
            <h3>{{ kb.name }}</h3>
            <p>{{ kb.description }}</p>
            <div class="stats">
              <span>{{ kb.document_count }} 个文档</span>
              <span>{{ kb.total_chunks }} 个文本块</span>
            </div>
            <div class="actions">
              <el-button size="small" @click="viewDetail(kb.id)">
                查看详情
              </el-button>
              <el-button size="small" type="danger" @click="deleteKB(kb.id)">
                删除
              </el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-main>
  </div>
</template>
```

---

### 2.2 YuManus 智能体完善（P0）

#### 任务 2.2.1：DashScope SDK 集成

**任务 ID：** YUMANUS-BE-001  
**功能：** 完善 YuManus 的 AI 调用能力  
**预计工时：** 1.5 天  
**负责人：** 后端开发

**当前问题：**
```python
# app/agent/yu_manus.py#L113-L141
def _call_dashscope(self, messages, tools=None):
    # TODO: 需要集成 DashScope SDK
    pass
```

**实现方案：**

```python
import dashscope
from dashscope import Generation

class YuManus(ToolCallAgent):
    def _call_dashscope(self, messages, tools=None):
        """调用阿里云 DashScope 支持工具调用"""
        try:
            if tools:
                # 支持工具调用的模式
                response = Generation.call(
                    model='qwen-max',
                    messages=messages,
                    tools=tools,
                    result_format='message'
                )
            else:
                # 普通对话模式
                response = Generation.call(
                    model='qwen-max',
                    messages=messages,
                    result_format='message'
                )
            
            # 解析响应
            if response.status_code == 200:
                return response.output.choices[0].message
            else:
                raise Exception(f"API 调用失败：{response.code}")
        
        except Exception as e:
            self.logger.error(f"DashScope 调用失败：{e}")
            raise
```

---

### 2.3 工具调用深度集成（P1）

#### 任务 2.3.1：工具注册与发现

**任务 ID：** TOOL-BE-001  
**功能：** 工具注册中心  
**预计工时：** 1 天  

**实现方案：**

```python
# app/tools/tool_registry.py
from typing import Dict, Callable, List
from pydantic import BaseModel, Field

class ToolDefinition(BaseModel):
    name: str
    description: str
    parameters: dict
    handler: Callable

class ToolRegistry:
    _instance = None
    _tools: Dict[str, ToolDefinition] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register(self, name: str, description: str, parameters: dict):
        """装饰器：注册工具"""
        def decorator(func: Callable):
            self._tools[name] = ToolDefinition(
                name=name,
                description=description,
                parameters=parameters,
                handler=func
            )
            return func
        return decorator
    
    def get_tool(self, name: str) -> ToolDefinition:
        return self._tools.get(name)
    
    def get_all_tools(self) -> List[ToolDefinition]:
        return list(self._tools.values())

# 使用示例
tool_registry = ToolRegistry()

@tool_registry.register(
    name="web_search",
    description="搜索互联网信息",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "搜索关键词"},
            "num_results": {"type": "integer", "description": "返回结果数量"}
        },
        "required": ["query"]
    }
)
async def web_search(query: str, num_results: int = 10):
    """搜索互联网"""
    # 实现搜索逻辑
    pass
```

---

### 2.4 前端配置面板功能（P1）

#### 任务 2.4.1：提示词模板管理

**任务 ID：** CONFIG-FE-001  
**功能：** 提示词模板编辑与优化  
**预计工时：** 1.5 天  

**组件实现：**

```vue
<!-- components/PromptTemplate.vue -->
<template>
  <div class="prompt-template">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="模板" name="template">
        <el-select v-model="selectedTemplate" @change="loadTemplate">
          <el-option label="默认模板" value="default" />
          <el-option label="专业版" value="pro" />
        </el-select>
        
        <el-input
          v-model="prompt"
          type="textarea"
          :rows="10"
          placeholder="请输入系统提示词"
        />
        
        <div class="variables">
          <h4>变量列表</h4>
          <el-tag
            v-for="variable in variables"
            :key="variable.name"
            closable
          >
            ${{ variable.name }}
          </el-tag>
          <el-button size="small" @click="addVariable">
            + 添加变量
          </el-button>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="优化" name="optimization">
        <el-button type="primary" @click="optimizePrompt">
          AI 优化提示词
        </el-button>
        <div class="optimization-history">
          <h4>优化历史</h4>
          <!-- 优化历史记录 -->
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script>
export default {
  data() {
    return {
      activeTab: 'template',
      selectedTemplate: 'default',
      prompt: '',
      variables: []
    }
  },
  methods: {
    async optimizePrompt() {
      const response = await this.$api.optimizePrompt({
        prompt: this.prompt
      })
      this.prompt = response.optimized_prompt
    }
  }
}
</script>
```

---

### 2.5 MCP 服务扩展（P1）

#### 任务 2.5.1：新增 MCP 服务

**任务 ID：** MCP-BE-001  
**功能：** 地图服务集成  
**预计工时：** 1.5 天  

**实现方案：**

```python
# app/mcp/map_service.py
from fastapi import APIRouter
import httpx

router = APIRouter(prefix="/api/mcp/map", tags=["MCP-Map"])

@router.get("/search")
async def search_location(query: str):
    """搜索地点"""
    api_key = os.getenv("MAP_API_KEY")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "https://api.map.com/search",
            params={"query": query, "key": api_key}
        )
        return response.json()

@router.get("/route")
async def get_route(origin: str, destination: str):
    """获取路线"""
    pass
```

---

### 2.6 报告生成功能（P2）

#### 任务 2.6.1：PDF 报告生成

**任务 ID：** REPORT-BE-001  
**功能：** 生成结构化 PDF 报告  
**预计工时：** 1 天  

**实现方案：**

```python
# app/tools/pdf_generation_tool.py
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

class PDFGenerationTool:
    def generate_love_report(self, chat_history: list, user_profile: dict):
        """生成恋爱咨询报告"""
        doc = SimpleDocTemplate("love_report.pdf", pagesize=A4)
        elements = []
        
        # 标题
        styles = getSampleStyleSheet()
        title = Paragraph("恋爱咨询报告", styles['Title1'])
        elements.append(title)
        
        # 用户信息
        user_info = [
            ["用户名", user_profile.get("username", "")],
            ["情感状态", user_profile.get("relationship_status", "")],
            ["咨询次数", str(len(chat_history))]
        ]
        table = Table(user_info)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        
        # 分析结果
        # ...
        
        doc.build(elements)
```

---

## 三、开发优先级与时间规划

### 3.1 迭代计划（总计 4 周）

#### 第一周：RAG 知识库核心功能

| 天数 | 任务 | 负责人 | 交付物 |
|------|------|--------|--------|
| Day 1-2 | RAG-BE-001: 知识库管理 API | 后端 | API 接口完成 |
| Day 3-4 | RAG-FE-001: 知识库管理界面 | 前端 | UI 组件完成 |
| Day 5 | 联调测试 | 前后端 | 可运行的知识库管理 |

#### 第二周：YuManus 与工具集成

| 天数 | 任务 | 负责人 | 交付物 |
|------|------|--------|--------|
| Day 1-2 | YUMANUS-BE-001: DashScope 集成 | 后端 | YuManus 可运行 |
| Day 3-4 | TOOL-BE-001: 工具注册中心 | 后端 | 工具调用框架 |
| Day 5 | 集成测试 | 后端 | 智能体执行测试 |

#### 第三周：前端增强

| 天数 | 任务 | 负责人 | 交付物 |
|------|------|--------|--------|
| Day 1-2 | CONFIG-FE-001: 配置面板 | 前端 | 提示词编辑功能 |
| Day 3 | MCP-FE-001: MCP 服务管理 | 前端 | MCP 配置界面 |
| Day 4-5 | 整体 UI 优化 | 前端 | 用户体验提升 |

#### 第四周：测试与优化

| 天数 | 任务 | 负责人 | 交付物 |
|------|------|--------|--------|
| Day 1-2 | 单元测试编写 | 后端 | 测试覆盖率>60% |
| Day 3 | 性能优化 | 后端 | 响应时间<500ms |
| Day 4 | 文档完善 | 全员 | 完整文档 |
| Day 5 | 验收测试 | 全员 | 上线准备 |

---

### 3.2 里程碑

| 里程碑 | 时间 | 验收标准 |
|--------|------|---------|
| M1: RAG 功能可用 | Week 1 | 可上传文档、检索问答 |
| M2: YuManus 可运行 | Week 2 | 可自主执行简单任务 |
| M3: 前端完整 | Week 3 | 所有配置功能可用 |
| M4: 上线准备 | Week 4 | 测试通过、文档完整 |

---

## 四、前后端数据交互协议

### 4.1 API 接口规范

#### 4.1.1 通用响应格式

```typescript
// 成功响应
interface SuccessResponse<T> {
  code: 200
  message: "success"
  data: T
  timestamp: string
}

// 错误响应
interface ErrorResponse {
  code: number  // 错误码
  message: string  // 错误信息
  details?: string  // 详细信息
  timestamp: string
}

// 分页响应
interface PaginatedResponse<T> {
  code: 200
  message: "success"
  data: {
    total: number
    page: number
    page_size: number
    items: T[]
  }
  timestamp: string
}
```

#### 4.1.2 错误码定义

```typescript
enum ErrorCode {
  // 通用错误
  SUCCESS = 200,
  BAD_REQUEST = 400,
  UNAUTHORIZED = 401,
  FORBIDDEN = 403,
  NOT_FOUND = 404,
  INTERNAL_ERROR = 500,
  
  // 业务错误
  USER_NOT_FOUND = 1001,
  INVALID_CREDENTIALS = 1002,
  KNOWLEDGE_BASE_NOT_FOUND = 2001,
  DOCUMENT_PROCESSING_FAILED = 2002,
  AI_MODEL_ERROR = 3001,
  TOOL_EXECUTION_FAILED = 3002
}
```

---

### 4.2 SSE 流式对话协议

#### 4.2.1 连接建立

```javascript
// 前端连接
const eventSource = new EventSource(
  `${API_BASE}/api/ai/health_app/chat/sse?message=${encodeURIComponent(query)}&chat_id=${chatId}`
)

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data)
  // data.type: 'start' | 'chunk' | 'end' | 'error'
}
```

#### 4.2.2 消息格式

```typescript
// 后端发送
interface SSEMessage {
  type: 'start' | 'chunk' | 'end' | 'error'
  data: {
    content?: string  // chunk 类型时有
    chat_id?: string
    step?: number
    total_steps?: number
  }
  timestamp: string
}
```

---

### 4.3 WebSocket 协议（预留）

```typescript
// 未来扩展：WebSocket 实时通信
interface WSMessage {
  type: 'chat' | 'tool_call' | 'progress'
  payload: any
  sequence: number
}
```

---

## 五、开发环境配置

### 5.1 本地开发环境搭建

#### 5.1.1 后端环境

```bash
# 1. 克隆项目
git clone <repository-url>
cd yu-ai-agent-py

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装开发工具
pip install pytest black flake8 isort mypy

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入必要配置

# 6. 初始化数据库
python app/db/init_db.py

# 7. 启动服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8122
```

#### 5.1.2 前端环境

```bash
cd frontend

# 1. 安装依赖
npm install

# 2. 配置开发服务器
# 编辑 frontend/.env.development
VITE_API_BASE_URL=http://localhost:8122/api

# 3. 启动开发服务器
npm run dev

# 4. 构建生产版本
npm run build
```

#### 5.1.3 数据库环境

```bash
# PostgreSQL (RAG 知识库)
# 1. 安装 PostgreSQL 14+
# 2. 安装 pgvector 扩展
# 3. 运行初始化脚本
psql -U wgy -d postgres -f app/rag/init_database.sql

# MySQL (用户系统)
# 1. 安装 MySQL 8.0+
# 2. 运行初始化脚本
mysql -u wgy -p < app/db/init.sql
```

---

### 5.2 代码规范

#### 5.2.1 Python 代码规范

```python
# .flake8
[flake8]
max-line-length = 100
exclude = .git,__pycache__,venv
ignore = E203, W503

# .isort.cfg
[settings]
line_length = 100
multi_line_output = 3
include_trailing_comma = True
force_grid_wrap = 0
use_parentheses = True
ensure_newline_before_comments = True

# 命名规范
# - 变量/函数：snake_case
# - 类：PascalCase
# - 常量：UPPER_CASE
# - 私有方法/变量：_prefix
```

#### 5.2.2 前端代码规范

```javascript
// .eslintrc.cjs
module.exports = {
  root: true,
  env: {
    browser: true,
    es2021: true,
    node: true
  },
  extends: [
    'eslint:recommended',
    'plugin:vue/vue3-recommended'
  ],
  rules: {
    'vue/multi-word-component-names': 'off',
    'no-console': process.env.NODE_ENV === 'production' ? 'warn' : 'off'
  }
}

// 命名规范
// - 组件：PascalCase
// - 变量/函数：camelCase
// - 常量：UPPER_CASE
// - 文件：PascalCase (组件) / camelCase (工具)
```

---

### 5.3 版本控制策略

#### 5.3.1 Git 分支模型

```
main (生产环境)
  ↑
develop (开发环境)
  ↑
feature/* (功能分支)
  ↑
bugfix/* (修复分支)
```

#### 5.3.2 Commit 规范

```bash
# Commit 格式
<type>(<scope>): <subject>

# type 类型
feat: 新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式
refactor: 重构
test: 测试
chore: 构建/工具

# 示例
feat(rag): 添加知识库管理 API
fix(auth): 修复 JWT 认证 bug
docs(readme): 更新启动说明
```

---

### 5.4 测试流程

#### 5.4.1 单元测试

```python
# tests/test_user_service.py
import pytest
from app.service.user_service import UserService

@pytest.fixture
def db_session():
    # 测试数据库会话
    pass

def test_create_user(db_session):
    user_service = UserService(db_session)
    user = user_service.create_user(
        username="test",
        password="123456"
    )
    assert user.username == "test"
    assert user.id is not None
```

#### 5.4.2 前端测试

```javascript
// tests/unit/UserAuth.test.js
import { mount } from '@vue/test-utils'
import Auth from '@/views/Auth.vue'

describe('UserAuth', () => {
  it('should login successfully', async () => {
    const wrapper = mount(Auth)
    await wrapper.find('input[type="text"]').setValue('wgy')
    await wrapper.find('input[type="password"]').setValue('123456')
    await wrapper.find('button[type="submit"]').trigger('click')
    
    expect(wrapper.emitted('login')).toBeTruthy()
  })
})
```

#### 5.4.3 运行测试

```bash
# 后端测试
pytest tests/ --cov=app --cov-report=html

# 前端测试
npm run test:unit
```

---

## 六、功能模块开发文档

### 6.1 RAG 知识库模块

#### 6.1.1 实现思路

1. **文档上传流程：**
   - 接收文件 → 保存临时文件 → 提取文本 → 文本切分 → 生成向量 → 存储数据库 → 清理临时文件

2. **检索流程：**
   - 接收查询 → 生成查询向量 → 向量相似度搜索 → 重排序 → 返回结果

3. **关键词增强：**
   - 使用 AI 模型提取查询关键词 → 结合向量检索 → 提升检索精度

#### 6.1.2 核心算法

```python
# 文本切分算法
def chunk_text(text, chunk_size=500, overlap=50):
    """智能文本切分"""
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # 尝试在句子边界切分
        for sep in ['。', '！', '？', '.', '!', '?', '\n']:
            last_sep = text.rfind(sep, start, end)
            if last_sep > start + chunk_size * 0.5:
                end = last_sep + 1
                break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
    
    return chunks

# 向量检索算法
def vector_search(query_embedding, chunks, top_k=5):
    """向量相似度搜索"""
    # 使用 pgvector 的余弦相似度
    similarity = cosine_similarity(query_embedding, chunks)
    top_indices = np.argsort(similarity)[-top_k:][::-1]
    return [chunks[i] for i in top_indices]
```

#### 6.1.3 测试用例

```python
def test_chunk_text():
    text = "第一段。第二段。第三段。" * 100
    chunks = chunk_text(text, chunk_size=200, overlap=20)
    assert len(chunks) > 0
    assert all(len(c) <= 250 for c in chunks)

def test_vector_search():
    # 模拟向量检索
    query = [0.1] * 1536
    chunks = [[0.1 + i*0.01] * 1536 for i in range(10)]
    results = vector_search(query, chunks, top_k=3)
    assert len(results) == 3
```

---

### 6.2 YuManus 智能体模块

#### 6.2.1 实现思路

1. **思考 - 行动循环：**
   - 接收任务 → 分析任务 → 规划步骤 → 执行工具 → 观察结果 → 调整策略 → 完成任务

2. **工具调用机制：**
   - 工具注册 → 工具发现 → 参数验证 → 执行工具 → 结果处理

#### 6.2.2 核心算法

```python
# Agent 执行循环
async def step(self, task: str) -> str:
    """单步执行"""
    # 1. 调用 LLM 决定下一步行动
    messages = self.build_messages(task)
    response = await self._call_llm(messages, tools=self.registered_tools)
    
    # 2. 解析响应
    if response.tool_calls:
        # 执行工具调用
        tool_result = await self.execute_tool(response.tool_calls)
        return f"工具执行结果：{tool_result}"
    else:
        # 返回最终答案
        return response.content

# 工具执行
async def execute_tool(self, tool_calls):
    """执行工具调用"""
    for tool_call in tool_calls:
        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)
        
        # 从注册表获取工具
        tool = self.tool_registry.get_tool(tool_name)
        
        # 执行工具
        result = await tool.handler(**tool_args)
        
        # 记录日志
        self.logger.info(f"工具 {tool_name} 执行完成")
    
    return result
```

---

## 七、联调计划

### 7.1 集成测试时间节点

| 阶段 | 时间 | 参与方 | 测试内容 |
|------|------|--------|---------|
| 第一轮联调 | Week 1 Day 5 | 前后端 | RAG 知识库管理 |
| 第二轮联调 | Week 2 Day 5 | 后端 | YuManus 智能体 |
| 第三轮联调 | Week 3 Day 5 | 前后端 | 完整用户流程 |
| 验收测试 | Week 4 Day 5 | 全员 | 全功能测试 |

### 7.2 验收标准

#### 7.2.1 功能验收

- [ ] 用户可以注册登录
- [ ] 用户可以创建知识库
- [ ] 用户可以上传文档
- [ ] 用户可以进行 AI 对话
- [ ] 用户可以使用知识库问答
- [ ] YuManus 可以执行简单任务

#### 7.2.2 性能验收

- [ ] API 响应时间 < 500ms
- [ ] SSE 首字时间 < 1s
- [ ] 向量检索时间 < 200ms
- [ ] 并发支持 > 100 QPS

#### 7.2.3 质量验收

- [ ] 单元测试覆盖率 > 60%
- [ ] 无严重 Bug
- [ ] 文档完整
- [ ] 代码符合规范

---

## 八、问题跟踪机制

### 8.1 技术难点记录

#### 难点 1：pgvector 安装与配置

**问题描述：** pgvector 扩展安装失败  
**解决方案：**
```bash
# Windows
# 使用预编译的扩展包
# https://github.com/pgvector/pgvector-windows

# Linux
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
make install
```

**参考资料：**
- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [PostgreSQL 向量搜索文档](https://www.postgresql.org/docs/current/indexes.html)

---

#### 难点 2：SSE 流式响应断开

**问题描述：** SSE 连接频繁断开  
**解决方案：**
```python
# 后端：添加心跳
@app.get("/api/ai/health_app/chat/sse")
async def chat_sse():
    async def generate():
        while True:
            # 发送数据
            yield f"data: {json.dumps(data)}\n\n"
            # 心跳
            yield f": heartbeat\n\n"
            await asyncio.sleep(30)
    
    return StreamingResponse(generate(), media_type="text/event-stream")
```

---

#### 难点 3：DashScope 工具调用格式

**问题描述：** DashScope 工具调用参数格式不匹配  
**解决方案：**
```python
# 正确的工具格式
tools = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "搜索互联网",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词"
                    }
                },
                "required": ["query"]
            }
        }
    }
]
```

---

### 8.2 优化建议

#### 优化 1：数据库连接池优化

```python
# 当前配置
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20
)

# 优化建议
engine = create_engine(
    DATABASE_URL,
    pool_size=20,  # 增加连接数
    max_overflow=40,
    pool_pre_ping=True,  # 连接前验证
    pool_recycle=3600  # 1 小时回收
)
```

#### 优化 2：向量检索性能

```python
# 添加索引
CREATE INDEX idx_embedding_vector 
ON embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

# 调整 lists 参数
# lists = 总记录数 / 1000
```

#### 优化 3：前端打包优化

```javascript
// vite.config.js
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'element-plus': ['element-plus'],
          'vue': ['vue', 'vue-router']
        }
      }
    }
  }
}
```

---

## 九、总结

### 9.1 开发任务总览

| 优先级 | 任务数 | 预计工时 | 完成时间 |
|--------|--------|---------|---------|
| P0 | 2 | 8 天 | Week 2 |
| P1 | 3 | 11 天 | Week 3 |
| P2 | 3 | 9 天 | Week 4 |
| **总计** | **8** | **28 天** | **4 周** |

### 9.2 资源需求

- **后端开发：** 1-2 人
- **前端开发：** 1 人
- **测试人员：** 0.5 人（兼职）
- **产品经理：** 0.5 人（兼职）

### 9.3 风险评估

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|---------|
| DashScope API 限流 | 中 | 高 | 申请更高配额、使用缓存 |
| pgvector 性能问题 | 低 | 中 | 优化索引、分表 |
| 前端兼容性问题 | 中 | 低 | 多浏览器测试 |
| 人员变动 | 低 | 高 | 文档完善、代码审查 |

---

**文档版本：** v1.0  
**创建时间：** 2026-03-13  
**最后更新：** 2026-03-13  
**维护者：** 开发团队
