"""
文件操作工具

提供文件读写、删除、列表查看等功能
"""

import os
from pathlib import Path
from loguru import logger
from typing import List
from ..constant.file_constant import FileConstant


class FileOperationTool:
    """文件操作工具类"""
    
    def __init__(self):
        """初始化文件操作工具"""
        self.file_dir = FileConstant.FILE_SAVE_DIR + "/file"
        # 创建目录
        os.makedirs(self.file_dir, exist_ok=True)
    
    def read_file(self, file_name: str) -> str:
        """
        读取文件内容
        
        Args:
            file_name: 文件名
            
        Returns:
            文件内容
        """
        file_path = os.path.join(self.file_dir, file_name)
        try:
            path = Path(file_path)
            
            if not path.exists():
                return f"Error reading file: 文件不存在：{file_name}"
            
            if not path.is_file():
                return f"Error reading file: 不是文件：{file_name}"
            
            content = path.read_text(encoding='utf-8')
            logger.info(f"已读取文件：{file_name}")
            return content
            
        except Exception as e:
            logger.error(f"读取文件失败：{e}")
            return f"Error reading file: {str(e)}"
    
    def write_file(self, file_name: str, content: str) -> str:
        """
        写入文件内容
        
        Args:
            file_name: 文件名
            content: 文件内容
            
        Returns:
            操作结果
        """
        file_path = os.path.join(self.file_dir, file_name)
        try:
            path = Path(file_path)
            
            # 创建父目录（如果不存在）
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # 写入内容
            path.write_text(content, encoding='utf-8')
            logger.info(f"已写入文件：{file_name}")
            return f"File written successfully to: {file_path}"
            
        except Exception as e:
            logger.error(f"写入文件失败：{e}")
            return f"Error writing to file: {str(e)}"


# 保持向后兼容的函数
def read_file(file_path: str, encoding: str = "utf-8") -> str:
    """
    读取文件内容
    
    Args:
        file_path: 文件路径
        encoding: 文件编码
        
    Returns:
        文件内容
    """
    try:
        path = Path(file_path)
        
        if not path.exists():
            return f"错误：文件不存在：{file_path}"
        
        if not path.is_file():
            return f"错误：不是文件：{file_path}"
        
        content = path.read_text(encoding=encoding)
        logger.info(f"已读取文件：{file_path}")
        return content
        
    except Exception as e:
        logger.error(f"读取文件失败：{e}")
        return f"读取文件失败：{str(e)}"


def write_file(file_path: str, content: str, encoding: str = "utf-8") -> str:
    """
    写入文件内容
    
    Args:
        file_path: 文件路径
        content: 文件内容
        encoding: 文件编码
        
    Returns:
        操作结果
    """
    try:
        path = Path(file_path)
        
        # 创建父目录（如果不存在）
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入内容
        path.write_text(content, encoding=encoding)
        logger.info(f"已写入文件：{file_path}")
        return f"文件写入成功：{file_path}"
        
    except Exception as e:
        logger.error(f"写入文件失败：{e}")
        return f"写入文件失败：{str(e)}"


def delete_file(file_path: str) -> str:
    """
    删除文件
    
    Args:
        file_path: 文件路径
        
    Returns:
        操作结果
    """
    try:
        path = Path(file_path)
        
        if not path.exists():
            return f"错误：文件不存在：{file_path}"
        
        if not path.is_file():
            return f"错误：不是文件：{file_path}"
        
        path.unlink()
        logger.info(f"已删除文件：{file_path}")
        return f"文件删除成功：{file_path}"
        
    except Exception as e:
        logger.error(f"删除文件失败：{e}")
        return f"删除文件失败：{str(e)}"


def list_files(directory: str, pattern: str = "*") -> str:
    """
    列出目录中的文件
    
    Args:
        directory: 目录路径
        pattern: 文件匹配模式
        
    Returns:
        文件列表
    """
    try:
        path = Path(directory)
        
        if not path.exists():
            return f"错误：目录不存在：{directory}"
        
        if not path.is_dir():
            return f"错误：不是目录：{directory}"
        
        # 获取文件列表
        files = list(path.glob(pattern))
        
        if not files:
            return f"目录为空：{directory}"
        
        # 格式化输出
        result = [f"目录：{directory}", "=" * 50]
        for file in files:
            file_type = "📁 目录" if file.is_dir() else "📄 文件"
            file_size = f"({file.stat().st_size} bytes)" if file.is_file() else ""
            result.append(f"{file_type} {file.name} {file_size}")
        
        return "\n".join(result)
        
    except Exception as e:
        logger.error(f"列出文件失败：{e}")
        return f"列出文件失败：{str(e)}"
