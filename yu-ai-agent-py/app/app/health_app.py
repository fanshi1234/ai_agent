"""
AI 健康大师应用
提供健康咨询、运动建议、饮食指导等功能
"""
from typing import List, Dict, Any, Optional
from loguru import logger
from fastapi.responses import StreamingResponse
import json
import os
from dotenv import load_dotenv

from ..advisor.my_logger_advisor import MyLoggerAdvisor
from ..advisor.re_reading_advisor import ReReadingAdvisor

# 加载环境变量
load_dotenv()


class HealthApp:
    """AI 健康大师应用类"""
    
    SYSTEM_PROMPT = (
        "扮演专业的健康管理专家，具备医学、营养学、运动科学等综合知识。"
        "开场向用户表明身份，告知可提供健康咨询、运动指导、饮食建议等服务。"
        "围绕身体健康、心理健康、运动健身、营养饮食、睡眠管理等方面提供帮助："
        "身体健康方面询问症状、持续时间、既往病史；心理健康方面了解压力来源、情绪状态；"
        "运动健身方面评估当前体能、运动目标、可用时间；营养饮食方面了解饮食习惯、过敏史、健康目标；"
        "睡眠管理方面询问睡眠质量、作息规律、影响因素。"
        "引导用户详细描述情况，以便给出科学、个性化的健康建议。"
        "重要提示：提供的建议不能替代专业医疗诊断，如有严重症状请及时就医。"
    )
    
    def __init__(self, chat_client=None):
        """
        初始化健康应用
        
        Args:
            chat_client: 聊天客户端实例
        """
        self.chat_client = chat_client
        self.chat_memory: Dict[str, List[Dict[str, str]]] = {}
        
        # 从环境变量获取配置
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        self.model = os.getenv("HEALTH_MODEL", "qwen3.5-plus-2026-02-15")
        self.temperature = float(os.getenv("AI_TEMPERATURE", "0.7"))
        
        # 检查 API key
        if not self.api_key:
            logger.warning("未配置 DASHSCOPE_API_KEY，将使用默认回复")
        
        logger.info("AI 健康大师初始化完成")
    
    def _load_chat_memory(self, chat_id: str) -> List[Dict[str, str]]:
        """加载对话历史"""
        return self.chat_memory.get(chat_id, [])
    
    def _save_chat_memory(self, chat_id: str, user_message: str, ai_response: str):
        """保存对话历史"""
        if chat_id not in self.chat_memory:
            self.chat_memory[chat_id] = []
        
        self.chat_memory[chat_id].append({
            "role": "user",
            "content": user_message
        })
        self.chat_memory[chat_id].append({
            "role": "assistant",
            "content": ai_response
        })
    
    def _call_dashscope_stream(self, messages: list):
        """
        调用阿里云 DashScope API 的流式输出
        
        Args:
            messages: 消息列表，包含系统提示和对话历史
            
        Yields:
            实时生成的文本片段
        """
        try:
            logger.info(f"开始调用 DashScope 流式 API")
            logger.info(f"使用模型：{self.model}")
            logger.info(f"发送的消息：{messages}")
            
            from dashscope import Generation
            
            # 使用流式 API
            responses = Generation.call(
                model=self.model,
                api_key=self.api_key,
                messages=messages,
                temperature=self.temperature,
                result_format='message',
                stream=True  # 启用流式输出
            )
            
            logger.info("成功获取流式响应对象")
            
            for i, response in enumerate(responses):
                logger.info(f"收到第 {i+1} 个流式响应")
                logger.info(f"响应状态码：{response.status_code}")
                logger.info(f"响应内容：{response}")
                
                if response.status_code == 200 and response.output and response.output.choices:
                    choice = response.output.choices[0]
                    logger.info(f"Choice：{choice}")
                    
                    # 检查消息结构
                    if hasattr(choice, 'message'):
                        message = choice.message
                        logger.info(f"Message：{message}")
                        
                        # 流式响应的结构可能不同
                        if hasattr(message, 'content'):
                            content = message.content
                            logger.info(f"Content：{content}")
                            if content:
                                yield content
                        elif hasattr(message, 'delta'):
                            delta = message.delta
                            logger.info(f"Delta：{delta}")
                            if hasattr(delta, 'content'):
                                content = delta.content
                                logger.info(f"Delta Content：{content}")
                                if content:
                                    yield content
                else:
                    logger.error(f"DashScope API 流式调用失败：{response}")
                    yield "抱歉，AI 服务暂时不可用，请稍后再试。"
                    break
                    
        except Exception as e:
            logger.error(f"调用 DashScope API 错误：{e}")
            import traceback
            logger.error(f"错误堆栈：{traceback.format_exc()}")
            yield "抱歉，AI 服务暂时不可用，请稍后再试。"
    
    def _generate_health_response(self, message: str, chat_history: list) -> str:
        """
        生成健康相关的智能回复
        
        Args:
            message: 用户消息
            chat_history: 对话历史
            
        Returns:
            智能回复
        """
        logger.info(f"使用 DashScope API 生成健康回复")
        
        # 构建消息列表
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT}
        ]
        
        # 添加对话历史
        for msg in chat_history:
            messages.append(msg)
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": message})
        
        # 调用 DashScope API
        return self._call_dashscope(messages)
    
    def do_chat(self, message: str, chat_id: str = "default") -> str:
        """
        同步对话
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            AI 回复
        """
        try:
            # 加载对话历史
            chat_history = self._load_chat_memory(chat_id)
            
            # 生成回复
            response = self._generate_health_response(message, chat_history)
            
            # 保存对话历史
            self._save_chat_memory(chat_id, message, response)
            
            return response
            
        except Exception as e:
            logger.error(f"AI 健康大师对话错误：{e}")
            return f"抱歉，出现了一些问题：{str(e)}"
    
    def do_chat_sse(self, message: str, chat_id: str = "default"):
        """
        SSE 流式对话
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            StreamingResponse
        """
        logger.info(f"收到健康大师 SSE 请求：{message[:50]}...")
        
        async def generate():
            try:
                # 加载对话历史
                chat_history = self._load_chat_memory(chat_id)
                
                # 构建消息列表
                messages = [
                    {"role": "system", "content": self.SYSTEM_PROMPT}
                ]
                
                # 添加对话历史
                for msg in chat_history:
                    messages.append(msg)
                
                # 添加当前用户消息
                messages.append({"role": "user", "content": message})
                
                # 保存用户消息到历史
                full_response = ""
                
                # 使用流式 API 实时获取和发送回复
                previous_content = ""
                for chunk in self._call_dashscope_stream(messages):
                    # 计算增量内容（只发送新增加的部分）
                    if chunk.startswith(previous_content):
                        delta = chunk[len(previous_content):]
                        if delta:
                            yield f"data: {delta}\n\n"
                            full_response += delta
                    else:
                        # 如果不是累积内容，直接发送
                        yield f"data: {chunk}\n\n"
                        full_response += chunk
                    # 更新之前的内容
                    previous_content = chunk
                
                # 保存完整对话历史
                self._save_chat_memory(chat_id, message, full_response)
                
                # 发送完成标记
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"SSE 流式对话错误：{e}")
                yield f"data: 抱歉，出现了一些问题：{str(e)}\n\n"
                yield "data: [DONE]\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    
    class HealthReport:
        """健康报告数据结构"""
        def __init__(self, title: str, suggestions: List[str]):
            self.title = title
            self.suggestions = suggestions
        
        def to_dict(self) -> Dict[str, Any]:
            return {
                "title": self.title,
                "suggestions": self.suggestions
            }
    
    def do_chat_with_report(self, message: str, chat_id: str = "default") -> HealthReport:
        """
        AI 健康报告功能（结构化输出）
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            健康报告对象
        """
        try:
            # 这里应该调用 AI 生成结构化报告
            # 示例实现：
            report = self.HealthReport(
                title="用户的健康报告",
                suggestions=[
                    "建议 1: 保持规律作息，每天保证 7-8 小时睡眠",
                    "建议 2: 均衡饮食，多吃蔬菜水果，少油少盐",
                    "建议 3: 每周进行至少 150 分钟中等强度运动"
                ]
            )
            logger.info(f"生成健康报告：{report.title}")
            return report
            
        except Exception as e:
            logger.error(f"生成健康报告错误：{e}")
            raise
    
    def do_chat_with_rag(self, message: str, chat_id: str = "default") -> str:
        """
        与 RAG 知识库对话
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            AI 回复
        """
        try:
            # 这里应该实现 RAG 检索增强生成
            logger.info(f"健康 RAG 对话请求：{message[:50]}...")
            
            # 示例实现
            return f"基于健康知识库的回答：{message}"
            
        except Exception as e:
            logger.error(f"健康 RAG 对话错误：{e}")
            return f"抱歉，健康 RAG 查询出现错误：{str(e)}"
    
    def do_chat_with_tools(self, message: str, chat_id: str = "default") -> str:
        """
        调用工具的对话
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            AI 回复
        """
        try:
            logger.info(f"健康工具调用对话请求：{message[:50]}...")
            
            # 这里应该实现工具调用逻辑
            return f"使用健康工具后的回答：{message}"
            
        except Exception as e:
            logger.error(f"健康工具调用对话错误：{e}")
            return f"抱歉，健康工具调用出现错误：{str(e)}"
    
    def do_chat_with_mcp(self, message: str, chat_id: str = "default") -> str:
        """
        调用 MCP 服务的对话
        
        Args:
            message: 用户消息
            chat_id: 对话 ID
            
        Returns:
            AI 回复
        """
        try:
            logger.info(f"健康 MCP 服务对话请求：{message[:50]}...")
            
            # 这里应该实现 MCP 服务调用逻辑
            return f"使用健康 MCP 服务后的回答：{message}"
            
        except Exception as e:
            logger.error(f"健康 MCP 服务对话错误：{e}")
            return f"抱歉，健康 MCP 服务调用出现错误：{str(e)}"
