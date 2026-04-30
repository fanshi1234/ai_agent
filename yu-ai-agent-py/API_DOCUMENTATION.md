# API 接口文档

> Yu-AI-Agent 项目完整 API 接口规范

---

## 一、API 概览

### 1.1 基础信息

- **基础 URL:** `http://localhost:8122/api`
- **API 版本:** v1
- **认证方式:** JWT Token
- **数据格式:** JSON

### 1.2 接口分类

| 分类 | 前缀 | 说明 | 接口数 |
|------|------|------|--------|
| 用户认证 | `/user` | 用户注册、登录、管理 | 5 |
| AI 对话 | `/ai` | 恋爱/健康大师、智能体 | 7 |
| 知识库 | `/rag` | RAG 知识库管理 | 8 |
| 健康检查 | `/health` | 服务健康检查 | 2 |
| MCP 服务 | `/mcp` | MCP 服务集成 | 2 |

**总计:** 24 个接口

---

## 二、通用规范

### 2.1 请求头

```http
Content-Type: application/json
Authorization: Bearer <jwt_token>  # 需要认证的接口
```

### 2.2 响应格式

#### 成功响应

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": "2026-03-13T10:00:00Z"
}
```

#### 错误响应

```json
{
  "code": 400,
  "message": "Bad Request",
  "details": "具体错误信息",
  "timestamp": "2026-03-13T10:00:00Z"
}
```

### 2.3 错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 禁止访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 1001 | 用户不存在 |
| 1002 | 密码错误 |
| 2001 | 知识库不存在 |
| 2002 | 文档处理失败 |
| 3001 | AI 模型调用失败 |
| 3002 | 工具执行失败 |

---

## 三、用户认证接口

### 3.1 用户注册

**接口:** `POST /api/user/register`

**请求参数:**

```json
{
  "username": "string (3-20 位字母数字下划线，必需)",
  "password": "string (至少 6 位，必需)",
  "email": "string (邮箱格式，可选)",
  "phone": "string (手机号格式，可选)"
}
```

**请求示例:**

```json
{
  "username": "wgy",
  "password": "123456",
  "email": "wgy@example.com"
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "user_id": 1,
    "username": "wgy",
    "email": "wgy@example.com",
    "created_at": "2026-03-13T10:00:00Z"
  }
}
```

**错误情况:**
- 用户名已存在 (400)
- 密码长度不足 (400)
- 邮箱格式错误 (400)

---

### 3.2 用户登录

**接口:** `POST /api/user/login`

**请求参数:**

```json
{
  "username": "string (必需)",
  "password": "string (必需)"
}
```

**请求示例:**

```json
{
  "username": "wgy",
  "password": "123456"
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 1800,
    "user": {
      "id": 1,
      "username": "wgy",
      "email": "wgy@example.com"
    }
  }
}
```

**使用说明:**
- `access_token` 有效期 30 分钟
- 将 token 添加到请求头：`Authorization: Bearer <token>`

---

### 3.3 获取当前用户信息

**接口:** `GET /api/user/me`

**认证:** 需要 JWT Token

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "wgy",
    "email": "wgy@example.com",
    "phone": "13800138000",
    "is_active": true,
    "created_at": "2026-03-13T10:00:00Z",
    "updated_at": "2026-03-13T10:00:00Z"
  }
}
```

---

### 3.4 修改密码

**接口:** `POST /api/user/change-password`

**认证:** 需要 JWT Token

**请求参数:**

```json
{
  "username": "string (必需)",
  "old_password": "string (必需)",
  "new_password": "string (至少 6 位，必需)"
}
```

**请求示例:**

```json
{
  "username": "wgy",
  "old_password": "123456",
  "new_password": "newpassword123"
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "密码修改成功",
  "data": null
}
```

---

### 3.5 删除账户

**接口:** `DELETE /api/user/delete`

**认证:** 需要 JWT Token

**请求参数:**

```json
{
  "username": "string (必需)",
  "password": "string (必需，用于验证)"
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "账户已删除",
  "data": null
}
```

---

## 四、AI 对话接口

### 4.1 恋爱大师 - 同步对话

**接口:** `GET /api/ai/love_app/chat/sync`

**请求参数:**

```
query: string (必需，用户问题)
chat_id: string (可选，会话 ID，不提供则创建新会话)
```

**请求示例:**

```
GET /api/ai/love_app/chat/sync?message=我最近很烦恼，怎么办？&chat_id=12345
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "chat_id": "12345",
    "message": "理解您的烦恼。能具体说说是什么事情让您感到烦恼吗？",
    "model": "qwen3.5-plus",
    "usage": {
      "prompt_tokens": 50,
      "completion_tokens": 30,
      "total_tokens": 80
    }
  }
}
```

---

### 4.2 恋爱大师 - SSE 流式对话

**接口:** `GET /api/ai/love_app/chat/sse`

**请求参数:** 同上

**响应格式:** Server-Sent Events

**事件流示例:**

