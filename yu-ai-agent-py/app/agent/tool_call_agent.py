"""
工具调用 AI 智能体

继承 ReActAgent，增加了工具调用能力
可以自主选择和调用各种工具来完成任务
"""

from typing import List, Dict, Any, Optional
from loguru import logger

from .react_agent import ReActAgent


class ToolCallAgent(ReActAgent):
    """
    工具调用智能体基类
    
    实现了自主工具选择和调用的能力
    子类需要配置可用的工具列表
    """
    
    def __init__(
        self,
        name: str = "ToolCallAgent",
        max_steps: int = 10,
        available_tools: Optional[List[Dict[str, Any]]] = None
    ):
        """
        初始化工具调用智能体
        
        Args:
            name: 智能体名称
            max_steps: 最大执行步骤数
            available_tools: 可用工具列表
        """
        super().__init__(name, max_steps)
        self.available_tools = available_tools or []
        self.tool_call_chat_response = None
        self.chat_options = {
            "tool_choice": "auto",
            "parallel_tool_calls": False
        }
    
    def think(self) -> bool:
        """
        思考过程：决定调用哪个工具
        
        Returns:
            是否需要调用工具
        """
        try:
            # 构建提示词
            prompt = self._build_prompt()
            
            # 调用 AI 模型，让它决定使用什么工具
            response = self._call_ai_with_tools(prompt)
            
            # 保存响应
            self.tool_call_chat_response = response
            
            # 解析工具调用
            tool_calls = self._parse_tool_calls(response)
            
            if not tool_calls:
                logger.info(f"{self.name} 思考完成：不需要调用工具")
                return False
            
            logger.info(f"{self.name} 选择了 {len(tool_calls)} 个工具来使用")
            for tool_call in tool_calls:
                logger.info(f"工具名称：{tool_call.get('name')}, 参数：{tool_call.get('arguments')}")
            
            return True
            
        except Exception as e:
            logger.error(f"{self.name} 的思考过程遇到了问题：{e}")
            return False
    
    def act(self) -> str:
        """
        行动：执行工具调用
        
        Returns:
            工具执行结果
        """
        try:
            if not self.tool_call_chat_response:
                return "没有工具调用响应"
            
            # 执行工具调用
            tool_results = self._execute_tools(self.tool_call_chat_response)
            
            # 格式化结果
            results_str = self._format_tool_results(tool_results)
            
            # 检查是否调用了终止工具
            if self._is_terminate_tool_called(tool_results):
                self.state = self.__class__.__module__.split('.')[0]
                from .agent_state import AgentState
                self.state = AgentState.FINISHED
            
            return results_str
            
        except Exception as e:
            logger.error(f"{self.name} 的工具执行过程遇到了问题：{e}")
            return f"工具执行错误：{str(e)}"
    
    def _build_prompt(self) -> str:
        """
        构建提示词
        
        Returns:
            完整的提示词
        """
        messages = self.message_list.copy()
        
        # 如果有下一步提示词，添加到消息列表
        if self.next_step_prompt:
            messages.append({"role": "user", "content": self.next_step_prompt})
        
        # 拼接所有消息
        return "\n".join([f"{m['role']}: {m['content']}" for m in messages])
    
    def _call_ai_with_tools(self, prompt: str) -> Dict[str, Any]:
        """
        调用 AI 模型（带工具）
        
        Args:
            prompt: 提示词
            
        Returns:
            AI 响应
        """
        # 这个方法需要子类实现，使用具体的 AI SDK
        raise NotImplementedError("子类必须实现此方法")
    
    def _parse_tool_calls(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        解析工具调用
        
        Args:
            response: AI 响应
            
        Returns:
            工具调用列表
        """
        # 需要从响应中提取工具调用
        # 这取决于具体的 AI SDK 返回格式
        return response.get("tool_calls", [])
    
    def _execute_tools(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        执行工具调用
        
        Args:
            response: AI 响应
            
        Returns:
            工具执行结果列表
        """
        tool_calls = self._parse_tool_calls(response)
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call.get("name")
            tool_args = tool_call.get("arguments", {})
            
            # 查找对应的工具
            tool = self._find_tool(tool_name)
            if tool:
                try:
                    # 执行工具
                    result = tool(**tool_args) if isinstance(tool_args, dict) else tool(tool_args)
                    results.append({
                        "name": tool_name,
                        "result": result,
                        "status": "success"
                    })
                    logger.info(f"工具 {tool_name} 执行成功")
                except Exception as e:
                    results.append({
                        "name": tool_name,
                        "error": str(e),
                        "status": "error"
                    })
                    logger.error(f"工具 {tool_name} 执行失败：{e}")
            else:
                results.append({
                    "name": tool_name,
                    "error": f"未找到工具：{tool_name}",
                    "status": "error"
                })
        
        return results
    
    def _find_tool(self, tool_name: str):
        """
        查找工具
        
        Args:
            tool_name: 工具名称
            
        Returns:
            工具函数
        """
        for tool in self.available_tools:
            if isinstance(tool, dict) and tool.get("name") == tool_name:
                return tool.get("function")
            elif hasattr(tool, "name") and tool.name == tool_name:
                return tool
        return None
    
    def _format_tool_results(self, results: List[Dict[str, Any]]) -> str:
        """
        格式化工具结果
        
        Args:
            results: 工具执行结果列表
            
        Returns:
            格式化后的结果字符串
        """
        formatted = []
        for result in results:
            tool_name = result.get("name")
            status = result.get("status")
            
            if status == "success":
                formatted.append(f"工具 {tool_name} 执行成功：{result.get('result')}")
            else:
                formatted.append(f"工具 {tool_name} 执行失败：{result.get('error', '未知错误')}")
        
        return "\n".join(formatted)
    
    def _is_terminate_tool_called(self, results: List[Dict[str, Any]]) -> bool:
        """
        检查是否调用了终止工具
        
        Args:
            results: 工具执行结果列表
            
        Returns:
            是否调用了终止工具
        """
        for result in results:
            if result.get("name") == "terminate" or result.get("name") == "doTerminate":
                return True
        return False
    
    def set_system_prompt(self, prompt: str):
        """设置系统提示词"""
        self.system_prompt = prompt
    
    def set_next_step_prompt(self, prompt: str):
        """设置下一步提示词"""
        self.next_step_prompt = prompt
    
    def set_available_tools(self, tools: List):
        """设置可用工具列表"""
        self.available_tools = tools
