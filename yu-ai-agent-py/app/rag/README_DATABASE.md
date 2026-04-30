# RAG 知识库数据库配置指南

## 📊 架构设计

### MySQL + PostgreSQL 混合架构

```
┌─────────────────┐         ┌─────────────────┐
│   MySQL         │         │   PostgreSQL    │
│   (用户系统)     │         │   (知识库系统)   │
├─────────────────┤         ├─────────────────┤
│ users           │◄───────►│ knowledge_bases │
│ - username (PK) │username │ - id            │
│ - password      │         │ - username (FK) │
│ - email         │         │ - name          │
│ - phone         │         │ - description   │
└─────────────────┘         ├─────────────────┤
                            │ documents       │
                            │ document_chunks │
                            │ embeddings      │
                            │ keywords        │
                            └─────────────────┘
```

## 🎯 关键设计决策

### 1. 使用 username 关联
- **MySQL 用户表**：`username` 是主键
- **PostgreSQL 知识库表**：`username` 是外键字段
- **优势**：
  - 无需在 MySQL 中创建额外的 ID 字段
  - 直接使用现有的 username 作为关联键
  - 保持用户系统的独立性

### 2. 表结构说明

#### knowledge_bases（知识库表）
| 字段 | 类型 | 说明 |
|-----|------|------|
| id | SERIAL | 主键 |
| **username** | VARCHAR(50) | **关联 MySQL 用户表** |
| name | VARCHAR(100) | 知识库名称 |
| description | TEXT | 知识库描述 |
| is_default | BOOLEAN | 是否为系统默认 |

#### documents（文档表）
| 字段 | 类型 | 说明 |
|-----|------|------|
| id | SERIAL | 主键 |
| knowledge_base_id | INTEGER | 外键 -> knowledge_bases.id |
| filename | VARCHAR(255) | 文件名 |
| filepath | VARCHAR(500) | 文件路径 |
| file_type | VARCHAR(50) | 文件类型 |
| file_size | BIGINT | 文件大小 |
| status | VARCHAR(20) | 处理状态 |

#### document_chunks（文档块表）
| 字段 | 类型 | 说明 |
|-----|------|------|
| id | SERIAL | 主键 |
| document_id | INTEGER | 外键 -> documents.id |
| chunk_index | INTEGER | 块索引 |
| content | TEXT | 块内容 |
| chunk_size | INTEGER | 块大小 |

#### embeddings（向量表）
| 字段 | 类型 | 说明 |
|-----|------|------|
| id | SERIAL | 主键 |
| chunk_id | INTEGER | 外键 -> document_chunks.id |
| **embedding** | **vector(1536)** | **1536 维向量** |

## 🚀 实施步骤

### 第一步：安装 pgvector 扩展

```bash
# 连接到 PostgreSQL
psql -U wgy -d postgres

# 启用 pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;
```

### 第二步：初始化数据库表

```bash
# 执行初始化脚本
psql -U wgy -d postgres -f app/rag/init_database.sql
```

### 第三步：验证表结构

```bash
# 连接数据库
psql -U wgy -d postgres

# 查看所有表
\dt

# 查看 knowledge_bases 表结构
\d knowledge_bases

# 查看默认知识库
SELECT * FROM knowledge_bases WHERE is_default = true;
```

## 💻 Python 使用示例

### 1. 安装依赖

```bash
pip install sqlalchemy pgvector psycopg2-binary
```

### 2. 初始化数据库

```python
from app.rag.database import RAGDatabase

# 创建数据库实例
rag_db = RAGDatabase()

# 初始化表结构
rag_db.init_db()
```

### 3. 创建知识库

```python
# 为用户创建知识库
kb = rag_db.create_knowledge_base(
    username="wgy",  # MySQL 用户表中的 username
    name="我的中医知识库",
    description="个人收藏的中医药资料",
    is_default=False
)

print(f"知识库 ID: {kb.id}")
print(f"知识库名称：{kb.name}")
```

### 4. 获取用户知识库

```python
# 获取用户的所有知识库（包括系统默认）
knowledge_bases = rag_db.get_user_knowledge_bases(username="wgy")

for kb in knowledge_bases:
    print(f"知识库：{kb.name}")
    print(f"是否默认：{kb.is_default}")
    print(f"文档数：{len(kb.documents)}")
```

### 5. 添加文档

```python
# 添加文档到知识库
doc = rag_db.add_document(
    kb_id=1,
    filename="Herbal Medicine.pdf",
    filepath="/path/to/file.pdf",
    file_type="pdf",
    file_size=1024000
)

print(f"文档 ID: {doc.id}")
print(f"状态：{doc.status}")
```