```
event: start
data: {"type": "start", "chat_id": "12345"}

event: chunk
data: {"type": "chunk", "content": "理解"}

event: chunk
data: {"type": "chunk", "content": "您的"}

event: chunk
data: {"type": "chunk", "content": "烦恼"}

event: end
data: {"type": "end", "total_tokens": 80}
```

**前端使用示例:**

```javascript
const eventSource = new EventSource(
  `${API_BASE}/api/ai/love_app/chat/sse?message=${encodeURIComponent(query)}`
);

eventSource.addEventListener('chunk', (event) => {
  const data = JSON.parse(event.data);
  appendToChat(data.content);
});

eventSource.addEventListener('end', (event) => {
  const data = JSON.parse(event.data);
  console.log('对话完成，总 token 数:', data.total_tokens);
});
```

---

### 4.3 清空对话记忆

**接口:** `POST /api/ai/love_app/chat/clear`

**请求参数:**

```json
{
  "chat_id": "string (必需)"
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "对话记忆已清空",
  "data": null
}
```

---

### 4.4 健康大师接口

健康大师接口与恋爱大师类似，路径不同：

- 同步对话：`GET /api/ai/health_app/chat/sync`
- SSE 对话：`GET /api/ai/health_app/chat/sse`
- 清空记忆：`POST /api/ai/health_app/chat/clear`

参数和响应格式相同。

---

### 4.5 超级智能体对话

**接口:** `GET /api/ai/manus/chat`

**请求参数:**

```
message: string (必需，任务描述)
```

**请求示例:**

```
GET /api/ai/manus/chat?message=帮我搜索最新的 AI 新闻
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": "task-12345",
    "status": "completed",
    "steps": [
      {
        "step": 1,
        "action": "thought",
        "content": "用户需要搜索 AI 新闻，我需要使用网络搜索工具"
      },
      {
        "step": 2,
        "action": "tool_call",
        "tool_name": "web_search",
        "tool_args": {"query": "最新 AI 新闻 2026"},
        "result": "找到 10 条相关新闻"
      },
      {
        "step": 3,
        "action": "final_answer",
        "content": "以下是最新的 AI 新闻：..."
      }
    ],
    "final_result": "以下是最新的 AI 新闻：..."
  }
}
```

---

## 五、RAG 知识库接口

### 5.1 创建知识库

**接口:** `POST /api/rag/knowledge-bases`

**认证:** 需要 JWT Token

**请求参数:**

```json
{
  "name": "string (必需，知识库名称)",
  "description": "string (可选，描述)",
  "is_default": "boolean (可选，是否默认知识库，默认 false)"
}
```

**请求示例:**

```json
{
  "name": "健康系统基础知识库",
  "description": "包含草药医学、运动生理学、WHO 指南等权威资料",
  "is_default": true
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "name": "健康系统基础知识库",
    "description": "包含草药医学、运动生理学、WHO 指南等权威资料",
    "username": "wgy",
    "is_default": true,
    "created_at": "2026-03-13T10:00:00Z",
    "document_count": 0,
    "total_chunks": 0
  }
}
```

---

### 5.2 获取知识库列表

**接口:** `GET /api/rag/knowledge-bases`

**认证:** 需要 JWT Token

**查询参数:**

```
page: integer (可选，页码，默认 1)
page_size: integer (可选，每页数量，默认 10)
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 5,
    "page": 1,
    "page_size": 10,
    "items": [
      {
        "id": 1,
        "name": "健康系统基础知识库",
        "description": "...",
        "document_count": 11,
        "total_chunks": 523
      },
      ...
    ]
  }
}
```

---

### 5.3 获取知识库详情

**接口:** `GET /api/rag/knowledge-bases/{kb_id}`

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "name": "健康系统基础知识库",
    "description": "...",
    "username": "wgy",
    "is_default": true,
    "created_at": "2026-03-13T10:00:00Z",
    "documents": [
      {
        "id": 1,
        "filename": "Herbal Medicine.pdf",
        "file_type": ".pdf",
        "file_size": 1024000,
        "upload_date": "2026-03-13T10:00:00Z",
        "status": "processed",
        "chunk_count": 45
      },
      ...
    ]
  }
}
```

---

### 5.4 更新知识库

**接口:** `PUT /api/rag/knowledge-bases/{kb_id}`

**请求参数:**

```json
{
  "name": "string (可选)",
  "description": "string (可选)",
  "is_default": "boolean (可选)"
}
```

---

### 5.5 删除知识库

**接口:** `DELETE /api/rag/knowledge-bases/{kb_id}`

**注意:** 级联删除所有文档和向量

---

### 5.6 上传文档

**接口:** `POST /api/rag/knowledge-bases/{kb_id}/documents`

**Content-Type:** `multipart/form-data`

**请求参数:**

```
file: File (必需，支持的格式：.pdf, .txt, .docx, .md)
```

**cURL 示例:**

```bash
curl -X POST \
  http://localhost:8122/api/rag/knowledge-bases/1/documents \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf"
