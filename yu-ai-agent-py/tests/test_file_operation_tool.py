"""
文件操作工具测试
"""
import pytest
import os
from pathlib import Path
from app.tools.file_operation_tool import FileOperationTool


class TestFileOperationTool:
    """文件操作工具测试类"""
    
    @pytest.fixture
    def tool(self):
        """创建工具实例"""
        return FileOperationTool()
    
    def test_write_and_read_file(self, tool):
        """测试文件写入和读取"""
        # 写入文件
        test_content = "测试内容"
        write_result = tool.write_file("test.txt", test_content)
        assert "File written successfully" in write_result
        
        # 读取文件
        read_result = tool.read_file("test.txt")
        assert test_content in read_result
    
    def test_read_nonexistent_file(self, tool):
        """测试读取不存在的文件"""
        result = tool.read_file("nonexistent.txt")
        assert "Error reading file" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
