"""
关键词元数据增强器
用于为文档添加关键词元信息
"""
from typing import List, Dict, Any
from loguru import logger
import os


class Document:
    """文档类"""
    
    def __init__(self, content: str, metadata: Dict[str, Any] = None):
        self.content = content
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "metadata": self.metadata
        }


class MyKeywordEnricher:
    """关键词元数据增强器类"""
    
    def __init__(self, chat_client, top_k: int = 5):
        """
        初始化关键词增强器
        
        Args:
            chat_client: 聊天客户端实例
            top_k: 提取的关键词数量
        """
        self.chat_client = chat_client
        self.top_k = top_k
        logger.info(f"关键词增强器初始化完成 (top_k={top_k})")
    
    def enrich_documents(self, documents: List[Document]) -> List[Document]:
        """
        为文档添加关键词元信息
        
        Args:
            documents: 文档列表
            
        Returns:
            增强后的文档列表
        """
        try:
            enriched_docs = []
            
            for doc in documents:
                # 使用 AI 提取关键词
                # 示例实现：实际应该调用 AI 模型提取关键词
                keywords = self._extract_keywords(doc.content)
                
                # 添加关键词到元数据
                doc.metadata["keywords"] = keywords
                
                enriched_docs.append(doc)
                logger.info(f"文档关键词增强完成，关键词：{keywords}")
            
            return enriched_docs
            
        except Exception as e:
            logger.error(f"文档关键词增强错误：{e}")
            return documents
    
def _extract_keywords(self, content: str) -> List[str]:
    """
    使用AI模型提取关键词
    
    Args:
        content: 文档内容
        
    Returns:
        关键词列表
    """
    try:
        prompt = f"请从以下文档中提取前{self.top_k}个关键词,只返回关键词列表,用逗号分隔:\n{content[:500]}"

        # 使用 chat_client 实例与 AI 模型交互
        response = self.chat_client.invoke(prompt)
        
        # 处理响应，提取关键词
        if hasattr(response, 'content'):
            keywords_text = response.content
        else:
            keywords_text = str(response)
            
        # 按逗号分割并清理关键词
        keywords = [kw.strip() for kw in keywords_text.split(',')]
        
        # 过滤空字符串并限制数量
        keywords = [kw for kw in keywords if kw]
        return keywords[:self.top_k]
        
    except Exception as e:
        logger.error(f"关键词提取错误：{e}")
        # 失败时回退到简单分词
        words = content.split()
        return words[:self.top_k]
