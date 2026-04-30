"""
网页搜索工具测试
"""
import pytest
import os
from app.tools.web_search_tool import WebSearchTool


class TestWebSearchTool:
    """网页搜索工具测试类"""
    
    @pytest.fixture
    def tool(self):
        """创建工具实例"""
        # 使用测试 API Key
        return WebSearchTool(api_key="test_api_key")
    
    def test_search_without_api_key(self):
        """测试没有 API Key 时的搜索"""
        tool = WebSearchTool(api_key=None)
        # 临时清除环境变量
        original_key = os.environ.get("SEARCH_API_KEY")
        os.environ.pop("SEARCH_API_KEY", None)
        
        result = tool.search_web("测试")
        assert "未配置 SearchAPI Key" in result or "Error" in result
        
        # 恢复环境变量
        if original_key:
            os.environ["SEARCH_API_KEY"] = original_key
    
    def test_search_with_invalid_key(self, tool):
        """测试使用无效的 API Key 搜索"""
        result = tool.search_web("Python 教程")
        # 应该返回错误信息
        assert "Error" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
