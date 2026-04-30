# Yu Image Search MCP Server

图像搜索 MCP 服务，提供基于 Pexels API 的图片搜索功能。

## 功能特性

- 🔍 从 Pexels API 搜索图片
- 🚀 FastAPI 提供 RESTful API 接口
- 📦 符合 MCP (Model Context Protocol) 规范
- 🔑 支持环境变量配置 API Key

## 目录结构

```
app/mcp/
├── __init__.py              # MCP 模块初始化
├── image_search_tool.py     # 图像搜索工具实现
├── mcp_server.py           # MCP 服务主应用
└── config.yaml             # 配置文件
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```bash
# Pexels API Key（图片搜索）
# 获取地址：https://www.pexels.com/api/
PEXELS_API_KEY=your-pexels-api-key

# MCP 服务端口
MCP_SERVER_PORT=8127
```

## 启动服务

### 方式一：直接运行

```bash
cd e:\yu-ai-agent\yu-ai-agent-py
python -m app.mcp.mcp_server
```

### 方式二：使用 uvicorn

```bash
uvicorn app.mcp.mcp_server:app --host 0.0.0.0 --port 8127 --reload
```

## API 接口

### 1. 搜索图片

**GET** `/api/mcp/image/search`

**参数：**
- `query` (required): 搜索关键词

**示例：**
```bash
curl "http://localhost:8127/api/mcp/image/search?query=nature"
```

**响应：**
```json
{
  "query": "nature",
  "results": [
    "https://images.pexels.com/photos/...",
    "https://images.pexels.com/photos/..."
  ]
}
```

### 2. 健康检查

**GET** `/api/mcp/health`

**示例：**
```bash
curl "http://localhost:8127/api/mcp/health"
```

**响应：**
```json
{
  "status": "healthy",
  "service": "yu-image-search-mcp-server"
}
```

## 使用示例

### Python 代码调用

```python
from app.mcp.image_search_tool import ImageSearchTool

# 创建工具实例
tool = ImageSearchTool()

# 搜索图片
result = tool.search_image("computer")
print(f"搜索结果：{result}")

# 搜索中等尺寸图片
images = tool.search_medium_images("nature", page=1, per_page=10)
for img in images:
    print(img)
```

### 在 YuManus 中使用

```python
from app.agent.yu_manus import YuManus
from app.mcp.image_search_tool import ImageSearchTool

# 创建图像搜索工具
image_search = ImageSearchTool()

# 创建 YuManus 实例并注册工具
manus = YuManus(
    available_tools=[
        {
            "name": "search_image",
            "description": "Search images from web",
            "function": image_search.search_image
        }
    ]
)

# 运行任务
result = manus.run("帮我搜索一些关于自然风光的图片")
```

## 测试

运行单元测试：

```bash
pytest tests/test_image_search_tool.py -v
```

## 获取 Pexels API Key

1. 访问 https://www.pexels.com/api/
2. 注册账号
3. 创建应用获取 API Key
4. 将 API Key 配置到环境变量中

## 注意事项

- 请妥善保管 API Key，不要提交到版本控制
- 免费 API Key 有调用次数限制，请注意使用频率
- 生产环境建议配置合适的 CORS 策略

## 技术栈

- **FastAPI**: 现代高性能 Web 框架
- **Requests**: HTTP 请求库
- **Pydantic**: 数据验证
- **Loguru**: 日志管理
- **python-dotenv**: 环境变量管理

## 相关文档

- [Pexels API 文档](https://www.pexels.com/api/documentation/)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [MCP 规范](https://modelcontextprotocol.io/)
