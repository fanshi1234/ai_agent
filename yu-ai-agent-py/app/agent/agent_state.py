"""
智能体状态枚举
"""

from enum import Enum


class AgentState(str, Enum):
    """AI 智能体执行状态"""
    
    IDLE = "idle"          # 空闲状态
    RUNNING = "running"    # 运行中状态
    FINISHED = "finished"  # 已完成状态
    ERROR = "error"        # 错误状态
