"""
ReAct (Reasoning and Acting) 模式的代理抽象类
实现了思考 - 行动的循环模式
"""
from loguru import logger
from .base_agent import BaseAgent


class ReActAgent(BaseAgent):
    """ReAct 模式 Agent 基类"""
    
    def __init__(self, **kwargs):
        """初始化 ReAct Agent"""
        super().__init__(**kwargs)
    
    def think(self) -> bool:
        """
        思考过程：决定是否需要行动
        
        Returns:
            是否需要执行行动，True 表示需要，False 表示不需要
        """
        raise NotImplementedError("Subclasses must implement think() method")
    
    def act(self) -> str:
        """
        执行行动
        
        Returns:
            行动执行结果
        """
        raise NotImplementedError("Subclasses must implement act() method")
    
    def step(self) -> str:
        """
        执行单个步骤：思考和行动
        
        Returns:
            步骤执行结果
        """
        try:
            # 先思考
            should_act = self.think()
            if not should_act:
                return "思考完成 - 无需行动"
            
            # 再行动
            return self.act()
            
        except Exception as e:
            logger.error(f"步骤执行失败：{e}")
            return f"步骤执行失败：{str(e)}"
