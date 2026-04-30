-- ========================================
-- 健康系统 RAG 知识库数据库初始化脚本
-- PostgreSQL + pgvector
-- ========================================

-- 1. 启用 pgvector 扩展
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. 创建知识库表
CREATE TABLE knowledge_bases (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,  -- 对应 MySQL 用户表的 username（主键）
    name VARCHAR(100) NOT NULL,
    description TEXT,
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX idx_kb_username ON knowledge_bases(username);
CREATE INDEX idx_kb_is_default ON knowledge_bases(is_default);

-- 添加注释
COMMENT ON TABLE knowledge_bases IS '知识库表';
COMMENT ON COLUMN knowledge_bases.username IS '关联 MySQL 用户表的 username（主键）';
COMMENT ON COLUMN knowledge_bases.is_default IS '是否为系统默认知识库';

-- 3. 创建文档表
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    knowledge_base_id INTEGER NOT NULL REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    filename VARCHAR(255) NOT NULL,
    filepath VARCHAR(500) NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    file_size BIGINT NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'uploaded',
    error_message TEXT,
    metadata JSONB DEFAULT '{}'::jsonb  -- 存储文档元数据
);

-- 创建索引
CREATE INDEX idx_doc_kb_id ON documents(knowledge_base_id);
CREATE INDEX idx_doc_status ON documents(status);
CREATE INDEX idx_doc_upload_date ON documents(upload_date);

-- 添加注释
COMMENT ON TABLE documents IS '文档表';
COMMENT ON COLUMN documents.metadata IS '文档元数据（JSON 格式）';

-- 4. 创建文档块表
CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    chunk_size INTEGER NOT NULL,
    start_index INTEGER NOT NULL,
    end_index INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX idx_chunk_doc_id ON document_chunks(document_id);
CREATE INDEX idx_chunk_index ON document_chunks(chunk_index);
CREATE INDEX idx_chunk_content ON document_chunks USING gin(to_tsvector('simple', content));  -- 全文搜索索引

-- 添加注释
COMMENT ON TABLE document_chunks IS '文档块表';
COMMENT ON COLUMN document_chunks.chunk_index IS '块在文档中的索引';

-- 5. 创建向量表（使用 pgvector）
CREATE TABLE embeddings (
    id SERIAL PRIMARY KEY,
    chunk_id INTEGER NOT NULL REFERENCES document_chunks(id) ON DELETE CASCADE,
    embedding vector(1536) NOT NULL,  -- 1536 维向量（OpenAI 等模型）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建向量索引（IVFFlat 索引，加速相似度搜索）
CREATE INDEX idx_embedding_vector ON embeddings USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- 添加注释
COMMENT ON TABLE embeddings IS '向量嵌入表';
COMMENT ON COLUMN embeddings.embedding IS '1536 维向量嵌入';

-- 6. 创建关键词表
CREATE TABLE keywords (
    id SERIAL PRIMARY KEY,
    chunk_id INTEGER NOT NULL REFERENCES document_chunks(id) ON DELETE CASCADE,
    keyword VARCHAR(100) NOT NULL,
    relevance FLOAT DEFAULT 0.0
);

-- 创建索引
CREATE INDEX idx_keyword_chunk_id ON keywords(chunk_id);
CREATE INDEX idx_keyword_keyword ON keywords(keyword);

-- 添加注释
COMMENT ON TABLE keywords IS '关键词表';
COMMENT ON COLUMN keywords.relevance IS '关键词相关度分数';

-- 7. 创建处理历史表
CREATE TABLE processing_history (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    action VARCHAR(50) NOT NULL,  -- upload, process, embed, delete
    status VARCHAR(20) NOT NULL,  -- success, failed
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX idx_history_doc_id ON processing_history(document_id);
CREATE INDEX idx_history_action ON processing_history(action);

-- 添加注释
COMMENT ON TABLE processing_history IS '文档处理历史表';

-- 8. 插入系统默认知识库
INSERT INTO knowledge_bases (username, name, description, is_default) 
VALUES (
    'system',  -- username='system' 表示系统默认
    '健康系统基础知识库',
    '包含草药医学、运动生理学、WHO 指南、中医药等权威资料',
    TRUE
);

-- 9. 创建视图：知识库统计
CREATE VIEW knowledge_base_stats AS
SELECT 
    kb.id,
    kb.name,
    kb.username,
    kb.is_default,
    COUNT(DISTINCT d.id) as document_count,
    COUNT(DISTINCT dc.id) as chunk_count,
    COUNT(DISTINCT e.id) as embedding_count,
    SUM(d.file_size) as total_size
FROM 
    knowledge_bases kb
LEFT JOIN 
    documents d ON kb.id = d.knowledge_base_id
LEFT JOIN 
    document_chunks dc ON d.id = dc.document_id
LEFT JOIN 
    embeddings e ON dc.id = e.chunk_id
GROUP BY 
    kb.id, kb.name, kb.username, kb.is_default;

-- 添加注释
COMMENT ON VIEW knowledge_base_stats IS '知识库统计视图';

-- 10. 创建函数：更新时间戳
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 11. 创建触发器：自动更新时间戳
CREATE TRIGGER update_kb_updated_at
    BEFORE UPDATE ON knowledge_bases
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- 12. 创建函数：相似度搜索
CREATE OR REPLACE FUNCTION search_similar_chunks(
    query_vector vector(1536),
    target_username VARCHAR(50),
    limit_count INTEGER DEFAULT 5
)
RETURNS TABLE (
    chunk_id INTEGER,
    content TEXT,
    filename VARCHAR,
    kb_name VARCHAR,
    similarity FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        dc.id,
        dc.content,
        d.filename,
        kb.name,
        (1 - (e.embedding <=> query_vector)) as similarity
    FROM 
        embeddings e
    JOIN 
        document_chunks dc ON e.chunk_id = dc.id
    JOIN 
        documents d ON dc.document_id = d.id
    JOIN 
        knowledge_bases kb ON d.knowledge_base_id = kb.id
    WHERE 
        kb.username = target_username OR kb.is_default = true
    ORDER BY 
        e.embedding <=> query_vector
    LIMIT 
        limit_count;
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION search_similar_chunks IS '相似度搜索函数';

-- ========================================
-- 初始化完成
-- ========================================

-- 显示表结构
\dt

-- 显示向量扩展
\dx vector

-- 显示默认知识库
SELECT * FROM knowledge_bases WHERE is_default = true;
