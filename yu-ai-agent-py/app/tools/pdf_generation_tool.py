"""
PDF 生成工具
用于生成 PDF 文件
"""
import os
from pathlib import Path
from loguru import logger


class PDFGenerationTool:
    """PDF 生成工具类"""
    
    def __init__(self):
        """初始化 PDF 生成工具"""
        self.file_dir = os.path.join(os.getcwd(), "tmp", "pdf")
        # 创建目录
        os.makedirs(self.file_dir, exist_ok=True)
    
    def generate_pdf(self, file_name: str, content: str) -> str:
        """
        生成 PDF 文件
        
        Args:
            file_name: 文件名
            content: PDF 内容
            
        Returns:
            生成结果
        """
        try:
            file_path = os.path.join(self.file_dir, file_name)
            
            # 确保目录存在
            os.makedirs(self.file_dir, exist_ok=True)
            
            # 使用 reportlab 生成 PDF（需要安装 reportlab）
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.pdfgen import canvas
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont
                
                # 创建 PDF
                c = canvas.Canvas(file_path, pagesize=A4)
                width, height = A4
                
                # 注册中文字体（如果有的话）
                # font_path = Path("src/main/resources/static/fonts/simsun.ttf").resolve()
                # pdfmetrics.registerFont(TTFont('SimSun', str(font_path)))
                # c.setFont('SimSun', 12)
                
                # 写入内容（简单实现，实际应该处理中文和分页）
                y_position = height - 50
                lines = content.split('\n')
                
                for line in lines:
                    if y_position < 50:
                        c.showPage()
                        y_position = height - 50
                    
                    # 绘制文本行
                    c.drawString(50, y_position, line)
                    y_position -= 20
                
                # 保存 PDF
                c.save()
                
                logger.info(f"PDF 生成成功：{file_path}")
                return f"PDF generated successfully to: {file_path}"
                
            except ImportError:
                # 如果没有安装 reportlab，使用简单文本文件替代
                logger.warning("未安装 reportlab，使用文本文件替代")
                txt_path = file_path.replace('.pdf', '.txt')
                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return f"PDF 生成失败（缺少 reportlab），已保存为文本文件：{txt_path}"
                
        except Exception as e:
            logger.error(f"生成 PDF 错误：{e}")
            return f"Error generating PDF: {str(e)}"
