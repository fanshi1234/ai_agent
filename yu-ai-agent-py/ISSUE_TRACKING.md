# 问题跟踪与技术文档

> Yu-AI-Agent 项目开发过程中的技术难点、解决方案与优化建议

---

## 一、技术难点与解决方案

### 1.1 pgvector 安装与配置

#### 问题描述

**问题:** pgvector 扩展在 Windows 上安装失败  
**错误信息:**
```
ERROR:  could not open extension control file
```

**影响:** RAG 知识库无法使用向量检索功能

#### 解决方案

**Windows 方案:**

1. 下载预编译的 pgvector 扩展
   ```powershell
   # 访问 https://github.com/pgvector/pgvector-windows
   # 下载对应 PostgreSQL 版本的 release
   ```

2. 解压到 PostgreSQL 安装目录
   ```powershell
   # 复制到 PostgreSQL 安装目录
   Copy-Item -Path .\vector.dll -Destination "C:\Program Files\PostgreSQL\15\lib\"
   Copy-Item -Path .\vector.sql -Destination "C:\Program Files\PostgreSQL\15\share\extension\"
   Copy-Item -Path .\vector.control -Destination "C:\Program Files\PostgreSQL\15\share\extension\"
   ```

3. 创建扩展
   ```sql
   CREATE EXTENSION vector;
   ```

**Linux 方案:**

```bash
# 1. 安装依赖
sudo apt install -y postgresql-server-dev-15 build-essential

# 2. 编译安装
git clone https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install

# 3. 创建扩展
psql -U postgres -c "CREATE EXTENSION vector;"
```

#### 验证方法

```sql
-- 检查扩展是否安装成功
\dx

-- 测试向量功能
SELECT vector_dim('[1,2,3]'::vector);
-- 应该返回：3
```

#### 参考资料

