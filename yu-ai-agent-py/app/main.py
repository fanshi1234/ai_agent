"""
Yu-AI-Agent Python 主应用

FastAPI 应用入口
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from loguru import logger
import sys
from contextlib import asynccontextmanager
import os

from .controller.ai_controller import router as ai_router
from .controller.health_controller import router as health_router
from .controller.user_controller import router as user_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    # 启动事件
    logger.info("🚀 Yu-AI-Agent Python 启动中...")
    logger.info("📖 API 文档：http://localhost:8122/docs")
    logger.info("❤️  健康检查：http://localhost:8122/api/health")
    
    yield
    
    # 关闭事件
    logger.info("👋 Yu-AI-Agent Python 正在关闭...")


def create_app() -> FastAPI:
    """
    创建 FastAPI 应用实例
    
    Returns:
        FastAPI 应用
    """
    # 创建应用
    app = FastAPI(
        title="Yu-AI-Agent",
        description="AI 超级智能体 - Python 版本",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # 配置 CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应该限制具体域名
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
    
    # 注册路由
    app.include_router(ai_router, prefix="/api")
    app.include_router(health_router, prefix="/api")
    app.include_router(user_router, prefix="/api")
    
    # 挂载静态文件
    static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
    if os.path.exists(static_dir):
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
        
        # 添加通配符路由，处理前端 SPA 路由
        @app.get("/{path:path}")
        async def catch_all(path: str):
            index_path = os.path.join(static_dir, "index.html")
            if os.path.exists(index_path):
                return FileResponse(index_path)
            else:
                return {"detail": "Not Found"}
    
    return app


# 创建应用实例
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    # 运行服务
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8122,
        reload=True,
        log_level="info"
    )
