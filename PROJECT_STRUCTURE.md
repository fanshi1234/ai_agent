# Yu-AI-Agent 项目结构详细分析

> 本文档详细分析了 Yu-AI-Agent 项目的四个核心文件夹，包括文件结构、功能说明和技术栈。

## 📁 项目总览

本项目是一个全栈 AI 应用平台，包含以下核心组件：

1. **`e:\yu-ai-agent\src`** - 主后端项目（AI 恋爱大师 + 超级智能体）
2. **`e:\yu-ai-agent\target`** - 编译输出目录
3. **`e:\yu-ai-agent\yu-image-search-mcp-server`** - MCP 图像搜索服务
4. **`e:\yu-ai-agent\yu-ai-agent-frontend`** - Vue3 前端应用

---

## 1️⃣ `e:\yu-ai-agent\src` - 主后端项目

### 📌 项目概述

**核心功能**：提供 AI 恋爱大师应用和超级智能体（YuManus）的完整后端服务

**运行端口**：`8123`

**Context Path**：`/api`

**完整访问地址**：`http://localhost:8123/api`

### 📂 文件结构

```
src/
├── .mvn/wrapper/maven-wrapper.properties    # Maven Wrapper 配置
├── main/
│   ├── java/com/yupi/yuaiagent/            # Java 源代码目录
│   │   ├── YuAiAgentApplication.java       # Spring Boot 主启动类
│   │   ├── advisor/                        # AI 对话增强器
│   │   │   ├── MyLoggerAdvisor.java        # 自定义日志增强器
│   │   │   └── ReReadingAdvisor.java       # 重读增强器
│   │   ├── agent/                          # AI 智能体
│   │   │   ├── BaseAgent.java              # 智能体基类
│   │   │   ├── ReActAgent.java             # ReAct 模式智能体
│   │   │   ├── ToolCallAgent.java          # 工具调用智能体
│   │   │   ├── YuManus.java                # 超级智能体实现
│   │   │   └── model/AgentState.java       # 智能体状态模型
│   │   ├── app/                            # AI 应用
│   │   │   └── LoveApp.java                # AI 恋爱大师应用
│   │   ├── chatmemory/                     # 对话记忆
│   │   │   └── FileBasedChatMemory.java    # 基于文件的对话记忆
│   │   ├── config/                         # 配置类
│   │   │   └── CorsConfig.java             # 跨域配置
│   │   ├── constant/                       # 常量定义
│   │   │   └── FileConstant.java           # 文件相关常量
│   │   ├── controller/                     # REST 控制器
│   │   │   ├── AiController.java           # AI 核心接口
│   │   │   └── HealthController.java       # 健康检查接口
│   │   ├── demo/invoke/                    # AI 调用示例
│   │   │   ├── HttpAiInvoke.java           # HTTP 方式调用
│   │   │   ├── LangChainAiInvoke.java      # LangChain 调用
│   │   │   ├── OllamaAiInvoke.java         # Ollama 本地模型调用
│   │   │   ├── SdkAiInvoke.java            # SDK 调用
│   │   │   ├── SpringAiAiInvoke.java       # Spring AI 调用
│   │   │   └── TestApiKey.java             # API Key 测试
│   │   ├── demo/rag/                       # RAG 示例
│   │   │   └── MultiQueryExpanderDemo.java # 多查询扩展示例
│   │   ├── rag/                            # RAG 知识库
│   │   │   ├── LoveAppContextualQueryAugmenterFactory.java
│   │   │   ├── LoveAppDocumentLoader.java  # 文档加载器
│   │   │   ├── LoveAppRagCloudAdvisorConfig.java  # 云知识库配置
│   │   │   ├── LoveAppRagCustomAdvisorFactory.java # 自定义 Advisor 工厂
│   │   │   ├── LoveAppVectorStoreConfig.java # 向量存储配置
│   │   │   ├── MyKeywordEnricher.java      # 关键词增强器
│   │   │   ├── MyTokenTextSplitter.java    # 文本分割器
│   │   │   ├── PgVectorVectorStoreConfig.java # PgVector 配置
│   │   │   └── QueryRewriter.java          # 查询重写器
│   │   └── tools/                          # AI 工具
│   │       ├── FileOperationTool.java      # 文件操作工具
│   │       ├── PDFGenerationTool.java      # PDF 生成工具
│   │       ├── ResourceDownloadTool.java   # 资源下载工具
│   │       ├── TerminalOperationTool.java  # 终端操作工具
│   │       ├── TerminateTool.java          # 终止工具
│   │       ├── ToolRegistration.java       # 工具注册
│   │       ├── WebScrapingTool.java        # 网页抓取工具
│   │       └── WebSearchTool.java          # 联网搜索工具
│   └── resources/                          # 资源文件
│       ├── application-prod.yml            # 生产环境配置
│       ├── application.yml                 # 主配置文件
│       ├── mcp-servers.json                # MCP 服务器配置
│       └── document/                       # 恋爱知识库文档
│           ├── 恋爱常见问题和回答 - 单身篇.md
│           ├── 恋爱常见问题和回答 - 恋爱篇.md
│           └── 恋爱常见问题和回答 - 已婚篇.md
└── test/                                   # 测试代码
    └── java/com/yupi/yuaiagent/
        ├── YuAiAgentApplicationTests.java  # 应用测试
        ├── agent/YuManusTest.java          # 智能体测试
        ├── app/LoveAppTest.java            # 恋爱应用测试
        ├── demo/rag/MultiQueryExpanderDemoTest.java
        ├── rag/LoveAppDocumentLoaderTest.java
        ├── rag/PgVectorVectorStoreConfigTest.java
        └── tools/                          # 工具测试
            ├── FileOperationToolTest.java
            ├── PDFGenerationToolTest.java
            ├── ResourceDownloadToolTest.java
            ├── TerminalOperationToolTest.java
            ├── WebScrapingToolTest.java
            └── WebSearchToolTest.java
```