### 6. 更新文档状态

```python
# 文档处理完成后更新状态
rag_db.update_document_status(
    doc_id=1,
    status="completed",
    error_message=None
)
```

## 📁 目录结构

```
app/rag/
├── database.py              # 数据库配置和模型
├── init_database.sql        # 数据库初始化脚本
├── data/                    # 系统默认知识库文档
│   ├── Herbal Medicine.pdf
│   ├── WHO guidelines.pdf
│   └── ...
├── user_data/               # 用户上传的文档
│   └── {username}/
│       └── {kb_id}/
│           └── documents/
└── README_DATABASE.md       # 本文件
```

## 🔍 数据库查询示例

### 1. 查询用户的所有知识库

```sql
SELECT * FROM knowledge_bases 
WHERE username = 'wgy' OR is_default = true;
```

### 2. 查询知识库的文档统计

```sql
SELECT * FROM knowledge_base_stats 
WHERE username = 'wgy';
```

### 3. 相似度搜索

```sql
-- 使用存储的搜索函数
SELECT * FROM search_similar_chunks(
    '[0.1, 0.2, 0.3, ...]'::vector(1536),  -- 查询向量
    'wgy',  -- 用户名
    5  -- 返回数量
);
```

## 🎯 与现有系统集成

### 用户认证流程

```python
# 1. 用户登录（MySQL 验证）
from sqlalchemy import create_engine

mysql_engine = create_engine('mysql://user:pass@localhost/dbname')

# 验证用户名密码
user = session.query(User).filter(
    User.username == "wgy",
    User.password == hashed_password
).first()

if user:
    # 2. 获取用户的知识库（PostgreSQL）
    rag_db = RAGDatabase()
    knowledge_bases = rag_db.get_user_knowledge_bases(username=user.username)
    
    # 3. 使用知识库进行 RAG 检索
    # ...
```

### RAG 检索流程

```python
from app.rag.database import RAGDatabase
from sentence_transformers import SentenceTransformer

# 1. 初始化
rag_db = RAGDatabase()
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# 2. 用户提问
query = "高血压患者如何进行饮食管理？"

# 3. 生成查询向量
query_vector = model.encode(query)

# 4. 相似度搜索
session = rag_db.get_session()
results = session.execute(
    """
    SELECT content, filename, similarity
    FROM search_similar_chunks(:query_vector, :username, 5)
    """,
    {"query_vector": query_vector, "username": "wgy"}
).all()

# 5. 构建上下文
context = "\n".join([r.content for r in results])

# 6. 调用 LLM 生成答案
# ...
```

## 📊 系统默认知识库

### 初始化数据

系统会自动创建一个默认知识库：

```sql
INSERT INTO knowledge_bases (username, name, description, is_default) 
VALUES (
    'system',
    '健康系统基础知识库',
    '包含草药医学、运动生理学、WHO 指南、中医药等权威资料',
    TRUE
);
```

### 包含的文档

- Herbal Medicine.pdf（草药医学）
- Open-Textbook-of-Exercise-Physiology.pdf（运动生理学）
- WHO guidelines.pdf（WHO 指南）
- 中药注射剂临床应用药物警戒指南.pdf
- 全科医学.pdf
- 国家药典中药识别图鉴.pdf
- 等权威资料

### 使用方式

所有用户都可以访问系统默认知识库，无需额外配置。

## 🔧 性能优化

### 1. 向量索引

```sql
-- 创建 IVFFlat 索引（加速相似度搜索）
CREATE INDEX idx_embedding_vector ON embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### 2. 全文搜索索引

```sql
-- 创建全文搜索索引
CREATE INDEX idx_chunk_content ON document_chunks 
USING gin(to_tsvector('simple', content));
```

### 3. 批量处理

```python
# 批量添加文档块和向量
chunks_data = []
for i, chunk in enumerate(chunks):
    chunks_data.append({
        'document_id': doc_id,
        'chunk_index': i,
        'content': chunk.text,
        'chunk_size': len(chunk.text)
    })

session.bulk_insert_mappings(DocumentChunk, chunks_data)
session.commit()
```

## 🎉 总结

通过这套数据库配置：

1. ✅ **MySQL 存储用户**：利用现有的用户表
2. ✅ **PostgreSQL 存储知识库**：支持向量和全文搜索
3. ✅ **username 关联**：无需修改 MySQL 表结构
4. ✅ **系统默认知识库**：所有用户共享权威资料
5. ✅ **用户自定义知识库**：每个用户可创建多个知识库
6. ✅ **混合检索**：结合语义搜索和关键词搜索

为健康系统提供了强大的 RAG 基础架构！
