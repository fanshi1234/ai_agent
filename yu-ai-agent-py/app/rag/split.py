from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, load_index_from_storage
from llama_index.core.node_parser import SentenceSplitter, SentenceWindowNodeParser, SemanticSplitterNodeParser, MarkdownNodeParser
from llama_index.core.postprocessor import MetadataReplacementPostProcessor
from llama_index.embeddings.dashscope import DashScopeEmbedding, DashScopeTextEmbeddingModels
from llama_index.llms.openai_like import OpenAILike
import os


def create_window_index(document_path="../docs", persist_path="./knowledge_base/test", chunk_size=512, chunk_overlap=50, window_size=3):
    """
    使用窗口切片建立索引并持久化存储（便捷函数）
    参数
      document_path(str): 文档路径
      persist_path(str): 索引文件路径
      chunk_size(int): 文档块大小
      chunk_overlap(int): 文档块重叠大小
      window_size(int): 窗口大小，当前句子前后各包含的句子数
    """
    
    documents = SimpleDirectoryReader(document_path).load_data()
    
    # 窗口切片解析器
    node_parser = SentenceWindowNodeParser.from_defaults(
        window_size=window_size,  # 窗口大小，当前句子前后各包含的句子数
        window_metadata_key="window",  # 窗口元数据键
        original_text_metadata_key="original_sentence",  # 原始句子元数据键
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    # 解析文档
    nodes = node_parser.get_nodes_from_documents(documents)
    
    # 建立索引
    index = VectorStoreIndex(
         nodes,
         # 指定embedding 模型
         embed_model=DashScopeEmbedding(
             model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V2,
             api_key=os.environ["DASHSCOPE_API_KEY"]
         )
     )
    index.storage_context.persist(persist_path)


def create_semantic_index(document_path="../docs", persist_path="./knowledge_base/test", buffer_size=1, embed_batch_size=10):
    """
    使用语义切片建立索引并持久化存储（便捷函数）
    参数
      document_path(str): 文档路径
      persist_path(str): 索引文件路径
      buffer_size(int): 语义切分的缓冲区大小，控制分段敏感度
      embed_batch_size(int): 嵌入模型批处理大小
    """
    
    documents = SimpleDirectoryReader(document_path).load_data()
    
    # 语义切片解析器
    splitter = SemanticSplitterNodeParser(
        buffer_size=buffer_size,  # 缓冲区大小，控制分段敏感度
        embed_model=DashScopeEmbedding(
            model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V2,
            api_key=os.environ["DASHSCOPE_API_KEY"]
        ),
        embed_batch_size=embed_batch_size
    )
    
    # 解析文档
    nodes = splitter.get_nodes_from_documents(documents)
    
    # 建立索引
    index = VectorStoreIndex(
         nodes,
         # 指定embedding 模型
         embed_model=DashScopeEmbedding(
             model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V2,
            api_key=os.environ["DASHSCOPE_API_KEY"]
         )
     )
    index.storage_context.persist(persist_path)


def create_markdown_index(document_path="../docs", persist_path="./knowledge_base/test", chunk_size=512, chunk_overlap=50):
    """
    使用Markdown切片建立索引并持久化存储（便捷函数）
    参数
      document_path(str): 文档路径
      persist_path(str): 索引文件路径
      chunk_size(int): 文档块大小
      chunk_overlap(int): 文档块重叠大小
    """
    
    documents = SimpleDirectoryReader(document_path).load_data()
    
    # Markdown切片解析器
    md_parser = MarkdownNodeParser.from_defaults(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    # 解析文档
    nodes = md_parser.get_nodes_from_documents(documents)
    
    # 建立索引
    index = VectorStoreIndex(
         nodes,
         # 指定embedding 模型
         embed_model=DashScopeEmbedding(
             model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V2,
             api_key=os.environ["DASHSCOPE_API_KEY"]
         )
     )
    index.storage_context.persist(persist_path)


def create_sentence_index(document_path="../docs", persist_path="./knowledge_base/test", chunk_size=512, chunk_overlap=50):
    """
    使用句子切片建立索引并持久化存储（便捷函数）
    参数
      document_path(str): 文档路径
      persist_path(str): 索引文件路径
      chunk_size(int): 文档块大小
      chunk_overlap(int): 文档块重叠大小
    """
    
    documents = SimpleDirectoryReader(document_path).load_data()
    
    # 句子切片解析器
    node_parser = SentenceSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    # 解析文档
    nodes = node_parser.get_nodes_from_documents(documents)
    
    # 建立索引
    index = VectorStoreIndex(
         nodes,
         # 指定embedding 模型
         embed_model=DashScopeEmbedding(
             model_name=DashScopeTextEmbeddingModels.TEXT_EMBEDDING_V2,
             api_key=os.environ["DASHSCOPE_API_KEY"]
         )
     )
    index.storage_context.persist(persist_path)

def get_available_parsers():
    """
    返回可用的切片解析器列表
    """
    return {
        "sentence": "句子切片 - 按句子边界分割，保持语义单元完整性",
        "window": "句子窗口切片 - 当前句+前后N句作为上下文，兼顾语义完整性与召回精度",
        "semantic": "语义切片 - 基于语义相似度自动分段，技术复杂但质量高，适合高价值知识库",
        "markdown": "Markdown切片 - 按标题层级切分，保留文档逻辑结构"
    }

def create_query_engine(index, streaming=True, similarity_top_k=3, parser_type="sentence"):
    """
    创建查询引擎
    参数
      index(VectorStoreIndex): 索引
      streaming(bool): 是否启用流式输出
      similarity_top_k(int): 相似性搜索返回的文档切片数量
      parser_type(str): 切片类型
    """
    if parser_type == "window":
        # 窗口切片需要特殊处理，使用MetadataReplacementPostProcessor
        query_engine = index.as_query_engine(
         streaming=streaming,
         similarity_top_k=similarity_top_k,
         node_postprocessors=[
             MetadataReplacementPostProcessor(
                 target_metadata_key="window",
                 replacement_template=f"上下文信息: {{window}}\n原始句子: {{original_sentence}}\n",
             )
         ],
         llm=OpenAILike(
            model="qwen3.5-397b-a17b",
            
            api_key=os.environ["DASHSCOPE_API_KEY"],
            is_chat_model=True,
            temperature=0.7,
            top_p=0.8,
        ),
        )
    else:
        # 其他切片类型使用通用查询引擎
        query_engine = index.as_query_engine(
         streaming=streaming,
         similarity_top_k=similarity_top_k,
         llm=OpenAILike(
            model="qwen3.5-397b-a17b",
            
            api_key=os.environ["DASHSCOPE_API_KEY"],
            is_chat_model=True,
            temperature=0.7,
            top_p=0.8,
        ),
        )
    
    return query_engine


def create_default_query_engine(index, streaming=True, similarity_top_k=3):
    """
    创建查询引擎（向后兼容）
    参数
      index(VectorStoreIndex): 索引
      streaming(bool): 是否启用流式输出
      similarity_top_k(int): 相似性搜索返回的文档切片数量
    """
    query_engine = index.as_query_engine(
     streaming=streaming,
     similarity_top_k=similarity_top_k,
     llm=OpenAILike(
        model="qwen3.5-397b-a17b",
        
        api_key=os.environ["DASHSCOPE_API_KEY"],
        is_chat_model=True,
        temperature=0.7,
        top_p=0.8,
    ),
    )
    return query_engine

def create_window_query_engine(index, streaming=True, similarity_top_k=3):
    """
    创建窗口切片查询引擎，利用窗口上下文信息
    参数
      index(VectorStoreIndex): 索引
      streaming(bool): 是否启用流式输出
      similarity_top_k(int): 相似性搜索返回的文档切片数量
    """
    
    query_engine = index.as_query_engine(
     streaming=streaming,
     similarity_top_k=similarity_top_k,
     node_postprocessors=[
             MetadataReplacementPostProcessor(
                 target_metadata_key="window",
                 replacement_template=f"上下文信息: {{window}}\n原始句子: {{original_sentence}}\n",
             )
     ],
     llm=OpenAILike(
        model="qwen3.5-397b-a17b",
        
        api_key=os.environ["DASHSCOPE_API_KEY"],
        is_chat_model=True,
        temperature=0.7,
        top_p=0.8,
    ),
    )
    return query_engine



