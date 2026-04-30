"""
抽象基础代理类，用于管理代理状态和执行流程。
提供状态转换、内存管理和基于步骤的执行循环的基础功能。
子类必须实现 step 方法。
"""
from typing import List, Dict, Any
from loguru import logger
from .agent_state import AgentState


class BaseAgent:
    """基础 Agent 类"""
    
    def __init__(
        self,
        name: str = "BaseAgent",
        system_prompt: str = "",
        next_step_prompt: str = "",
        max_steps: int = 10
    ):
        """
        初始化基础代理
        
        Args:
            name: 代理名称
            system_prompt: 系统提示词
            next_step_prompt: 下一步提示词
            max_steps: 最大执行步骤
        """
        self.name = name
        self.system_prompt = system_prompt
        self.next_step_prompt = next_step_prompt
        self.state = AgentState.IDLE
        self.current_step = 0
        self.max_steps = max_steps
        self.message_list: List[Dict[str, str]] = []
    
    def run(self, user_prompt: str) -> str:
        """
        运行代理
        
        Args:
            user_prompt: 用户提示词
            
        Returns:
            执行结果
        """
        # 1. 基础校验
        if self.state != AgentState.IDLE:
            raise RuntimeError(f"Cannot run agent from state: {self.state}")
        
        if not user_prompt or not user_prompt.strip():
            raise RuntimeError("Cannot run agent with empty user prompt")
        
        # 2. 执行，更改状态
        self.state = AgentState.RUNNING
        self.message_list.append({"role": "user", "content": user_prompt})
        
        # 保存结果列表
        results = []
        try:
            # 执行循环
            for i in range(self.max_steps):
                if self.state == AgentState.FINISHED:
                    break
                
                step_number = i + 1
                self.current_step = step_number
                logger.info(f"Executing step {step_number}/{self.max_steps}")
                
                # 单步执行
                step_result = self.step()
                result = f"Step {step_number}: {step_result}"
                results.append(result)
            
            # 检查是否超出步骤限制
            if self.current_step >= self.max_steps:
                self.state = AgentState.FINISHED
                results.append(f"Terminated: Reached max steps ({self.max_steps})")
            
            return "\n".join(results)
            
        except Exception as e:
            self.state = AgentState.ERROR
            logger.error(f"Error executing agent: {e}")
            return f"执行错误：{str(e)}"
        finally:
            # 3. 清理资源
            self.cleanup()
    
    def step(self) -> str:
        """
        执行单个步骤（子类必须实现）
        
        Returns:
            步骤执行结果
        """
        raise NotImplementedError("Subclasses must implement step() method")
    
    def cleanup(self):
        """清理资源"""
        logger.info(f"{self.name} 清理资源")
