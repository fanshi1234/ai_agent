#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
导入系统默认知识库文档（使用阿里云向量模型）
将 app/rag/data 目录下的所有 PDF 文档导入到系统默认知识库
使用阿里云 DashScope 的 text-embedding-v2 模型生成向量
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List
import dashscope
import json

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.rag.database import RAGDatabase, KnowledgeBase, Document, DocumentChunk, Embedding
from sqlalchemy import text


# ===================== 配置 =====================

# 数据目录
DATA_DIR = Path(__file__).parent / "data"

# 系统默认知识库配置
SYSTEM_USERNAME = "system"  # 系统用户
SYSTEM_KB_NAME = "健康系统基础知识库"
SYSTEM_KB_DESCRIPTION = "包含草药医学、运动生理学、WHO 指南、中医药等权威资料"

# 阿里云向量模型配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")  # 从环境变量获取
EMBEDDING_MODEL = "text-embedding-v2"  # 阿里云文本嵌入模型
EMBEDDING_DIMENSION = 1536  # 向量维度

# 支持的文档类型
SUPPORTED_FILE_TYPES = ['.pdf', '.txt', '.docx', '.md']

# 文本块配置
CHUNK_SIZE = 500  # 每块字符数
CHUNK_OVERLAP = 50  # 重叠字符数


# ===================== 阿里云向量服务 =====================

def get_embedding(text: str) -> List[float]:
    """
    使用阿里云 DashScope 获取文本向量
    
    Args:
        text: 输入文本
    
    Returns:
        向量列表（1536 维）
    """
    if not DASHSCOPE_API_KEY:
        raise ValueError("请设置 DASHSCOPE_API_KEY 环境变量")
    
    try:
        response = dashscope.TextEmbedding.call(
            model=EMBEDDING_MODEL,
            input=text,
            api_key=DASHSCOPE_API_KEY
        )
        
        if response.status_code == 200:
            # 返回向量
            embedding = response.output['embeddings'][0]['embedding']
            return embedding
        else:
            print(f"❌ 向量生成失败：{response.code} - {response.message}")
            return None
    
    except Exception as e:
        print(f"❌ 向量生成异常：{e}")
        return None


def batch_get_embeddings(texts: List[str]) -> List[List[float]]:
    """
    批量获取文本向量
    
    Args:
        texts: 文本列表
    
    Returns:
        向量列表
    """
    embeddings = []
    
    # 阿里云支持批量输入，一次最多 25 个文本
    batch_size = 25
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        
        try:
            response = dashscope.TextEmbedding.call(
                model=EMBEDDING_MODEL,
                input=batch,
                api_key=DASHSCOPE_API_KEY
            )
            
            if response.status_code == 200:
                for item in response.output['embeddings']:
                    embeddings.append(item['embedding'])
            else:
                print(f"❌ 批量向量生成失败：{response.code} - {response.message}")
                # 失败时返回 None 占位
                embeddings.extend([None] * len(batch))
        
        except Exception as e:
            print(f"❌ 批量向量生成异常：{e}")
            embeddings.extend([None] * len(batch))
    
    return embeddings


# ===================== 文档处理函数 =====================

def get_file_info(filepath: Path) -> dict:
    """获取文件信息"""
    stat = filepath.stat()
    return {
        'filename': filepath.name,
        'filepath': str(filepath.absolute()),
        'file_type': filepath.suffix.lower(),
        'file_size': stat.st_size,
        'upload_date': datetime.fromtimestamp(stat.st_mtime)
    }


def extract_text_from_pdf(filepath: str) -> str:
    """从 PDF 提取文本"""
    try:
        import pdfplumber
        text_content = []
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)
        return "\n".join(text_content)
    except ImportError:
        print(f"⚠️  未安装 PDF 解析库，请运行：pip install pdfplumber")
        return ""


