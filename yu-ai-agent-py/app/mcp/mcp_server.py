"""
MCP 服务主应用

提供 MCP 协议的 FastAPI 服务
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from .image_search_tool import ImageSearchTool

# 加载环境变量
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    # 启动事件
    logger.info("🚀 MCP Server 启动中...")
    logger.info("📖 API 文档：http://localhost:8127/docs")
    
    yield
    
    # 关闭事件
    logger.info("👋 MCP Server 正在关闭...")


def create_app() -> FastAPI:
    """
    创建 FastAPI 应用实例
    
    Returns:
        FastAPI 应用
    """
    # 创建应用
    app = FastAPI(
        title="Yu Image Search MCP Server",
        description="图像搜索 MCP 服务 - Python 版本",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 配置日志
    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    
    # 创建工具实例
    image_search_tool = ImageSearchTool()
    
    # 注册路由
    @app.get("/api/mcp/image/search", tags=["MCP"])
    async def search_images(
        query: str = Query(..., description="搜索关键词")
    ):
        """
        搜索图片
        
        Args:
            query: 搜索关键词
            
        Returns:
            图片 URL 列表
        """
        logger.info(f"收到图片搜索请求：{query}")
        
        try:
            result = image_search_tool.search_image(query)
            return {"query": query, "results": result.split(",") if result else []}
        except Exception as e:
            logger.error(f"搜索失败：{e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/mcp/health", tags=["Health"])
    async def health_check():
        """
        健康检查
        
        Returns:
            健康状态
        """
        return {"status": "healthy", "service": "yu-image-search-mcp-server"}
    
    return app


# 创建应用实例
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    # 获取端口配置
    port = int(os.getenv("MCP_SERVER_PORT", "8127"))
    
    # 运行服务
    uvicorn.run(
        "app.mcp.mcp_server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
