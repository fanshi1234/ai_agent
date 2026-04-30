"""
AI 应用测试
"""
import pytest
from app.app.love_app import LoveApp


class TestLoveApp:
    """AI 恋爱大师应用测试类"""
    
    @pytest.fixture
    def app(self):
        """创建应用实例"""
        # 这里需要 mock chat_client
        mock_client = None  # 实际测试中应该创建 mock 对象
        return LoveApp(chat_client=mock_client)
    
    def test_app_initialization(self, app):
        """测试应用初始化"""
        assert app is not None
        assert hasattr(app, 'chat_memory')
    
    def test_chat_memory_structure(self, app):
        """测试对话记忆结构"""
        assert isinstance(app.chat_memory, dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