def extract_text_from_txt(filepath: str) -> str:
    """从 TXT 提取文本"""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def extract_text_from_docx(filepath: str) -> str:
    """从 DOCX 提取文本"""
    try:
        from docx import Document
        doc = Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs if para.text])
    except ImportError:
        print(f"⚠️  未安装 python-docx")
        return ""


def extract_text(filepath: Path) -> str:
    """根据文件类型提取文本"""
    file_type = filepath.suffix.lower()
    
    if file_type == '.pdf':
        return extract_text_from_pdf(str(filepath))
    elif file_type == '.txt':
        return extract_text_from_txt(str(filepath))
    elif file_type == '.docx':
        return extract_text_from_docx(str(filepath))
    elif file_type == '.md':
        return extract_text_from_txt(str(filepath))
    else:
        return ""


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list:
    """将文本切分成块"""
    chunks = []
    start = 0
    text_length = len(text)
    
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]
        
        # 如果不是最后一块，尝试在句子边界处切断
        if end < text_length:
            # 查找最近的句子结束符
            for sep in ['。', '！', '？', '.', '!', '?', '\n']:
                last_sep = chunk.rfind(sep)
                if last_sep > chunk_size * 0.5:  # 至少在一半位置之后
                    chunk = chunk[:last_sep + 1]
                    break
        
        chunks.append(chunk.strip())
        start = end - overlap  # 重叠部分
    
    return chunks


# ===================== 主流程 =====================

