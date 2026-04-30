# 导入阿里云向量知识库指南

## 🎯 功能说明

将 `app/rag/data` 目录下的所有 PDF 文档导入到系统默认知识库，并使用**阿里云 DashScope 的 text-embedding-v2 模型**生成向量嵌入。

## 📋 前置条件

### 1. PostgreSQL 数据库

确保已安装并运行 PostgreSQL，且已创建数据库：

```bash
# 连接数据库
psql -U wgy -d postgres
```

### 2. 安装 pgvector 扩展

```sql
-- 在 PostgreSQL 中启用 pgvector
CREATE EXTENSION IF NOT EXISTS vector;
```

### 3. 安装 Python 依赖

```bash
pip install pgvector pdfplumber python-docx psycopg2-binary dashscope sqlalchemy
```

### 4. 配置阿里云 API Key

获取阿里云 DashScope API Key：https://dashscope.console.aliyun.com/apiKey

**设置环境变量：**

**Windows PowerShell:**
```powershell
$env:DASHSCOPE_API_KEY="sk-your-api-key"
```

**Linux/Mac:**
```bash
export DASHSCOPE_API_KEY="sk-your-api-key"
```

**或永久设置（Windows）:**
```cmd
setx DASHSCOPE_API_KEY "sk-your-api-key"
```

## 🚀 快速开始

### 步骤 1：初始化数据库表

```bash
# 执行初始化脚本
psql -U wgy -d postgres -f app/rag/init_database.sql
```

### 步骤 2：导入文档

```bash
# 运行导入脚本
python app/rag/import_documents_aliyun.py
```

## 📊 导入流程

```
1. 扫描 data 目录
   ↓
2. 提取 PDF 文本内容
   ↓
3. 切分成文本块（500 字符/块，重叠 50 字符）
   ↓
4. 调用阿里云 API 生成向量
   ↓
5. 保存到 PostgreSQL
   ↓
6. 完成统计
```

## 📁 数据结构

### knowledge_bases（知识库表）
- username: "system"（系统用户）
- name: "健康系统基础知识库"
- is_default: true

### documents（文档表）
包含所有导入的 PDF 文档：
- Herbal Medicine.pdf
- WHO guidelines.pdf
- 中药注射剂临床应用药物警戒指南.pdf
- 等 11 个权威文档

### document_chunks（文本块表）
每个文档被切分成多个文本块（约 500 字符/块）

### embeddings（向量表）
每个文本块对应一个 1536 维向量（阿里云生成）

## 🔍 验证导入结果

### 连接数据库

```bash
psql -U wgy -d postgres
```

### 查看知识库

```sql
SELECT * FROM knowledge_bases WHERE username = 'system';
```

### 查看文档列表

```sql
SELECT d.filename, d.file_type, d.file_size, d.status,
       COUNT(dc.id) as chunk_count
FROM documents d
JOIN document_chunks dc ON d.id = dc.document_id
JOIN knowledge_bases kb ON d.knowledge_base_id = kb.id
WHERE kb.username = 'system'
GROUP BY d.id, d.filename, d.file_type, d.file_size, d.status;
```

### 查看向量统计

```sql
SELECT COUNT(*) as total_embeddings
FROM embeddings e
JOIN document_chunks dc ON e.chunk_id = dc.id
JOIN documents d ON dc.document_id = d.id
JOIN knowledge_bases kb ON d.knowledge_base_id = kb.id
WHERE kb.username = 'system';
```

## 🎯 使用知识库

### Python 示例

