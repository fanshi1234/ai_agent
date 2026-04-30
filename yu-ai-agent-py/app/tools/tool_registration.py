"""
工具注册模块
用于注册和管理所有可用工具
"""
from typing import List, Dict, Any
from loguru import logger


class ToolRegistration:
    """工具注册类"""
    
    def __init__(self):
        """初始化工具注册器"""
        self.tools: Dict[str, Any] = {}
    
    def register_tool(self, name: str, tool_instance: Any):
        """
        注册工具
        
        Args:
            name: 工具名称
            tool_instance: 工具实例
        """
        self.tools[name] = tool_instance
        logger.info(f"工具已注册：{name}")
    
    def get_tool(self, name: str) -> Any:
        """
        获取工具
        
        Args:
            name: 工具名称
            
        Returns:
            工具实例
        """
        return self.tools.get(name)
    
    def get_all_tools(self) -> Dict[str, Any]:
        """
        获取所有工具
        
        Returns:
            所有工具的字典
        """
        return self.tools
    
    def list_tools(self) -> List[str]:
        """
        列出所有已注册的工具名称
        
        Returns:
            工具名称列表
        """
        return list(self.tools.keys())