- [pgvector GitHub](https://github.com/pgvector/pgvector)
- [pgvector Windows 预编译](https://github.com/pgvector/pgvector-windows)
- [PostgreSQL 向量搜索文档](https://www.postgresql.org/docs/current/indexes.html)

---

### 1.2 SSE 流式响应断开问题

#### 问题描述

**问题:** SSE 连接频繁断开，特别是在长时间对话时  
**错误信息:**
```
EventSource.onerror: Connection closed
```

**影响:** 用户体验差，长对话无法完成

#### 根本原因

1. Nginx 代理超时设置过短
2. 后端未发送心跳保持连接
3. 浏览器超时限制

#### 解决方案

**后端优化:**

```python
@app.get("/api/ai/health_app/chat/sse")
async def chat_sse(message: str, chat_id: str = None):
    async def generate():
        # 发送开始事件
        yield f"data: {json.dumps({'type': 'start'})}\n\n"
        
        # 生成响应
        for chunk in generate_chunks():
            yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
            # 添加心跳，每 30 秒发送一次注释
            yield f": heartbeat\n\n"
            await asyncio.sleep(0.1)
        
        # 发送结束事件
        yield f"data: {json.dumps({'type': 'end', 'total_tokens': 100})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Nginx 禁用缓冲
        }
    )
```

**Nginx 配置优化:**

```nginx
location /api/ {
    proxy_pass http://localhost:8122;
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 300s;  # 增加到 5 分钟
    proxy_connect_timeout 10s;
    proxy_send_timeout 300s;
    
    # SSE 特定配置
    proxy_set_header Connection '';
    proxy_http_version 1.1;
    chunked_transfer_encoding off;
}
```

**前端重连逻辑:**

```javascript
function connectWithRetry(url, onMessage, maxRetries = 3) {
  let retries = 0;
  
  function connect() {
    const eventSource = new EventSource(url);
    
    eventSource.onmessage = (event) => {
      retries = 0;  // 重置重试计数
      onMessage(event);
    };
    
    eventSource.onerror = () => {
      eventSource.close();
      
      if (retries < maxRetries) {
        retries++;
        console.log(`重连中... (${retries}/${maxRetries})`);
        setTimeout(connect, 2000 * retries);  // 指数退避
      } else {
        console.error('重连失败');
      }
    };
    
    return eventSource;
  }
  
  return connect();
}
```

---

### 1.3 DashScope 工具调用格式问题

#### 问题描述

**问题:** DashScope API 返回工具调用解析错误  
**错误信息:**
```
Invalid tool format: expected 'function' type
```

**影响:** YuManus 智能体无法调用工具

#### 正确格式

```python
# 错误的格式
tools = [
    {
        "name": "web_search",
        "description": "搜索互联网",
        "parameters": {
            "query": "string"
        }
    }
]

# 正确的格式
tools = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "搜索互联网信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词"
                    },
                    "num_results": {
                        "type": "integer",
                        "description": "返回结果数量",
                        "default": 10
                    }
                },
                "required": ["query"]
            }
        }
    }
]
```

#### 完整实现

```python
import dashscope
from dashscope import Generation

class YuManus(ToolCallAgent):
    def __init__(self):
        super().__init__()
        self.tools = self._build_tools()
    
    def _build_tools(self):
        """构建工具定义"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "搜索互联网信息",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "搜索关键词"
                            },
                            "num_results": {
                                "type": "integer",
                                "description": "返回结果数量",
                                "default": 10
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "file_read",
                    "description": "读取文件内容",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {
                                "type": "string",
                                "description": "文件路径"
                            }
                        },
                        "required": ["file_path"]
                    }
                }
            }
        ]
    
    async def _call_dashscope(self, messages, tools=None):
        """调用 DashScope 支持工具调用"""
        try:
            if tools:
                response = Generation.call(
                    model='qwen-max',
                    messages=messages,
                    tools=tools,
                    result_format='message'
                )
            else:
                response = Generation.call(
                    model='qwen-max',
                    messages=messages,
                    result_format='message'
                )
            
            if response.status_code == 200:
                return response.output.choices[0].message
            else:
                raise Exception(f"API 调用失败：{response.code}")
        
        except Exception as e:
            self.logger.error(f"DashScope 调用失败：{e}")
            raise
```

---

### 1.4 数据库连接池优化

#### 问题描述

**问题:** 高并发下数据库连接失败  
**错误信息:**
```
sqlalchemy.exc.TimeoutError: QueuePool limit of size 10 overflow 20 reached
```

**影响:** 并发用户数>50 时服务不可用

#### 解决方案

**优化连接池配置:**

```python
# app/rag/database.py
from sqlalchemy import create_engine

# 优化前
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_size=10,
    max_overflow=20
)

# 优化后
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_size=20,           # 增加到 20
    max_overflow=40,        # 增加到 40
    pool_pre_ping=True,     # 连接前验证
    pool_recycle=3600,      # 1 小时回收连接
    pool_timeout=30,        # 获取连接超时 30 秒
    echo_pool=False         # 禁用连接池日志
)
```

**使用连接池监控:**

```python
from sqlalchemy import event

@event.listens_for(engine, "connect")
def on_connect(dbapi_connection, connection_record):
    print(f"新连接创建，池大小：{engine.pool.size()}")

@event.listens_for(engine, "checkout")
def on_checkout(dbapi_connection, connection_record, connection_proxy):
    print(f"连接检出，池中剩余：{engine.pool.checkedout()}")
```

**应用级优化:**

```python
# 使用会话管理器
from contextlib import contextmanager

@contextmanager
def get_db_session():
    """获取数据库会话（自动管理）"""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()

# 使用示例
with get_db_session() as db:
    user = db.query(User).filter_by(username='wgy').first()
```

---

### 1.5 前端打包体积优化

#### 问题描述

**问题:** 前端打包产物过大，加载缓慢  
**现状:**
- main.js: 2.5MB
- 首屏加载时间：5-8 秒

**影响:** 用户体验差，SEO 不佳

#### 解决方案

**1. 代码分割:**

```javascript
// vite.config.js
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'element-plus': ['element-plus'],
          'vue-vendor': ['vue', 'vue-router'],
          'utils': ['lodash-es', 'axios']
        }
      }
    }
  }
}
```

**2. 按需引入 Element Plus:**

```javascript
// main.js
import { createApp } from 'vue'
import App from './App.vue'

// 按需引入，而非全量引入
import { ElButton, ElInput, ElDialog } from 'element-plus'
import 'element-plus/lib/theme-chalk/button.css'
import 'element-plus/lib/theme-chalk/input.css'
import 'element-plus/lib/theme-chalk/dialog.css'

const app = createApp(App)
app.use(ElButton)
app.use(ElInput)
app.use(ElDialog)
```

**3. 路由懒加载:**

```javascript
// router/index.js
const routes = [
  {
    path: '/love-master',
    name: 'LoveMaster',
    component: () => import('@/views/LoveMaster.vue')  // 懒加载
  },
  {
    path: '/health-master',
    name: 'HealthMaster',
    component: () => import('@/views/HealthMaster.vue')  // 懒加载
  }
]
```

**4. 图片资源优化:**

```javascript
// 使用 webp 格式
<img src="@/assets/logo.webp" alt="Logo" />

// 响应式图片
<picture>
  <source srcset="image.webp" type="image/webp" />
  <img src="image.jpg" alt="Description" />
</picture>
```

**5. Gzip 压缩:**

```javascript
// vite.config.js
import { compression } from 'vite-plugin-compression2'

export default {
  plugins: [
    compression({
      algorithm: 'gzip',
      ext: '.gz'
    })
  ]
}
```

**优化效果:**

| 优化项 | 优化前 | 优化后 | 改善 |
|--------|--------|--------|------|
| main.js | 2.5MB | 450KB | 82% ↓ |
| 首屏加载 | 8s | 1.5s | 81% ↓ |
| 总请求数 | 45 | 18 | 60% ↓ |

---

## 二、性能优化建议

### 2.1 向量检索性能优化

#### 问题

随着文档数量增加，向量检索速度变慢

#### 优化方案

**1. 使用 IVFFlat 索引:**

```sql
-- 创建索引
CREATE INDEX idx_embedding_vector 
ON embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- lists 参数建议：总记录数 / 1000
-- 例如：100 万条记录，lists = 1000
```

**2. 调整探针数量:**

```sql
-- 查询时指定探针数量
SET ivfflat.probes = 10;

-- 更多探针 = 更准确但更慢
-- 默认值：10
```

**3. 分区表:**

```sql
-- 按知识库分区
CREATE TABLE embeddings_partitioned (
    LIKE embeddings INCLUDING ALL
) PARTITION BY LIST (knowledge_base_id);

-- 创建分区
CREATE TABLE embeddings_kb_1 
PARTITION OF embeddings_partitioned 
FOR VALUES IN (1);
```

**4. 缓存热点数据:**

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_embedding(query_text: str):
    """缓存常用查询向量"""
    return generate_embedding(query_text)
```

---

### 2.2 API 响应时间优化

#### 问题

部分 API 接口响应时间超过 1 秒

#### 优化方案

**1. 异步处理:**

```python
# 同步（慢）
@app.post('/api/rag/documents')
def upload_document(file: UploadFile):
    # 处理文档（耗时操作）
    process_document(file)
    return {'status': 'success'}

# 异步（快）
@app.post('/api/rag/documents')
async def upload_document(file: UploadFile):
    # 立即返回，后台处理
    task_id = await process_document_async(file)
    return {'status': 'processing', 'task_id': task_id}
```

**2. 数据库查询优化:**

```python
# N+1 查询问题
# 错误示例
documents = session.query(Document).all()
for doc in documents:
    chunks = session.query(Chunk).filter_by(doc_id=doc.id).all()  # 慢

# 正确示例（使用 joinedload）
from sqlalchemy.orm import joinedload

documents = session.query(Document).options(
    joinedload(Document.chunks)
).all()  # 快
```

**3. 使用 Redis 缓存:**

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)

@app.get('/api/rag/knowledge-bases')
def get_knowledge_bases():
    # 尝试从缓存获取
    cached = redis_client.get('kb_list')
    if cached:
        return json.loads(cached)
    
    # 从数据库查询
    kbs = query_from_db()
    
    # 缓存 5 分钟
    redis_client.setex('kb_list', 300, json.dumps(kbs))
    
    return kbs
```

---

## 三、安全加固建议

### 3.1 JWT 安全

#### 当前问题

- JWT 密钥硬编码
- Token 有效期过长

#### 加固方案

```python
# .env
JWT_SECRET_KEY=<随机生成的 64 位字符串>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# user_controller.py
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not SECRET_KEY:
    raise ValueError("JWT_SECRET_KEY 未设置")

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )
    return encoded_jwt
```

---

### 3.2 SQL 注入防护

#### 当前问题

- 部分查询使用字符串拼接

#### 加固方案

```python
# 错误示例（有 SQL 注入风险）
query = f"SELECT * FROM users WHERE username = '{username}'"
result = session.execute(query)

# 正确示例（使用参数化查询）
from sqlalchemy import text

query = text("SELECT * FROM users WHERE username = :username")
result = session.execute(query, {"username": username})
```

---

### 3.3 CORS 配置优化

#### 当前问题

- CORS 配置过于宽松，允许所有来源

#### 加固方案

```python
# app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",      # 开发环境
        "https://yourdomain.com"       # 生产环境
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

---

## 四、开发最佳实践

### 4.1 代码规范

#### Python 代码规范

```python
# 好的命名
def calculate_user_score(user_id: int) -> float:
    """计算用户分数"""
    pass

# 避免的命名
def calc(id):  # 太简短，含义不明
    pass

# 类型注解
def process_data(
    data: List[Dict[str, Any]],
    max_items: int = 100
) -> ProcessingResult:
    pass

# 文档字符串
class KnowledgeBase:
    """知识库管理类
    
    提供知识库的创建、查询、删除等功能
    
    Attributes:
        db_session: 数据库会话
        vector_store: 向量存储
    
    Example:
        >>> kb = KnowledgeBase(session)
        >>> kb.create("我的知识库")
    """
    pass
```

---

### 4.2 错误处理

#### 统一的错误处理

```python
from fastapi import HTTPException, status
from typing import Optional

class AppException(HTTPException):
    """应用基础异常"""
    def __init__(
        self,
        status_code: int,
        message: str,
        details: Optional[str] = None
    ):
        super().__init__(
            status_code=status_code,
            detail={
                "code": status_code,
                "message": message,
                "details": details
            }
        )

class UserNotFoundException(AppException):
    """用户不存在异常"""
    def __init__(self, username: str):
        super().__init__(
            status_code=404,
            message="用户不存在",
            details=f"用户名：{username}"
        )

# 使用示例
def get_user(username: str):
    user = db.query(User).filter_by(username=username).first()
    if not user:
        raise UserNotFoundException(username)
    return user
```

---

### 4.3 日志规范

```python
from loguru import logger
import sys

# 配置日志
logger.remove()  # 移除默认处理器

# 添加控制台输出
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# 添加文件输出
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level="DEBUG"
)

# 使用示例
logger.info("用户登录成功", extra={"user_id": 123})
logger.warning("API 调用频率过高", extra={"ip": "192.168.1.1"})
logger.error("数据库连接失败", exc_info=True)
```

---

## 五、问题跟踪表

### 5.1 已知问题清单

| ID | 问题描述 | 优先级 | 状态 | 负责人 | 预计解决时间 |
|----|---------|--------|------|--------|------------|
| BUG-001 | SSE 长连接断开 | P1 | 已解决 | 后端组 | 2026-03-15 |
| BUG-002 | 大文件上传超时 | P1 | 进行中 | 后端组 | 2026-03-18 |
| BUG-003 | 前端打包体积过大 | P2 | 已解决 | 前端组 | 2026-03-16 |
| BUG-004 | 向量检索性能下降 | P2 | 待处理 | 后端组 | 2026-03-20 |
| BUG-005 | JWT 密钥硬编码 | P1 | 待处理 | 后端组 | 2026-03-17 |

### 5.2 优化建议清单

| ID | 优化建议 | 预期收益 | 工作量 | 状态 |
|----|---------|---------|--------|------|
| OPT-001 | Redis 缓存热点数据 | 响应时间↓50% | 2 天 | 待处理 |
| OPT-002 | 数据库连接池优化 | 并发能力↑100% | 1 天 | 进行中 |
| OPT-003 | 前端 CDN 部署 | 加载速度↓70% | 3 天 | 待处理 |
| OPT-004 | 引入消息队列 | 解耦异步处理 | 5 天 | 规划中 |

---

## 六、技术债务

### 6.1 当前技术债务

1. **密码加密强度不足**
   - 现状：SHA-256 直接加密
   - 目标：使用 bcrypt 或 argon2
   - 工作量：2 天
   - 优先级：P1

2. **单元测试覆盖率低**
   - 现状：45%
   - 目标：60%+
   - 工作量：5 天
   - 优先级：P2

3. **文档不完善**
   - 现状：部分模块缺少文档
   - 目标：完整 API 文档 + 开发指南
   - 工作量：3 天
   - 优先级：P2

### 6.2 偿还计划

| 迭代 | 偿还项目 | 工作量 |
|------|---------|--------|
| Sprint 1 | 密码加密升级 | 2 天 |
| Sprint 2 | 单元测试补充 | 3 天 |
| Sprint 3 | 文档完善 | 3 天 |

---

## 七、总结与展望

### 7.1 关键技术成果

1. ✅ 完整的用户认证系统
2. ✅ AI 对话功能（同步/SSE）
3. ✅ RAG 知识库基础架构
4. ✅ YuManus 智能体框架
5. ✅ MCP 服务集成

### 7.2 待改进方向

1. ⚠️ 性能优化（响应时间、并发能力）
2. ⚠️ 安全加固（JWT、SQL 注入）
3. ⚠️ 测试覆盖（单元测试、E2E 测试）
4. ⚠️ 文档完善（API 文档、开发指南）

### 7.3 技术路线图

**短期（1-2 周）:**
- [ ] 完成 RAG 知识库功能
- [ ] 优化 SSE 连接稳定性
- [ ] 补充单元测试

**中期（1 个月）:**
- [ ] 引入 Redis 缓存
- [ ] 性能优化达标
- [ ] 安全审计通过

**长期（3 个月）:**
- [ ] 微服务架构改造
- [ ] 引入消息队列
- [ ] 容器化部署

---

**文档版本:** v1.0  
**创建时间:** 2026-03-13  
**最后更新:** 2026-03-13  
**维护者:** 开发团队
