#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
RAG 知识库数据库配置
连接 PostgreSQL 存储知识库数据
"""

from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, ForeignKey, DateTime, JSON, BigInteger, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import os

# PostgreSQL 配置
POSTGRES_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'postgres',
    'user': 'wgy',
    'password': '641942'
}

# 构建数据库 URL
DATABASE_URL = f"postgresql://{POSTGRES_CONFIG['user']}:{POSTGRES_CONFIG['password']}@" \
               f"{POSTGRES_CONFIG['host']}:{POSTGRES_CONFIG['port']}/{POSTGRES_CONFIG['database']}"

# 创建引擎
engine = create_engine(
    DATABASE_URL,
    echo=False,  # 生产环境设为 False
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()


# ===================== 数据模型 =====================

class KnowledgeBase(Base):
    """知识库模型"""
    __tablename__ = 'knowledge_bases'
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, index=True)  # 对应 MySQL 用户表的 username（主键）
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_default = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    documents = relationship("Document", back_populates="knowledge_base", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<KnowledgeBase(id={self.id}, name='{self.name}', username='{self.username}')>"


class Document(Base):
    """文档模型"""
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True, index=True)
    knowledge_base_id = Column(Integer, ForeignKey('knowledge_bases.id', ondelete='CASCADE'), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    upload_date = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    status = Column(String(20), default='uploaded', index=True)
    error_message = Column(Text)
    doc_metadata = Column(JSON, default={})  # 改为 doc_metadata，避免与 SQLAlchemy 保留字冲突
    
    # 关系
    knowledge_base = relationship("KnowledgeBase", back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}', status='{self.status}')>"


class DocumentChunk(Base):
    """文档块模型"""
    __tablename__ = 'document_chunks'
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False, index=True)
    content = Column(Text, nullable=False)
    chunk_size = Column(Integer, nullable=False)
    start_index = Column(Integer, nullable=False)
    end_index = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关系
    document = relationship("Document", back_populates="chunks")
    embeddings = relationship("Embedding", back_populates="chunk", cascade="all, delete-orphan")
    keywords = relationship("Keyword", back_populates="chunk", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<DocumentChunk(id={self.id}, chunk_index={self.chunk_index})>"


class Embedding(Base):
    """向量嵌入模型"""
    __tablename__ = 'embeddings'
    
    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(Integer, ForeignKey('document_chunks.id', ondelete='CASCADE'), nullable=False, index=True)
    embedding = Column(Vector(1536), nullable=False)  # 1536 维向量
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关系
    chunk = relationship("DocumentChunk", back_populates="embeddings")
    
    def __repr__(self):
        return f"<Embedding(id={self.id}, chunk_id={self.chunk_id})>"


class Keyword(Base):
    """关键词模型"""
    __tablename__ = 'keywords'
    
    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(Integer, ForeignKey('document_chunks.id', ondelete='CASCADE'), nullable=False, index=True)
    keyword = Column(String(100), nullable=False, index=True)
    relevance = Column(Float, default=0.0)
    
    # 关系
    chunk = relationship("DocumentChunk", back_populates="keywords")
    
    def __repr__(self):
        return f"<Keyword(id={self.id}, keyword='{self.keyword}')>"


# ===================== 数据库操作类 =====================

class RAGDatabase:
    """RAG 数据库操作类"""
    
    def __init__(self):
        self.SessionLocal = SessionLocal
    
    def get_session(self):
        """获取数据库会话"""
        return self.SessionLocal()
    
    def init_db(self):
        """初始化数据库（创建所有表）"""
        Base.metadata.create_all(bind=engine)
        print("✅ PostgreSQL 数据库表创建成功！")
    
    def create_knowledge_base(self, username: str, name: str, description: str = None, is_default: bool = False):
        """创建知识库"""
        session = self.get_session()
        try:
            kb = KnowledgeBase(
                username=username,
                name=name,
                description=description,
                is_default=is_default
            )
            session.add(kb)
            session.commit()
            session.refresh(kb)
            print(f"✅ 知识库创建成功：{kb.name} (ID: {kb.id}, 用户：{kb.username})")
            return kb
        except Exception as e:
            session.rollback()
            print(f"❌ 创建知识库失败：{e}")
            raise
        finally:
            session.close()
    
    def get_user_knowledge_bases(self, username: str):
        """获取用户的所有知识库（包括默认知识库）"""
        session = self.get_session()
        try:
            knowledge_bases = session.query(KnowledgeBase).filter(
                (KnowledgeBase.username == username) | (KnowledgeBase.is_default == True)
            ).all()
            return knowledge_bases
        finally:
            session.close()
    
    def get_knowledge_base_by_id(self, kb_id: int, username: str = None):
        """根据 ID 获取知识库"""
        session = self.get_session()
        try:
            if username:
                kb = session.query(KnowledgeBase).filter(
                    (KnowledgeBase.id == kb_id) & 
                    ((KnowledgeBase.username == username) | (KnowledgeBase.is_default == True))
                ).first()
            else:
                kb = session.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
            return kb
        finally:
            session.close()
    
    def delete_knowledge_base(self, kb_id: int, username: str):
        """删除知识库（只允许删除自己的）"""
        session = self.get_session()
        try:
            kb = session.query(KnowledgeBase).filter(
                (KnowledgeBase.id == kb_id) & (KnowledgeBase.username == username)
            ).first()
            
            if not kb:
                raise ValueError("知识库不存在或无权删除")
            
            if kb.is_default:
                raise ValueError("不能删除系统默认知识库")
            
            session.delete(kb)
            session.commit()
            print(f"✅ 知识库删除成功：{kb.name}")
        except Exception as e:
            session.rollback()
            print(f"❌ 删除知识库失败：{e}")
            raise
        finally:
            session.close()
    
    def add_document(self, kb_id: int, filename: str, filepath: str, file_type: str, file_size: int):
        """添加文档"""
        session = self.get_session()
        try:
            doc = Document(
                knowledge_base_id=kb_id,
                filename=filename,
                filepath=filepath,
                file_type=file_type,
                file_size=file_size
            )
            session.add(doc)
            session.commit()
            session.refresh(doc)
            print(f"✅ 文档添加成功：{doc.filename} (ID: {doc.id})")
            return doc
        except Exception as e:
            session.rollback()
            print(f"❌ 添加文档失败：{e}")
            raise
        finally:
            session.close()
    
    def update_document_status(self, doc_id: int, status: str, error_message: str = None):
        """更新文档状态"""
        session = self.get_session()
        try:
            doc = session.query(Document).filter(Document.id == doc_id).first()
            if doc:
                doc.status = status
                if error_message:
                    doc.error_message = error_message
                session.commit()
                print(f"✅ 文档状态更新：{doc.filename} -> {status}")
        except Exception as e:
            session.rollback()
            print(f"❌ 更新文档状态失败：{e}")
            raise
        finally:
            session.close()
    
    def get_document_by_id(self, doc_id: int):
        """根据 ID 获取文档"""
        session = self.get_session()
        try:
            doc = session.query(Document).filter(Document.id == doc_id).first()
            return doc
        finally:
            session.close()


# ===================== 使用示例 =====================

if __name__ == "__main__":
    # 初始化数据库
    rag_db = RAGDatabase()
    rag_db.init_db()
    
    # 示例：创建知识库
    # kb = rag_db.create_knowledge_base(
    #     username="wgy",  # MySQL 用户表中的 username
    #     name="我的中医知识库",
    #     description="个人收藏的中医药资料",
    #     is_default=False
    # )
    
    # 示例：获取用户知识库
    # knowledge_bases = rag_db.get_user_knowledge_bases(username="wgy")
    # for kb in knowledge_bases:
    #     print(f"知识库：{kb.name}, 默认：{kb.is_default}, 用户：{kb.username}")
    
    print("\n✅ 数据库配置完成！")
    print(f"PostgreSQL 连接：{POSTGRES_CONFIG['host']}:{POSTGRES_CONFIG['port']}/{POSTGRES_CONFIG['database']}")
    print(f"MySQL 用户表关联字段：username (VARCHAR(50))")
