"""
YuManus 智能体测试
"""
import pytest
from app.agent.yu_manus import YuManus


class TestYuManus:
    """YuManus 智能体测试类"""
    
    @pytest.fixture
    def agent(self):
        """创建智能体实例"""
        # 这里需要 mock chat_client
        # 示例实现
        return YuManus(available_tools=[])
    
    def test_agent_initialization(self, agent):
        """测试智能体初始化"""
        assert agent.name == "yuManus"
        assert agent.max_steps == 20
        assert agent.system_prompt is not None
        assert agent.next_step_prompt is not None
    
    def test_empty_prompt_handling(self, agent):
        """测试空提示词处理"""
        with pytest.raises(RuntimeError):
            agent.run("")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