```

**响应示例:**

```json
{
  "code": 200,
  "message": "文档上传成功",
  "data": {
    "document_id": 1,
    "filename": "document.pdf",
    "file_size": 1024000,
    "status": "processing",
    "message": "文档正在处理中，请稍后查看"
  }
}
```

---

### 5.7 获取文档列表

**接口:** `GET /api/rag/knowledge-bases/{kb_id}/documents`

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 11,
    "items": [
      {
        "id": 1,
        "filename": "Herbal Medicine.pdf",
        "file_type": ".pdf",
        "file_size": 1024000,
        "upload_date": "2026-03-13T10:00:00Z",
        "status": "processed",
        "chunk_count": 45,
        "vector_count": 45
      },
      ...
    ]
  }
}
```

---

### 5.8 删除文档

**接口:** `DELETE /api/rag/documents/{doc_id}`

**响应示例:**

```json
{
  "code": 200,
  "message": "文档已删除",
  "data": null
}
```

---

### 5.9 检索文档

**接口:** `POST /api/rag/knowledge-bases/{kb_id}/query`

**请求参数:**

```json
{
  "query": "string (必需，查询文本)",
  "top_k": "integer (可选，返回结果数量，默认 5)"
}
```

**请求示例:**

```json
{
  "query": "草药医学的基本原理",
  "top_k": 5
}
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "query": "草药医学的基本原理",
    "results": [
      {
        "chunk_id": 123,
        "content": "草药医学是基于天然植物药物的治疗方法...",
        "score": 0.95,
        "document": {
          "filename": "Herbal Medicine.pdf"
        },
        "metadata": {
          "page": 5
        }
      },
      ...
    ]
  }
}
```

---

## 六、健康检查接口

### 6.1 服务健康检查

**接口:** `GET /api/health`

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "status": "healthy",
    "timestamp": "2026-03-13T10:00:00Z",
    "services": {
      "database": "connected",
      "llm": "available"
    }
  }
}
```

---

### 6.2 Ping 测试

**接口:** `GET /api/ping`

**响应示例:**

```json
{
  "code": 200,
  "message": "pong"
}
```

---

## 七、MCP 服务接口

### 7.1 图片搜索

**接口:** `GET /api/mcp/image/search`

**请求参数:**

```
query: string (必需，搜索关键词)
num: integer (可选，结果数量，默认 10)
```

**请求示例:**

```
GET /api/mcp/image/search?query=健康饮食&num=10
```

**响应示例:**

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "query": "健康饮食",
    "results": [
      {
        "title": "健康饮食指南",
        "url": "https://example.com/image1.jpg",
        "thumbnail": "https://example.com/thumb1.jpg"
      },
      ...
    ]
  }
}
```

---

### 7.2 MCP 健康检查

**接口:** `GET /api/mcp/health`

**响应示例:**

```json
{
  "code": 200,
  "message": "MCP service is healthy",
  "data": {
    "status": "healthy",
    "port": 8127
  }
}
```

---

## 八、使用示例

### 8.1 完整对话流程

```javascript
// 1. 用户登录
const loginResponse = await fetch('/api/user/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'wgy',
    password: '123456'
  })
});

const { data: { access_token } } = await loginResponse.json();

// 2. 创建知识库
const kbResponse = await fetch('/api/rag/knowledge-bases', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${access_token}`
  },
  body: JSON.stringify({
    name: '我的知识库',
    description: '个人知识库'
  })
});

const { data: { id: kb_id } } = await kbResponse.json();

// 3. 上传文档
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const uploadResponse = await fetch(
  `/api/rag/knowledge-bases/${kb_id}/documents`,
  {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${access_token}` },
    body: formData
  }
);

// 4. SSE 对话
const eventSource = new EventSource(
  `${API_BASE}/api/ai/health_app/chat/sse?message=${encodeURIComponent('如何保持健康？')}`
);

eventSource.addEventListener('chunk', (event) => {
  const data = JSON.parse(event.data);
  console.log(data.content);
});
```

### 8.2 Python 示例

```python
import requests

# 登录
response = requests.post('http://localhost:8122/api/user/login', json={
    'username': 'wgy',
    'password': '123456'
})
token = response.json()['data']['access_token']

# 创建知识库
response = requests.post(
    'http://localhost:8122/api/rag/knowledge-bases',
    headers={'Authorization': f'Bearer {token}'},
    json={'name': '测试知识库'}
)
kb_id = response.json()['data']['id']

# 检索
response = requests.post(
    f'http://localhost:8122/api/rag/knowledge-bases/{kb_id}/query',
    headers={'Authorization': f'Bearer {token}'},
    json={'query': '健康饮食', 'top_k': 5}
)
results = response.json()['data']['results']
```

---

## 九、API 版本历史

| 版本 | 日期 | 变更说明 |
|------|------|---------|
| v1.0 | 2026-03-13 | 初始版本，包含所有核心接口 |

---

**文档版本:** v1.0  
**创建时间:** 2026-03-13  
**最后更新:** 2026-03-13
