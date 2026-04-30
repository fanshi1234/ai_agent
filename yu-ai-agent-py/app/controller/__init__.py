"""
API 控制器模块

提供 RESTful API 接口
"""

from .ai_controller import router as ai_router
from .health_controller import router as health_router

__all__ = ["ai_router", "health_router"]
