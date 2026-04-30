"""
网页抓取工具
用于抓取网页内容
"""
import requests
from loguru import logger


class WebScrapingTool:
    """网页抓取工具类"""
    
    def scrape_web_page(self, url: str) -> str:
        """
        抓取网页内容
        
        Args:
            url: 网页 URL
            
        Returns:
            网页 HTML 内容
        """
        try:
            # 发送 HTTP 请求
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # 设置正确的编码
            response.encoding = response.apparent_encoding
            
            html_content = response.text
            logger.info(f"网页抓取成功：{url[:50]}...")
            return html_content
            
        except Exception as e:
            logger.error(f"抓取网页错误：{e}")
            return f"Error scraping web page: {str(e)}"