### 🔑 核心文件详解

#### 1. **主启动类** - `YuAiAgentApplication.java`

```java
@SpringBootApplication(exclude = {
    DataSourceAutoConfiguration.class  // 排除数据库自动配置
})
public class YuAiAgentApplication {
    public static void main(String[] args) {
        SpringApplication.run(YuAiAgentApplication.class, args);
    }
}
```

**作用**：Spring Boot 应用入口，排除数据库自动配置便于开发调试

#### 2. **主配置文件** - `application.yml`

```yaml
server:
  port: 8123
  servlet:
    context-path: /api

spring:
  ai:
    dashscope:
      api-key: your-api-key  # 需替换为 DashScope API Key
      chat:
        options:
          model: qwen-plus

search-api:
  api-key: 你的 API Key  # 需替换为 SearchAPI Key
```

**作用**：配置服务器端口、AI 模型、API Keys 等

#### 3. **AI 控制器** - `AiController.java`

**提供的 API 接口**：

| 接口路径 | 方法 | 功能 | 返回类型 |
|---------|------|------|---------|
| `/ai/love_app/chat/sync` | GET | AI 恋爱大师同步对话 | String |
| `/ai/love_app/chat/sse` | GET | AI 恋爱大师流式对话 | Flux<String> |
| `/ai/love_app/chat/server_sent_event` | GET | AI 恋爱大师 SSE 事件流 | Flux<ServerSentEvent> |
| `/ai/love_app/chat/sse_emitter` | GET | AI 恋爱大师 SseEmitter | SseEmitter |
| `/ai/manus/chat` | GET | AI 超级智能体对话 | SseEmitter |

#### 4. **AI 恋爱应用** - `LoveApp.java`

**核心功能**：
- 多轮对话支持（基于 ChatMemory）
- 流式响应（SSE）
- RAG 知识库问答
- 工具调用
- MCP 服务调用
- 结构化输出（恋爱报告）

**System Prompt**：
```
扮演深耕恋爱心理领域的专家。开场向用户表明身份，告知用户可倾诉恋爱难题。
围绕单身、恋爱、已婚三种状态提问...
```

#### 5. **超级智能体** - `YuManus.java`

**继承关系**：`YuManus extends ToolCallAgent`

