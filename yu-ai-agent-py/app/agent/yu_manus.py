"""
YuManus - 超级智能体

拥有自主规划能力的 AI 助手，可以解决任何任务
"""

from typing import List, Dict, Any, Optional
from loguru import logger

from .tool_call_agent import ToolCallAgent


class YuManus(ToolCallAgent):
    """
    超级智能体 YuManus
    
    全能的 AI 助手，具有自主规划和工具调用能力
    最大支持 20 个执行步骤
    """
    
    # 系统提示词
    SYSTEM_PROMPT = """You are YuManus, an all-capable AI assistant, aimed at solving any task presented by the user.
You have various tools at your disposal that you can call upon to efficiently complete complex requests.

Your capabilities include:
- Searching the web for information
- Downloading and processing files
- Generating PDF documents
- Performing file operations
- Executing terminal commands
- And many more...

When given a task:
1. Break it down into manageable steps
2. Use the appropriate tools for each step
3. Explain your reasoning and results clearly
4. Continue until the task is complete
5. Use the terminate tool when finished"""

    # 下一步提示词
    NEXT_STEP_PROMPT = """Based on user needs, proactively select the most appropriate tool or combination of tools.
For complex tasks, you can break down the problem and use different tools step by step to solve it.
After using each tool, clearly explain the execution results and suggest the next steps.
If you want to stop the interaction at any point, use the `terminate` tool/function call."""
    
    def __init__(
        self,
        available_tools: Optional[List[Dict[str, Any]]] = None,
        api_key: Optional[str] = None,
        model: str = "qwen3.5-397b-a17b"
    ):
        """
        初始化 YuManus 超级智能体
        
        Args:
            available_tools: 可用工具列表
            api_key: DashScope API Key
            model: 使用的模型名称
        """
        super().__init__(
            name="yuManus",
            max_steps=20,  # YuManus 支持最多 20 步
            available_tools=available_tools or []
        )
        
        self.api_key = api_key
        self.model = model
        self.system_prompt = self.SYSTEM_PROMPT
        self.next_step_prompt = self.NEXT_STEP_PROMPT
        
        # 初始化 AI 客户端（需要在子类中实现）
        self.chat_client = None
        self._init_chat_client()
    
    def _init_chat_client(self):
        """
        初始化聊天客户端
        
        子类可以实现具体的初始化逻辑
        """
        # 这里可以集成 DashScope、OpenAI 等
        logger.info(f"YuManus 初始化完成，使用模型：{self.model}")
    
    def _call_ai_with_tools(self, prompt: str) -> Dict[str, Any]:
        """
        调用 AI 模型（带工具）
        
        使用 DashScope 或其他 AI 服务
        
        Args:
            prompt: 提示词
            
        Returns:
            AI 响应
        """
        try:
            # 这里需要集成具体的 AI SDK
            # 示例：使用 DashScope
            if self.api_key:
                return self._call_dashscope(prompt)
            else:
                # 如果没有 API Key，返回模拟响应
                logger.warning("未配置 API Key，返回模拟响应")
                return {
                    "tool_calls": [],
                    "content": "未配置 API Key，无法调用 AI 服务"
                }
                
        except Exception as e:
            logger.error(f"调用 AI 服务失败：{e}")
            raise
    
    def _call_dashscope(self, prompt: str) -> Dict[str, Any]:
        """
        调用阿里云 DashScope
        
        Args:
            prompt: 提示词
            
        Returns:
            AI 响应
        """
        # 这里需要集成 dashscope SDK
        # 示例代码结构：
        """
        from dashscope import Generation
        
        response = Generation.call(
            model=self.model,
            api_key=self.api_key,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": prompt}
            ],
            tools=self._get_tools_definition(),
            result_format='message'
        )
        
        return response
        """
        raise NotImplementedError("需要集成 DashScope SDK")
    
    def _get_tools_definition(self) -> List[Dict[str, Any]]:
        """
        获取工具定义（用于 AI 服务）
        
        Returns:
            工具定义列表
        """
        # 需要将工具转换为 AI 服务能理解的格式
        tools_def = []
        for tool in self.available_tools:
            if isinstance(tool, dict):
                tools_def.append({
                    "name": tool.get("name"),
                    "description": tool.get("description"),
                    "parameters": tool.get("parameters", {})
                })
        return tools_def
    
    def _parse_tool_calls(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        解析工具调用（DashScope 格式）
        
        Args:
            response: DashScope 响应
            
        Returns:
            工具调用列表
        """
        # DashScope 返回格式解析
        if "output" in response and "choices" in response["output"]:
            choice = response["output"]["choices"][0]
            message = choice.get("message", {})
            tool_calls = message.get("tool_calls", [])
            
            parsed = []
            for tc in tool_calls:
                function = tc.get("function", {})
                parsed.append({
                    "name": function.get("name"),
                    "arguments": self._parse_arguments(function.get("arguments", "{}"))
                })
            return parsed
        
        return []
    
    def _parse_arguments(self, args_str: str) -> Dict[str, Any]:
        """
        解析工具参数字符串
        
        Args:
            args_str: JSON 字符串
            
        Returns:
            参数字典
        """
        import json
        try:
            return json.loads(args_str)
        except:
            return {}
    
    def run(self, user_prompt: str) -> str:
        """
        运行 YuManus 智能体
        
        Args:
            user_prompt: 用户提示词
            
        Returns:
            执行结果
        """
        logger.info(f"🤖 YuManus 开始执行任务：{user_prompt}")
        result = super().run(user_prompt)
        logger.info(f"🤖 YuManus 任务完成")
        return result
    
    async def run_stream(self, user_prompt: str):
        """
        流式运行 YuManus 智能体
        
        Args:
            user_prompt: 用户提示词
            
        Yields:
            每一步的执行结果
        """
        logger.info(f"🤖 YuManus 开始流式执行任务：{user_prompt}")
        async for result in super().run_stream(user_prompt):
            yield result
        logger.info(f"🤖 YuManus 流式任务完成")
    
    def cleanup(self):
        """
        清理资源
        """
        super().cleanup()
        logger.info("YuManus 资源已清理")
