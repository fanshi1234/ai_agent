"""
图像搜索工具

从 Pexels API 搜索图片
"""

import os
from typing import List, Optional
from loguru import logger
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class ImageSearchTool:
    """图像搜索工具类"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化图像搜索工具
        
        Args:
            api_key: Pexels API 密钥，如果未提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv("PEXELS_API_KEY")
        self.api_url = "https://api.pexels.com/v1/search"
        
        if not self.api_key or self.api_key == "改为你的 API Key":
            logger.warning("未配置 Pexels API Key，请在环境变量中设置 PEXELS_API_KEY")
    
    def search_image(self, query: str) -> str:
        """
        搜索图片
        
        Args:
            query: 搜索关键词
            
        Returns:
            逗号分隔的图片 URL 列表，或错误信息
        """
        try:
            image_urls = self.search_medium_images(query)
            return ",".join(image_urls)
        except Exception as e:
            logger.error(f"搜索图片错误：{e}")
            return f"Error search image: {str(e)}"
    
    def search_medium_images(self, query: str, page: int = 1, per_page: int = 10) -> List[str]:
        """
        搜索中等尺寸的图片列表
        
        Args:
            query: 搜索关键词
            page: 页码
            per_page: 每页数量
            
        Returns:
            中等尺寸图片 URL 列表
        """
        if not self.api_key:
            logger.error("未配置 API Key")
            return []
        
        # 设置请求头
        headers = {
            "Authorization": self.api_key
        }
        
        # 设置请求参数
        params = {
            "query": query,
            "page": page,
            "per_page": per_page
        }
        
        try:
            # 发送 GET 请求
            response = requests.get(
                self.api_url,
                headers=headers,
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            # 解析响应 JSON
            data = response.json()
            photos = data.get("photos", [])
            
            # 提取中等尺寸图片 URL
            image_urls = []
            for photo in photos:
                src = photo.get("src", {})
                medium_url = src.get("medium")
                if medium_url:
                    image_urls.append(medium_url)
            
            logger.info(f"搜索到 {len(image_urls)} 张图片")
            return image_urls
            
        except requests.exceptions.RequestException as e:
            logger.error(f"请求 Pexels API 失败：{e}")
            return []
        except Exception as e:
            logger.error(f"解析响应失败：{e}")
            return []
