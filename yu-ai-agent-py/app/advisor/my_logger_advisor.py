"""
日志增强器

记录 AI 请求和响应的日志
"""

from typing import Dict, Any
from loguru import logger


class MyLoggerAdvisor:
    """
    日志增强器
    
    在 AI 请求前后记录日志，用于调试和监控
    """
    
    def __init__(self, log_level: str = "info"):
        """
        初始化日志增强器
        
        Args:
            log_level: 日志级别
        """
        self.log_level = log_level
    
    def before(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        请求前处理
        
        Args:
            request: AI 请求对象
            
        Returns:
            修改后的请求
        """
        logger.info("AI Request: {}", self._format_prompt(request.get("prompt", "")))
        return request
    
    def observe_after(self, response: Dict[str, Any]):
        """
        响应后处理
        
        Args:
            response: AI 响应对象
        """
        if response and "content" in response:
            logger.info("AI Response: {}", response["content"])
    
    def _format_prompt(self, prompt: str) -> str:
        """
        格式化提示词用于日志输出
        
        Args:
            prompt: 提示词
            
        Returns:
            格式化后的字符串
        """
        if not prompt:
            return "<empty prompt>"
        
        # 截取前 200 个字符
        if len(prompt) > 200:
            return prompt[:200] + "..."
        return prompt
    
    def advise_call(self, request: Dict[str, Any], chain) -> Dict[str, Any]:
        """
        同步调用增强
        
        Args:
            request: AI 请求
            chain: 调用链
            
        Returns:
            AI 响应
        """
        request = self.before(request)
        response = chain.next_call(request)
        self.observe_after(response)
        return response
    
    def advise_stream(self, request: Dict[str, Any], chain):
        """
        流式调用增强
        
        Args:
            request: AI 请求
            chain: 调用链
            
        Yields:
            AI 响应流
        """
        request = self.before(request)
        for response in chain.next_stream(request):
            self.observe_after(response)
            yield response
