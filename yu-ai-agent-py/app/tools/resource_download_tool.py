"""
资源下载工具
用于下载网络资源
"""
import os
import requests
from pathlib import Path
from loguru import logger


class ResourceDownloadTool:
    """资源下载工具类"""
    
    def __init__(self):
        """初始化资源下载工具"""
        self.file_dir = os.path.join(os.getcwd(), "tmp", "download")
        # 创建目录
        os.makedirs(self.file_dir, exist_ok=True)
    
    def download_resource(self, url: str, file_name: str) -> str:
        """
        下载资源
        
        Args:
            url: 资源 URL
            file_name: 保存的文件名
            
        Returns:
            下载结果
        """
        try:
            file_path = os.path.join(self.file_dir, file_name)
            
            # 确保目录存在
            os.makedirs(self.file_dir, exist_ok=True)
            
            # 发送 HTTP 请求下载资源
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # 写入文件
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"资源下载成功：{file_path}")
            return f"Resource downloaded successfully to: {file_path}"
            
        except Exception as e:
            logger.error(f"下载资源错误：{e}")
            return f"Error downloading resource: {str(e)}"
