"""
终止工具
用于终止智能体的交互
"""
from loguru import logger


class TerminateTool:
    """终止工具类"""
    
    def do_terminate(self) -> str:
        """
        终止交互
        
        Returns:
            终止消息
        """
        logger.info("任务终止")
        return "任务结束"