```python
from app.rag.database import RAGDatabase, KnowledgeBase, Document, DocumentChunk, Embedding
from sqlalchemy import text
import dashscope

# 1. 初始化
rag_db = RAGDatabase()
session = rag_db.get_session()

# 2. 获取系统知识库
kb = session.query(KnowledgeBase).filter(
    KnowledgeBase.username == 'system',
    KnowledgeBase.is_default == True
).first()

print(f"知识库：{kb.name}")
print(f"文档数：{len(kb.documents)}")

# 3. 查询向量（相似度搜索）
query = "高血压如何治疗？"

# 生成查询向量
response = dashscope.TextEmbedding.call(
    model="text-embedding-v2",
    input=query,
    api_key="your-api-key"
)
query_vector = response.output['embeddings'][0]['embedding']

# 向量搜索
results = session.execute(
    text("""
    SELECT dc.content, d.filename, 
           (1 - (e.embedding <=> :query_vector)) as similarity
    FROM embeddings e
    JOIN document_chunks dc ON e.chunk_id = dc.id
    JOIN documents d ON dc.document_id = d.id
    JOIN knowledge_bases kb ON d.knowledge_base_id = kb.id
    WHERE kb.username = 'system' OR kb.is_default = true
    ORDER BY e.embedding <=> :query_vector
    LIMIT 5
    """),
    {"query_vector": query_vector}
).all()

# 显示结果
for result in results:
    print(f"\n相似度：{result.similarity:.4f}")
    print(f"来源：{result.filename}")
    print(f"内容：{result.content[:200]}...")
```

## 📊 向量模型信息

### 阿里云 text-embedding-v2

- **维度**: 1536 维
- **语言**: 支持中文、英文
- **最大输入**: 512 tokens
- **批量处理**: 支持一次最多 25 个文本
- **价格**: 约￥0.0007/千 tokens（2024 年价格）

### 性能优化

**批量生成**: 一次请求多个文本，减少 API 调用次数

**缓存机制**: 已生成的向量保存到数据库，避免重复生成

**异步处理**: 可以扩展为异步批量生成

## ⚠️ 注意事项

1. **API Key 安全**
   - 不要将 API Key 提交到代码仓库
   - 使用环境变量管理
   - 定期更换 API Key

2. **成本控制**
   - 每个文档约生成 10-50 个向量
   - 11 个文档预计消耗￥1-5 元
   - 可以设置预算告警

3. **错误处理**
   - 网络超时重试
   - API 限流处理
   - 失败文档记录日志

4. **数据备份**
   - 定期备份 PostgreSQL 数据库
   - 导出向量数据
   - 保留原始 PDF 文件

## 🔧 故障排除

### 问题 1：无法连接数据库

```bash
# 检查 PostgreSQL 服务
psql -U wgy -d postgres

# 检查 pgvector 扩展
\dx | grep vector
```

### 问题 2：向量生成失败

```bash
# 检查 API Key
echo $env:DASHSCOPE_API_KEY  # Windows
echo $DASHSCOPE_API_KEY      # Linux/Mac

# 测试 API
python -c "import dashscope; print(dashscope.TextEmbedding.call(model='text-embedding-v2', input='test', api_key='your-key'))"
```

### 问题 3：文档导入失败

```bash
# 检查 PDF 文件是否损坏
python -c "import pdfplumber; pdfplumber.open('app/rag/data/xxx.pdf')"

# 查看详细错误日志
python app/rag/import_documents_aliyun.py 2>&1 | tee import.log
```

## 📈 后续优化

1. **增量更新**: 只导入新文档，跳过已存在的
2. **定时同步**: 定期扫描 data 目录，自动导入新文档
3. **向量更新**: 支持重新生成向量（更换模型时）
4. **多知识库**: 支持用户创建个人知识库
5. **混合检索**: 结合语义搜索和关键词搜索

## 🎉 总结

通过本指南，你可以：
- ✅ 将 PDF 文档导入 PostgreSQL
- ✅ 使用阿里云生成 1536 维向量
- ✅ 构建健康领域的向量知识库
- ✅ 支持语义相似度搜索
- ✅ 为 RAG 应用提供知识基础

导入完成后，你的系统将拥有 11 个权威医学文档的知识库，支持智能问答和知识检索！
