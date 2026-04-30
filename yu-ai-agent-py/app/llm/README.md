# LLM 模块

提供与大语言模型（LLM）交互的客户端和相关工具。

## 功能特性

- ✅ 统一的聊天客户端接口
- ✅ 支持多个 AI 模型配置
- ✅ 灵活的参数配置（temperature、top_p、max_tokens）
- ✅ 完善的错误处理和日志记录
- ✅ 预定义的模型配置（恋爱大师、健康大师、RAG）

## 模块结构

```
app/llm/
├── __init__.py           # 模块导出
├── chat_client.py         # 聊天客户端实现
├── model_config.py       # 模型配置管理
└── example_usage.py      # 使用示例
```

## 快速开始

### 1. 基础使用

```python
from app.llm import DashScopeChatClient

client = DashScopeChatClient(model="qwen3.5-plus")
response = client.invoke("你好，请介绍一下自己")
print(response.content)
```

### 2. 使用预定义配置

```python
from app.llm import DashScopeChatClient
from app.llm.model_config import get_love_model_config

config = get_love_model_config()
client = DashScopeChatClient(
    model=config.model_name,
    temperature=config.temperature
)
response = client.invoke("我最近单身，如何脱单？")
```

### 3. 自定义参数

```python
client = DashScopeChatClient(
    model="qwen3.5-plus",
    temperature=0.5,
    top_p=0.9,
    max_tokens=1000
)
```

## 支持的模型

| 应用场景 | 环境变量 | 默认模型 |
|---------|---------|---------|
| 恋爱大师 | `LOVE_MODEL` | `qwen3.5-plus` |
| 健康大师 | `HEALTH_MODEL` | `qwen3.5-plus-2026-02-15` |
| RAG 知识库 | `RAG_MODEL` | `qwen3.5-397b-a17b` |
| 默认 | `AI_MODEL` | `qwen-plus` |

## API 文档

### DashScopeChatClient

#### 初始化参数

- `model` (str): 模型名称，默认 `"qwen3.5"`
- `api_key` (Optional[str]): API Key，默认从环境变量 `DASHSCOPE_API_KEY` 读取
- `temperature` (float): 温度参数，范围 0-2，默认 0.7
- `top_p` (float): top_p 参数，范围 0-1，默认 0.8
- `max_tokens` (int): 最大 token 数，默认 2000

#### 方法

- `invoke(prompt: str) -> ChatResponse`: 发送对话请求

### ModelConfig

模型配置数据类。

#### 属性

- `model_name` (str): 模型名称
- `temperature` (float): 温度参数
- `top_p` (float): top_p 参数
- `max_tokens` (int): 最大 token 数

### 配置获取函数

- `get_love_model_config()`: 获取恋爱大师模型配置
- `get_health_model_config()`: 获取健康大师模型配置
- `get_rag_model_config()`: 获取 RAG 模型配置
- `get_default_model_config()`: 获取默认模型配置
- `get_model_config(model_type, ...)`: 通用配置获取函数

## 集成示例

### 在 RAG 模块中使用

```python
from app.llm import DashScopeChatClient
from app.llm.model_config import get_rag_model_config

config = get_rag_model_config()
client = DashScopeChatClient(
    model=config.model_name,
    temperature=0.3
)

# 提取关键词
prompt = f"请从以下文档中提取前 5 个关键词：\n{document}"
response = client.invoke(prompt)
keywords = response.content.split(',')
```

### 在恋爱大师中使用

```python
from app.llm import DashScopeChatClient
from app.llm.model_config import get_love_model_config

config = get_love_model_config()
client = DashScopeChatClient(model=config.model_name)

# 恋爱咨询
response = client.invoke("我和女朋友最近经常吵架，怎么办？")
```

### 在健康大师中使用

```python
from app.llm import DashScopeChatClient
from app.llm.model_config import get_health_model_config

config = get_health_model_config()
client = DashScopeChatClient(model=config.model_name)

# 健康咨询
response = client.invoke("如何改善睡眠质量？")
```

## 环境变量配置

在 `.env` 文件中配置：

```env
DASHSCOPE_API_KEY=your-dashscope-api-key

LOVE_MODEL=qwen3.5-plus
HEALTH_MODEL=qwen3.5-plus-2026-02-15
RAG_MODEL=qwen3.5-397b-a17b
AI_MODEL=qwen-plus

AI_TEMPERATURE=0.7
```

## 错误处理

模块内置了完善的错误处理机制：

```python
try:
    client = DashScopeChatClient(model="invalid-model")
    response = client.invoke("测试")
    print(response.content)
except Exception as e:
    print(f"发生错误: {e}")
```

## 日志记录

模块使用 `loguru` 记录重要操作：

```python
from loguru import logger

logger.info("LLM 模块初始化")
logger.info(f"使用模型: {model_name}")
logger.error(f"AI 调用失败: {error}")
```

## 性能优化建议

1. **复用客户端实例**：避免频繁创建客户端
2. **合理设置参数**：根据场景调整 temperature 和 top_p
3. **使用缓存**：对重复查询结果进行缓存
4. **批量处理**：对大量文档进行批量关键词提取

## 运行示例

```bash
# 运行使用示例
python -m app.llm.example_usage
```

## 注意事项

1. 确保 `DASHSCOPE_API_KEY` 环境变量已正确配置
2. 模型名称必须与 DashScope 支持的模型一致
3. 注意 API 调用的频率限制
4. 合理设置 max_tokens 避免超出限制

## 未来扩展

- [ ] 添加流式输出支持
- [ ] 添加对话历史管理
- [ ] 添加多轮对话支持
- [ ] 添加更多模型提供商支持
- [ ] 添加性能监控和统计

## 贡献

欢迎提交 Issue 和 Pull Request！
