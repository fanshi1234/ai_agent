"""
健康检查控制器

提供服务健康状态检查接口
"""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """
    健康检查接口
    
    Returns:
        健康状态
    """
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "service": "Yu-AI-Agent Python"
    }


@router.get("/ping")
async def ping():
    """
    Ping 测试
    
    Returns:
        pong
    """
    return {"message": "pong"}