**核心特性**：
- 自主规划能力
- 工具调用能力
- 最大步骤数：20
- System Prompt：全能的 AI 助手，可解决任何任务

#### 6. **工具集合** (`tools/`)

| 工具类 | 功能 |
|-------|------|
| `FileOperationTool` | 文件读写、删除、列表查看 |
| `PDFGenerationTool` | 生成 PDF 文档 |
| `ResourceDownloadTool` | 下载网络资源 |
| `TerminalOperationTool` | 执行终端命令 |
| `TerminateTool` | 终止任务 |
| `WebScrapingTool` | 网页内容抓取 |
| `WebSearchTool` | 联网搜索 |

### 🛠️ 技术栈

| 技术 | 版本/用途 |
|-----|----------|
| Java | 21 |
| Spring Boot | 3.4.4 |
| Spring AI | 1.0.0 |
| Spring AI Alibaba | 1.0.0.2 |
| DashScope SDK | 2.19.1 |
| Ollama | 本地模型部署 |
| PGVector | 向量数据库 |
| MCP | 模型上下文协议 |
| LangChain4j | AI 框架 |
| Hutool | Java 工具库 |
| Knife4j | API 文档 |
| Lombok | 代码简化 |

### 🚀 启动方式

```bash
cd e:\yu-ai-agent
mvnw.cmd clean spring-boot:run
```

**访问地址**：
- API 文档：`http://localhost:8123/api/swagger-ui.html`
- 健康检查：`http://localhost:8123/api/health`

---

## 2️⃣ `e:\yu-ai-agent\target` - 编译输出目录

### 📌 目录概述

**作用**：Maven 构建项目的输出目录，包含编译后的 class 文件、资源文件和测试文件

**生成方式**：执行 `mvn clean compile` 或 `mvn clean package` 后自动生成

### 📂 文件结构

```
target/
├── classes/                              # 编译后的类文件
│   ├── application-prod.yml              # 生产环境配置
│   ├── application.yml                   # 主配置文件
│   ├── com/yupi/yuaiagent/               # 主程序包
│   │   ├── YuAiAgentApplication.class
│   │   ├── advisor/
│   │   │   ├── MyLoggerAdvisor.class
│   │   │   └── ReReadingAdvisor.class
│   │   ├── agent/
│   │   │   ├── BaseAgent.class
│   │   │   ├── ReActAgent.class
│   │   │   ├── ToolCallAgent.class
│   │   │   ├── YuManus.class
│   │   │   └── model/AgentState.class
│   │   ├── app/
│   │   │   ├── LoveApp.class
│   │   │   └── LoveApp$LoveReport.class
│   │   ├── chatmemory/FileBasedChatMemory.class
│   │   ├── config/CorsConfig.class
│   │   ├── constant/FileConstant.class
│   │   ├── controller/
│   │   │   ├── AiController.class
│   │   │   └── HealthController.class
│   │   ├── demo/invoke/                  # 6 个调用示例类
│   │   ├── demo/rag/MultiQueryExpanderDemo.class
│   │   ├── rag/                          # 10 个 RAG 相关类
│   │   └── tools/                        # 9 个工具类
│   ├── document/                         # 恋爱知识库文档
│   │   ├── 恋爱常见问题和回答 - 单身篇.md
│   │   ├── 恋爱常见问题和回答 - 恋爱篇.md
│   │   └── 恋爱常见问题和回答 - 已婚篇.md
│   └── mcp-servers.json                  # MCP 服务器配置
└── test-classes/                         # 测试编译输出
    └── com/yupi/yuaiagent/
        ├── YuAiAgentApplicationTests.class
        ├── agent/YuManusTest.class
        ├── app/LoveAppTest.class
        ├── demo/rag/MultiQueryExpanderDemoTest.class
        ├── rag/
        │   ├── LoveAppDocumentLoaderTest.class
        │   └── PgVectorVectorStoreConfigTest.class
        └── tools/                        # 6 个工具测试类
```

### 🔍 重要说明

1. **不要手动修改**：此目录由 Maven 自动生成，手动修改会被覆盖
2. **可删除**：执行 `mvn clean` 会删除此目录
3. **部署使用**：打包后的 jar 文件也在此目录下（执行 `mvn package` 后）

