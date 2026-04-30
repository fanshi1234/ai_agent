"""
模型配置模块
提供模型配置管理和获取功能
"""
from dataclasses import dataclass
from typing import Optional
import os
from loguru import logger


@dataclass
class ModelConfig:
    """模型配置类"""
    model_name: str
    temperature: float = 0.7
    top_p: float = 0.8
    max_tokens: int = 2000
    
    def __post_init__(self):
        """初始化后验证参数"""
        if not self.model_name:
            raise ValueError("模型名称不能为空")
        if not 0 <= self.temperature <= 2:
            raise ValueError("temperature 必须在 0-2 之间")
        if not 0 <= self.top_p <= 1:
            raise ValueError("top_p 必须在 0-1 之间")


def get_model_config(
    model_type: str = "default",
    model_name: Optional[str] = None,
    temperature: Optional[float] = None,
    top_p: Optional[float] = None,
    max_tokens: Optional[int] = None
) -> ModelConfig:
    """
    获取模型配置
    
    Args:
        model_type: 模型类型 (love|health|rag|default)
        model_name: 模型名称（可选，覆盖默认值）
        temperature: 温度参数（可选）
        top_p: top_p 参数（可选）
        max_tokens: 最大 token 数（可选）
    
    Returns:
        ModelConfig 实例
    
    Raises:
        ValueError: 当模型类型无效时
    """
    model_mapping = {
        "love": os.getenv("LOVE_MODEL", "qwen3.5-plus"),
        "health": os.getenv("HEALTH_MODEL", "qwen3.5-plus-2026-02-15"),
        "rag": os.getenv("RAG_MODEL", "qwen3.5-397b-a17b"),
        "default": os.getenv("AI_MODEL", "qwen3.5-flash-2026-02-23"),
    }
    
    if model_type not in model_mapping:
        raise ValueError(f"无效的模型类型: {model_type}，可选值: {list(model_mapping.keys())}")
    
    final_model_name = model_name or model_mapping[model_type]
    final_temperature = temperature if temperature is not None else float(os.getenv("AI_TEMPERATURE", "0.7"))
    final_top_p = top_p if top_p is not None else 0.8
    final_max_tokens = max_tokens if max_tokens is not None else 2000
    
    config = ModelConfig(
        model_name=final_model_name,
        temperature=final_temperature,
        top_p=final_top_p,
        max_tokens=final_max_tokens
    )
    
    logger.info(f"获取模型配置: type={model_type}, model={final_model_name}")
    return config


def get_love_model_config() -> ModelConfig:
    """获取恋爱大师模型配置"""
    return get_model_config("love")


def get_health_model_config() -> ModelConfig:
    """获取健康大师模型配置"""
    return get_model_config("health")


def get_rag_model_config() -> ModelConfig:
    """获取 RAG 模型配置"""
    return get_model_config("rag")


def get_default_model_config() -> ModelConfig:
    """获取默认模型配置"""
    return get_model_config("default")