def import_documents():
    """导入所有文档到系统默认知识库（使用阿里云向量）"""
    print("=" * 80)
    print("导入系统默认知识库文档（阿里云向量版）")
    print("=" * 80)
    print(f"📁 数据目录：{DATA_DIR}")
    print(f"👤 系统用户：{SYSTEM_USERNAME}")
    print(f"📚 知识库名称：{SYSTEM_KB_NAME}")
    print(f"🤖 向量模型：{EMBEDDING_MODEL} (阿里云 DashScope)")
    print(f"📏 向量维度：{EMBEDDING_DIMENSION}")
    print()
    
    # 检查 API Key
    if not DASHSCOPE_API_KEY:
        print("❌ 错误：请设置 DASHSCOPE_API_KEY 环境变量")
        print("   可以通过以下方式设置:")
        print("   - Windows PowerShell: $env:DASHSCOPE_API_KEY='your-api-key'")
        print("   - Linux/Mac: export DASHSCOPE_API_KEY='your-api-key'")
        return
    
    # 1. 初始化数据库
    rag_db = RAGDatabase()
    rag_db.init_db()
    
    # 2. 创建或获取系统默认知识库
    session = rag_db.get_session()
    try:
        kb = session.query(KnowledgeBase).filter(
            KnowledgeBase.username == SYSTEM_USERNAME,
            KnowledgeBase.name == SYSTEM_KB_NAME
        ).first()
        
        if not kb:
            print(f"📝 创建系统默认知识库...")
            kb = rag_db.create_knowledge_base(
                username=SYSTEM_USERNAME,
                name=SYSTEM_KB_NAME,
                description=SYSTEM_KB_DESCRIPTION,
                is_default=True
            )
        else:
            print(f"✅ 使用现有知识库：{kb.name} (ID: {kb.id})")
        
        # 3. 扫描数据目录
        print(f"\n🔍 扫描数据目录：{DATA_DIR}")
        files = [f for f in DATA_DIR.iterdir() if f.is_file() and f.suffix.lower() in SUPPORTED_FILE_TYPES]
        print(f"📄 找到 {len(files)} 个文档")
        print()
        
        # 4. 导入每个文档
        imported_count = 0
        failed_count = 0
        total_chunks = 0
        total_vectors = 0
        
        for filepath in files:
            print(f"{'='*80}")
            print(f"处理文档：{filepath.name}")
            print(f"{'-'*80}")
            
            try:
                # 获取文件信息
                file_info = get_file_info(filepath)
                print(f"📊 文件大小：{file_info['file_size'] / 1024:.2f} KB")
                print(f"📄 文件类型：{file_info['file_type']}")
                
                # 检查文档是否已存在
                existing_doc = session.query(Document).filter(
                    Document.knowledge_base_id == kb.id,
                    Document.filename == file_info['filename']
                ).first()
                
                if existing_doc:
                    print(f"⚠️  文档已存在，跳过：{file_info['filename']}")
                    imported_count += 1
                    continue
                
                # 提取文本
                print(f"📖 提取文本内容...")
                text_content = extract_text(filepath)
                
                if not text_content:
                    print(f"⚠️  无法提取文本，跳过：{filepath.name}")
                    failed_count += 1
                    continue
                
                print(f"✨ 提取到 {len(text_content)} 个字符")
                
                # 添加文档记录
                print(f"💾 保存文档记录...")
                doc = rag_db.add_document(
                    kb_id=kb.id,
                    filename=file_info['filename'],
                    filepath=file_info['filepath'],
                    file_type=file_info['file_type'],
                    file_size=file_info['file_size']
                )
                
                # 切分文本
                print(f"✂️  切分文本块...")
                chunks = chunk_text(text_content)
                print(f"📋 切分成 {len(chunks)} 个文本块")
                
                # 保存文本块
                print(f"💾 保存文本块...")
                chunk_objects = []
                for i, chunk_content in enumerate(chunks):
                    chunk = DocumentChunk(
                        document_id=doc.id,
                        chunk_index=i,
                        content=chunk_content,
                        chunk_size=len(chunk_content),
                        start_index=sum(len(c) for c in chunks[:i]),
                        end_index=sum(len(c) for c in chunks[:i+1])
                    )
                    session.add(chunk)
                    chunk_objects.append(chunk)
                
                session.commit()
                total_chunks += len(chunks)
                
                # 生成向量
                print(f"🤖 生成向量嵌入（阿里云）...")
                chunk_texts = [chunk.content for chunk in chunk_objects]
                embeddings_list = batch_get_embeddings(chunk_texts)
                
                # 保存向量
                print(f"💾 保存向量...")
                vector_count = 0
                for chunk_obj, embedding in zip(chunk_objects, embeddings_list):
                    if embedding:
                        vector = Embedding(
                            chunk_id=chunk_obj.id,
                            embedding=embedding
                        )
                        session.add(vector)
                        vector_count += 1
                
                session.commit()
                total_vectors += vector_count
                
                print(f"✅ 文档导入成功：{doc.filename}")
                print(f"   - 文本块数：{len(chunks)}")
                print(f"   - 向量数：{vector_count}/{len(chunks)}")
                imported_count += 1
                
            except Exception as e:
                session.rollback()
                print(f"❌ 导入失败：{e}")
                failed_count += 1
                import traceback
                traceback.print_exc()
        
        # 5. 统计结果
        print("\n" + "=" * 80)
        print("导入完成统计")
        print("=" * 80)
        print(f"📚 知识库：{kb.name}")
        print(f"📄 文档总数：{len(files)}")
        print(f"✅ 成功导入：{imported_count}")
        print(f"❌ 导入失败：{failed_count}")
        print(f"📋 文本块总数：{total_chunks}")
        print(f"🔢 向量总数：{total_vectors}")
        print(f"📊 向量生成率：{total_vectors/total_chunks*100:.1f}%")
        print()
        
        # 6. 显示知识库详情
        print("知识库详情:")
        print(f"  - ID: {kb.id}")
        print(f"  - 名称：{kb.name}")
        print(f"  - 用户：{kb.username}")
        print(f"  - 描述：{kb.description}")
        print(f"  - 是否默认：{kb.is_default}")
        print()
        
    finally:
        session.close()
    
    print("=" * 80)
    print("🎉 系统默认知识库导入完成！（使用阿里云向量）")
    print("=" * 80)
    
    if total_vectors < total_chunks:
        print("\n⚠️  警告：部分文本块未生成向量，请检查 DASHSCOPE_API_KEY 是否正确")


if __name__ == "__main__":
    import_documents()
