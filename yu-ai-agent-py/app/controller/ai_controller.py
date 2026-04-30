"""
AI API 控制器

提供 AI 相关的 API 接口
"""

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from loguru import logger
from typing import Optional

from ..app.love_app import LoveApp
from ..app.health_app import HealthApp
from ..agent.yu_manus import YuManus

router = APIRouter(prefix="/ai", tags=["AI"])

# 全局变量存储应用实例
love_app_instance: Optional[LoveApp] = None
health_app_instance: Optional[HealthApp] = None


def get_love_app() -> LoveApp:
    """获取或创建 LoveApp 实例"""
    global love_app_instance
    if love_app_instance is None:
        love_app_instance = LoveApp()
    return love_app_instance


def get_health_app() -> HealthApp:
    """获取或创建 HealthApp 实例"""
    global health_app_instance
    if health_app_instance is None:
        health_app_instance = HealthApp()
    return health_app_instance


@router.get("/love_app/chat/sync")
async def chat_with_love_app_sync(
    message: str = Query(..., description="用户消息"),
    chat_id: str = Query("default", description="对话 ID")
):
    """
    AI 恋爱大师同步对话
    
    Args:
        message: 用户消息
        chat_id: 对话 ID
        
    Returns:
        AI 回复
    """
    logger.info(f"收到恋爱大师同步请求：{message[:50]}...")
    
    love_app = get_love_app()
    response = love_app.do_chat(message, chat_id)
    
    return {"content": response}


@router.get("/love_app/chat/sse")
async def chat_with_love_app_sse(
    message: str = Query(..., description="用户消息"),
    chat_id: str = Query("default", description="对话 ID")
):
    """
    AI 恋爱大师 SSE 流式对话
    
    Args:
        message: 用户消息
        chat_id: 对话 ID
        
    Returns:
        SSE StreamingResponse
    """
    logger.info(f"收到恋爱大师 SSE 请求：{message[:50]}...")
    
    love_app = get_love_app()
    return love_app.do_chat_sse(message, chat_id)


@router.get("/manus/chat")
async def chat_with_manus(
    message: str = Query(..., description="用户消息")
):
    """
    AI 超级智能体对话
    
    Args:
        message: 用户消息
        
    Returns:
        SSE StreamingResponse
    """
    logger.info(f"收到超级智能体请求：{message[:50]}...")
    
    # 创建 YuManus 实例
    manus = YuManus(available_tools=[])
    
    # 返回 SSE 流
    return manus.run_sse(message)


@router.post("/love_app/chat/clear")
async def clear_chat_memory(chat_id: str = Query(..., description="对话 ID")):
    """
    清空对话记忆
    
    Args:
        chat_id: 对话 ID
        
    Returns:
        操作结果
    """
    logger.info(f"清空对话记忆：{chat_id}")
    
    love_app = get_love_app()
    love_app.clear_chat_memory(chat_id)
    
    return {"message": f"已清空对话记忆：{chat_id}"}


@router.get("/health_app/chat/sync")
async def chat_with_health_app_sync(
    message: str = Query(..., description="用户消息"),
    chat_id: str = Query("default", description="对话 ID")
):
    """
    AI 健康大师同步对话
    
    Args:
        message: 用户消息
        chat_id: 对话 ID
        
    Returns:
        AI 回复
    """
    logger.info(f"收到健康大师同步请求：{message[:50]}...")
    
    health_app = get_health_app()
    response = health_app.do_chat(message, chat_id)
    
    return {"content": response}


@router.get("/health_app/chat/sse")
async def chat_with_health_app_sse(
    message: str = Query(..., description="用户消息"),
    chat_id: str = Query("default", description="对话 ID")
):
    """
    AI 健康大师 SSE 流式对话
    
    Args:
        message: 用户消息
        chat_id: 对话 ID
        
    Returns:
        SSE StreamingResponse
    """
    logger.info(f"收到健康大师 SSE 请求：{message[:50]}...")
    
    health_app = get_health_app()
    return health_app.do_chat_sse(message, chat_id)


@router.post("/health_app/chat/clear")
async def clear_health_chat_memory(chat_id: str = Query(..., description="对话 ID")):
    """
    清空健康对话记忆
    
    Args:
        chat_id: 对话 ID
        
    Returns:
        操作结果
    """
    logger.info(f"清空健康对话记忆：{chat_id}")
    
    health_app = get_health_app()
    health_app._save_chat_memory(chat_id, "", "")  # 简化实现
    
    return {"message": f"已清空健康对话记忆：{chat_id}"}