---

## 3️⃣ `e:\yu-ai-agent\yu-image-search-mcp-server` - MCP 图像搜索服务

### 📌 项目概述

**核心功能**：提供基于 MCP（Model Context Protocol）的图像搜索服务

**运行端口**：`8127`

**访问地址**：`http://localhost:8127`

### 📂 文件结构

```
yu-image-search-mcp-server/
├── .gitattributes                        # Git 属性配置
├── .gitignore                            # Git 忽略文件配置
├── .mvn/wrapper/maven-wrapper.properties # Maven Wrapper 配置
├── mvnw                                  # Maven Wrapper 脚本 (Linux/Mac)
├── mvnw.cmd                              # Maven Wrapper 脚本 (Windows)
├── pom.xml                               # Maven 项目配置
└── src/
    ├── main/
    │   ├── java/com/yupi/yuimagesearchmcpserver/
    │   │   ├── YuImageSearchMcpServerApplication.java  # 主启动类
    │   │   └── tools/
    │   │       └── ImageSearchTool.java  # 图像搜索工具
    │   └── resources/
    │       ├── application.yml           # 主配置文件
    │       ├── application-sse.yml       # SSE 模式配置
    │       └── application-stdio.yml     # Stdio 模式配置
    └── test/
        ├── java/com/yupi/yuimagesearchmcpserver/
        │   ├── YuImageSearchMcpServerApplicationTests.java
        │   └── tools/ImageSearchToolTest.java
```

### 🔑 核心文件详解

#### 1. **主启动类** - `YuImageSearchMcpServerApplication.java`

```java
@SpringBootApplication
public class YuImageSearchMcpServerApplication {
    public static void main(String[] args) {
        SpringApplication.run(YuImageSearchMcpServerApplication.class, args);
    }

    @Bean
    public ToolCallbackProvider imageSearchTools(ImageSearchTool imageSearchTool) {
        return MethodToolCallbackProvider.builder()
                .toolObjects(imageSearchTool)
                .build();
    }
}
```

**作用**：
- Spring Boot 应用入口
- 注册 `ImageSearchTool` 为 MCP 工具

#### 2. **图像搜索工具** - `ImageSearchTool.java`

```java
@Service
public class ImageSearchTool {
    private static final String API_KEY = "改为你的 API Key";  // Pexels API Key
    private static final String API_URL = "https://api.pexels.com/v1/search";

    @Tool(description = "search image from web")
    public String searchImage(@ToolParam(description = "Search query keyword") String query) {
        return String.join(",", searchMediumImages(query));
    }
}
```

**功能**：
- 调用 Pexels API 搜索图片
- 返回中等尺寸的图片 URL 列表
- 支持作为 MCP 工具被其他 AI 服务调用

#### 3. **配置文件** - `application.yml`

```yaml
spring:
  application:
    name: yu-image-search-mcp-server
  profiles:
    active: sse  # 激活 SSE 模式
server:
  port: 8127
```

**配置说明**：
- `profiles.active: sse` - 使用 SSE（Server-Sent Events）通信模式
- 其他配置文件：
  - `application-sse.yml` - SSE 模式详细配置
  - `application-stdio.yml` - Stdio 模式配置（用于本地进程调用）

### 🛠️ 技术栈

| 技术 | 版本/用途 |
|-----|----------|
| Java | 21 |
| Spring Boot | 3.4.5 |
| Spring AI MCP | 1.0.0 |
| Spring AI MCP Server WebMVC | - |
| Hutool | 5.8.37 |
| Lombok | - |
| Pexels API | 图像搜索服务 |

### 🚀 启动方式

```bash
cd e:\yu-ai-agent\yu-image-search-mcp-server
mvnw.cmd clean spring-boot:run
```

### 🔧 配置 MCP 服务

在主项目的 `mcp-servers.json` 中配置：

```json
{
  "yu-image-search-mcp-server": {
    "command": "java",
    "args": [
      "-jar",
      "target/yu-image-search-mcp-server-0.0.1-SNAPSHOT.jar"
    ],
    "env": {
      "DASHSCOPE_API_KEY": "你的 DashScope API Key"
    }
  }
}
```

