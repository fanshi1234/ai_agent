"""
终端操作工具
用于执行系统命令
"""
import subprocess
import platform
from loguru import logger


class TerminalOperationTool:
    """终端操作工具类"""
    
    def execute_terminal_command(self, command: str) -> str:
        """
        执行终端命令
        
        Args:
            command: 要执行的命令
            
        Returns:
            命令执行结果
        """
        output = []
        try:
            # 根据操作系统选择命令执行方式
            system = platform.system()
            
            if system == "Windows":
                # Windows 系统
                process = subprocess.Popen(
                    ["cmd", "/c", command],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding='gbk'  # Windows 中文编码
                )
            else:
                # Linux/Mac 系统
                process = subprocess.Popen(
                    ["/bin/bash", "-c", command],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            # 获取输出
            stdout, stderr = process.communicate()
            
            if stdout:
                output.append(stdout)
            
            if stderr:
                output.append(f"错误：{stderr}")
            
            if process.returncode != 0:
                output.append(f"命令执行失败，退出码：{process.returncode}")
            
            result = "\n".join(output)
            logger.info(f"命令执行完成：{command[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"执行命令错误：{e}")
            return f"Error executing command: {str(e)}"
