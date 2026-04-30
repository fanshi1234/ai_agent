"""
联网搜索工具

使用 SearchAPI 进行百度搜索
"""

import httpx
from loguru import logger
from typing import Optional
import os
import json


class WebSearchTool:
    """网页搜索工具类"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化网页搜索工具
        
        Args:
            api_key: SearchAPI Key
        """
        self.api_key = api_key or os.getenv("SEARCH_API_KEY")
        self.search_api_url = "https://www.searchapi.io/api/v1/search"
    
    def search_web(self, query: str) -> str:
        """
        从百度搜索信息
        
        Args:
            query: 搜索关键词
            
        Returns:
            搜索结果
        """
        if not self.api_key:
            return "错误：未配置 SearchAPI Key"
        
        try:
            # 构建请求参数
            params = {
                "q": query,
                "engine": "baidu",
                "api_key": self.api_key,
            }
            
            # 发送请求
            response = httpx.get(self.search_api_url, params=params, timeout=10)
            response.raise_for_status()
            
            # 解析结果
            data = response.json()
            
            # 提取 organic_results 部分的前 5 条
            organic_results = data.get("organic_results", [])[:5]
            
            # 拼接搜索结果为字符串（与 Java 版本一致）
            result = ",".join([json.dumps(item) for item in organic_results])
            
            logger.info(f"百度搜索成功：{query[:50]}...")
            return result
            
        except httpx.RequestError as e:
            logger.error(f"联网搜索失败：{e}")
            return f"Error searching Baidu: {str(e)}"
        except Exception as e:
            logger.error(f"联网搜索错误：{e}")
            return f"Error searching Baidu: {str(e)}"