---

## 4️⃣ `e:\yu-ai-agent\yu-ai-agent-frontend` - Vue3 前端应用

### 📌 项目概述

**核心功能**：提供 AI 恋爱大师和超级智能体的 Web 界面

**开发端口**：`3000`

**API 地址**：`http://localhost:8123/api`

### 📂 文件结构

```
yu-ai-agent-frontend/
├── .dockerignore                         # Docker 忽略文件
├── .gitignore                            # Git 忽略文件
├── Dockerfile                            # Docker 镜像构建配置
├── README.md                             # 项目说明文档
├── index.html                            # HTML 入口文件
├── nginx.conf                            # Nginx 配置
├── package.json                          # npm 依赖配置
├── package-lock.json                     # npm 依赖锁定
├── vite.config.js                        # Vite 构建配置
├── public/
│   └── vite.svg                          # Vite Logo
└── src/
    ├── api/
    │   └── index.js                      # API 接口封装
    ├── assets/
    │   └── vue.svg                       # Vue Logo
    ├── components/
    │   ├── AiAvatarFallback.vue          # AI 头像回退组件
    │   ├── AppFooter.vue                 # 页脚组件
    │   ├── ChatRoom.vue                  # 聊天室组件
    │   └── HelloWorld.vue                # 示例组件
    ├── router/
    │   └── index.js                      # 路由配置
    ├── views/
    │   ├── Home.vue                      # 首页视图
    │   ├── LoveMaster.vue                # AI 恋爱大师视图
    │   └── SuperAgent.vue                # 超级智能体视图
    ├── App.vue                           # 根组件
    ├── main.js                           # 应用入口
    └── style.css                         # 全局样式
```

### 🔑 核心文件详解

#### 1. **API 封装** - `src/api/index.js`

```javascript
const API_BASE_URL = process.env.NODE_ENV === 'production' 
 ? '/api' 
 : 'http://localhost:8123/api'

// SSE 连接封装
export const connectSSE = (url, params, onMessage, onError) => {
  const queryString = Object.keys(params)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
  
  const fullUrl = `${API_BASE_URL}${url}?${queryString}`
  const eventSource = new EventSource(fullUrl)
  
  eventSource.onmessage = event => {
    // 消息处理逻辑
  }
  
  return eventSource
}

// AI 恋爱大师聊天
export const chatWithLoveApp = (message, chatId) => {
  return connectSSE('/ai/love_app/chat/sse', { message, chatId })
}

// AI 超级智能体聊天
export const chatWithManus = (message) => {
  return connectSSE('/ai/manus/chat', { message })
}
```

**功能**：
- 封装 Axios HTTP 请求
- 封装 SSE（Server-Sent Events）连接
- 提供两个核心 API：
  - `chatWithLoveApp()` - AI 恋爱大师
  - `chatWithManus()` - AI 超级智能体

#### 2. **路由配置** - `src/router/index.js`

```javascript
import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import LoveMaster from '../views/LoveMaster.vue'
import SuperAgent from '../views/SuperAgent.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/love-master', component: LoveMaster },
  { path: '/super-agent', component: SuperAgent }
]
```

**功能**：定义三个主要页面路由

#### 3. **核心视图组件**

| 组件 | 路径 | 功能 |
|-----|------|------|
| `Home.vue` | `/` | 首页，介绍项目功能 |
| `LoveMaster.vue` | `/love-master` | AI 恋爱大师聊天界面 |
| `SuperAgent.vue` | `/super-agent` | AI 超级智能体聊天界面 |

#### 4. **Vite 配置** - `vite.config.js`

```javascript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000
  }
})
```

**功能**：
- 启用 Vue 3 插件
- 配置开发服务器端口为 3000

#### 5. **Docker 配置** - `Dockerfile`

