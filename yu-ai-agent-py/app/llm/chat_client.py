from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Protocol
import os
import dashscope
from loguru import logger


@dataclass
class ChatResponse:
    content: str
    raw: object | None = None


class ChatClient(Protocol):
    def invoke(self, prompt: str) -> ChatResponse: ...


class DashScopeChatClient:
    def __init__(
        self, 
        model: str = "qwen3.5", 
        api_key: Optional[str] = None,
        temperature: float = 0.7,
        top_p: float = 0.8,
        max_tokens: int = 2000
    ):
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        self.max_tokens = max_tokens
        dashscope.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        logger.info(f"DashScopeChatClient 初始化: model={model}, temperature={temperature}")

    def invoke(self, prompt: str) -> ChatResponse:
        response = dashscope.Generation.call(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            result_format="message",
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
        )
        try:
            text = response.output.choices[0].message.content
        except Exception as e:
            logger.error(f"解析 AI 响应失败: {e}")
            text = str(response)
        return ChatResponse(content=text, raw=response)
