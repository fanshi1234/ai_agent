"""
图像搜索工具测试
"""

import unittest
import os
from dotenv import load_dotenv

from app.mcp.image_search_tool import ImageSearchTool

# 加载环境变量
load_dotenv()


class TestImageSearchTool(unittest.TestCase):
    """图像搜索工具测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.tool = ImageSearchTool()
    
    def test_search_image(self):
        """测试图片搜索功能"""
        result = self.tool.search_image("computer")
        self.assertIsNotNone(result)
        print(f"搜索结果：{result}")
    
    def test_search_medium_images(self):
        """测试中等尺寸图片搜索"""
        results = self.tool.search_medium_images("nature", page=1, per_page=5)
        self.assertIsInstance(results, list)
        print(f"找到 {len(results)} 张图片")
        for i, url in enumerate(results[:3]):
            print(f"  {i+1}. {url}")
    
    def test_empty_query(self):
        """测试空查询"""
        result = self.tool.search_image("")
        self.assertIsNotNone(result)
    
    def test_invalid_api_key(self):
        """测试无效 API Key"""
        # 如果没有配置 API Key，应该返回空列表或错误信息
        if not os.getenv("PEXELS_API_KEY"):
            result = self.tool.search_image("test")
            self.assertIn("Error", result)


if __name__ == "__main__":
    unittest.main()