```dockerfile
# 构建阶段
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# 生产阶段
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**功能**：多阶段构建，使用 Nginx 部署静态文件

### 🛠️ 技术栈

| 技术 | 版本/用途 |
|-----|----------|
| Vue | 3.x |
| Vite | 构建工具 |
| Vue Router | 路由管理 |
| Axios | HTTP 请求 |
| Node.js | 18+ |
| Nginx | 生产环境部署 |
| Docker | 容器化部署 |

### 🚀 启动方式

#### 开发模式

```bash
cd e:\yu-ai-agent\yu-ai-agent-frontend
npm install          # 首次运行安装依赖
npm run dev          # 启动开发服务器
```

**访问地址**：`http://localhost:3000`

#### 生产构建

```bash
npm run build        # 构建生产版本
npm run preview      # 预览生产构建
```

#### Docker 部署

```bash
docker build -t yu-ai-agent-frontend .
docker run -p 80:80 yu-ai-agent-frontend
```

---

## 📊 项目架构总结

### 整体架构图

```
┌─────────────────────────────────────────────────────────┐
│                   前端应用 (Port 3000)                    │
│              yu-ai-agent-frontend                        │
│         Vue 3 + Vite + Vue Router + Axios                │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/SSE
                     │ API: /api/ai/...
                     ▼
┌─────────────────────────────────────────────────────────┐
│              主后端服务 (Port 8123)                       │
│                    src/                                  │
│         Spring Boot + Spring AI + LangChain4j            │
│  ┌──────────────────────────────────────────────────┐   │
│  │  AI 恋爱大师 (LoveApp)                            │   │
│  │  - 多轮对话                                       │   │
│  │  - RAG 知识库                                     │   │
│  │  - 工具调用                                       │   │
│  │  - MCP 服务调用                                   │   │
│  └──────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │  超级智能体 (YuManus)                             │   │
│  │  - 自主规划                                       │   │
│  │  - 工具调用                                       │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │ MCP Protocol
                     ▼
┌─────────────────────────────────────────────────────────┐
│           MCP 图像搜索服务 (Port 8127)                    │
│         yu-image-search-mcp-server                       │
│         Spring AI MCP Server + Pexels API                │
│  ┌──────────────────────────────────────────────────┐   │
│  │  ImageSearchTool                                  │   │
│  │  - 搜索网络图片                                   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### 服务端口汇总

| 服务 | 端口 | 用途 |
|-----|------|------|
| 前端开发服务器 | 3000 | Vue 3 应用 |
| 主后端服务 | 8123 | AI 恋爱大师 + 超级智能体 |
| MCP 图像搜索 | 8127 | 图像搜索 MCP 服务 |
| Ollama (可选) | 11434 | 本地大模型部署 |
| PGVector (可选) | 5432 | 向量数据库 |

### 启动顺序

1. **启动主后端**（必须先启动）：
   ```bash
   cd e:\yu-ai-agent
   mvnw.cmd clean spring-boot:run
   ```

2. **启动 MCP 服务**（可选，需要图像搜索时）：
   ```bash
   cd e:\yu-ai-agent\yu-image-search-mcp-server
   mvnw.cmd clean spring-boot:run
   ```

3. **启动前端**：
   ```bash
   cd e:\yu-ai-agent\yu-ai-agent-frontend
   npm run dev
   ```

### 环境变量配置

需要在配置文件中设置以下 API Keys：

1. **DashScope API Key**（阿里云百炼）
   - 位置：`src/main/resources/application.yml`
   - 用途：AI 大模型调用

2. **SearchAPI Key**
   - 位置：`src/main/resources/application.yml`
   - 用途：联网搜索工具

3. **Pexels API Key**
   - 位置：`yu-image-search-mcp-server/src/main/java/.../ImageSearchTool.java`
   - 用途：图像搜索

---

## 🎯 总结

本项目是一个**全栈 AI 应用平台**，包含：

1. **主后端** (`src/`)：提供 AI 恋爱大师和超级智能体核心功能
2. **MCP 服务** (`yu-image-search-mcp-server/`)：提供图像搜索能力
3. **前端应用** (`yu-ai-agent-frontend/`)：提供 Web 界面
4. **编译输出** (`target/`)：Maven 构建产物

项目采用了最新的 **Spring AI 1.0.0** 框架，整合了 **RAG 知识库**、**Tool Calling**、**MCP 协议**、**自主规划智能体** 等前沿技术，是学习 AI 应用开发的绝佳实战项目！
