# Yu-AI-Agent 主后端项目详解

> 本文档详细解析 `e:\yu-ai-agent\src` 目录下的所有文件，包括每个类的作用、核心代码和使用方法。

---

## 📁 项目概述

**项目名称**：Yu-AI-Agent（AI 超级智能体）

**核心功能**：
- AI 恋爱大师应用（多轮对话、RAG 知识库、工具调用）
- AI 超级智能体 YuManus（自主规划、工具调用）
- MCP 服务集成
- SSE 流式响应

**运行端口**：8123

**Context Path**：/api

**完整访问地址**：http://localhost:8123/api

---

## 📂 完整文件结构

```
src/
├── .mvn/wrapper/
│   └── maven-wrapper.properties          # Maven Wrapper 配置
├── main/
│   ├── java/com/yupi/yuaiagent/
│   │   ├── YuAiAgentApplication.java     # 主启动类
│   │   ├── advisor/                      # AI 对话增强器
│   │   │   ├── MyLoggerAdvisor.java      # 日志增强器
│   │   │   └── ReReadingAdvisor.java     # 重读增强器
│   │   ├── agent/                        # AI 智能体
│   │   │   ├── BaseAgent.java            # 智能体基类
│   │   │   ├── ReActAgent.java           # ReAct 智能体
│   │   │   ├── ToolCallAgent.java        # 工具调用智能体
│   │   │   ├── YuManus.java              # 超级智能体
│   │   │   └── model/
│   │   │       └── AgentState.java       # 智能体状态枚举
│   │   ├── app/                          # AI 应用
│   │   │   └── LoveApp.java              # AI 恋爱大师
│   │   ├── chatmemory/                   # 对话记忆
│   │   │   └── FileBasedChatMemory.java  # 文件对话记忆
│   │   ├── config/                       # 配置类
│   │   │   └── CorsConfig.java           # 跨域配置
│   │   ├── constant/                     # 常量定义
│   │   │   └── FileConstant.java         # 文件常量
│   │   ├── controller/                   # REST 控制器
│   │   │   ├── AiController.java         # AI 接口
│   │   │   └── HealthController.java     # 健康检查
│   │   ├── demo/
│   │   │   ├── invoke/                   # AI 调用示例
│   │   │   │   ├── HttpAiInvoke.java     # HTTP 调用
│   │   │   │   ├── LangChainAiInvoke.java # LangChain 调用
│   │   │   │   ├── OllamaAiInvoke.java   # Ollama 调用
│   │   │   │   ├── SdkAiInvoke.java      # SDK 调用
│   │   │   │   ├── SpringAiAiInvoke.java # Spring AI 调用
│   │   │   │   └── TestApiKey.java       # API Key 测试
│   │   │   └── rag/
│   │   │       └── MultiQueryExpanderDemo.java # RAG 查询扩展示例
│   │   ├── rag/                          # RAG 知识库
│   │   │   ├── LoveAppContextualQueryAugmenterFactory.java
│   │   │   ├── LoveAppDocumentLoader.java
│   │   │   ├── LoveAppRagCloudAdvisorConfig.java
│   │   │   ├── LoveAppRagCustomAdvisorFactory.java
│   │   │   ├── LoveAppVectorStoreConfig.java
│   │   │   ├── MyKeywordEnricher.java
│   │   │   ├── MyTokenTextSplitter.java
│   │   │   ├── PgVectorVectorStoreConfig.java
│   │   │   └── QueryRewriter.java
│   │   └── tools/                        # AI 工具
│   │       ├── FileOperationTool.java
│   │       ├── PDFGenerationTool.java
│   │       ├── ResourceDownloadTool.java
│   │       ├── TerminalOperationTool.java
│   │       ├── TerminateTool.java
│   │       ├── ToolRegistration.java
│   │       ├── WebScrapingTool.java
│   │       └── WebSearchTool.java
│   └── resources/
│       ├── application-prod.yml          # 生产环境配置
│       ├── application.yml               # 主配置文件
│       ├── mcp-servers.json              # MCP 服务器配置
│       └── document/                     # 知识库文档
│           ├── 恋爱常见问题和回答 - 单身篇.md
│           ├── 恋爱常见问题和回答 - 恋爱篇.md
│           └── 恋爱常见问题和回答 - 已婚篇.md
└── test/
    └── java/com/yupi/yuaiagent/
        ├── YuAiAgentApplicationTests.java
        ├── agent/YuManusTest.java
        ├── app/LoveAppTest.java
        ├── demo/rag/MultiQueryExpanderDemoTest.java
        ├── rag/
        │   ├── LoveAppDocumentLoaderTest.java
        │   └── PgVectorVectorStoreConfigTest.java
        └── tools/                        # 工具测试类
            ├── FileOperationToolTest.java
            ├── PDFGenerationToolTest.java
            ├── ResourceDownloadToolTest.java
            ├── TerminalOperationToolTest.java
            ├── WebScrapingToolTest.java
            └── WebSearchToolTest.java
```

---

## 1️⃣ 主启动类

### 📄 `YuAiAgentApplication.java`

**作用**：Spring Boot 应用入口

**核心代码**：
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

**特点**：
- 排除 `DataSourceAutoConfiguration.class`，便于开发调试
- 需要使用数据库时，删除该排除配置即可

---

## 2️⃣ advisor/ - AI 对话增强器

### 📄 `MyLoggerAdvisor.java`

**作用**：自定义日志增强器，记录 AI 请求和响应

**核心功能**：
- 实现 `CallAdvisor` 和 `StreamAdvisor` 接口
- 支持同步和流式请求的日志记录
- 只输出用户提示词和 AI 回复文本

**核心代码**：
```java
@Slf4j
public class MyLoggerAdvisor implements CallAdvisor, StreamAdvisor {
    private ChatClientRequest before(ChatClientRequest request) {
        log.info("AI Request: {}", request.prompt());
        return request;
    }

    private void observeAfter(ChatClientResponse chatClientResponse) {
        log.info("AI Response: {}", chatClientResponse.chatResponse()
            .getResult().getOutput().getText());
    }
}
```

**使用场景**：
- 调试 AI 对话过程
- 记录用户输入和 AI 输出
- 生产环境日志记录

---

### 📄 `ReReadingAdvisor.java`

**作用**：重读增强器，提升大模型推理能力

**核心功能**：
- 实现 Re2（Read the question again）模式
- 在请求前改写 Prompt，添加"重新阅读问题"的指令
- 提高复杂问题的回答准确性

**核心代码**：
```java
private ChatClientRequest before(ChatClientRequest chatClientRequest) {
    String userText = chatClientRequest.prompt().getUserMessage().getText();
    // 添加上下文参数
    chatClientRequest.context().put("re2_input_query", userText);
    // 修改用户提示词
    String newUserText = """
        %s
        Read the question again: %s
        """.formatted(userText, userText);
    Prompt newPrompt = chatClientRequest.prompt().augmentUserMessage(newUserText);
    return new ChatClientRequest(newPrompt, chatClientRequest.context());
}
```

**使用场景**：
- 复杂数学问题
- 逻辑推理题
- 需要深度思考的问题

---

## 3️⃣ agent/ - AI 智能体

### 📄 `BaseAgent.java`

**作用**：抽象基础代理类，管理智能体状态和执行流程

**核心属性**：
| 属性 | 类型 | 说明 |
|-----|------|------|
| name | String | 智能体名称 |
| systemPrompt | String | 系统提示词 |
| nextStepPrompt | String | 下一步提示词 |
| state | AgentState | 执行状态 |
| currentStep | int | 当前步骤 |
| maxSteps | int | 最大步骤数 |
| chatClient | ChatClient | AI 对话客户端 |
| messageList | List<Message> | 消息历史 |

**核心方法**：

1. **`run(String userPrompt)`** - 同步执行
   ```java
   public String run(String userPrompt) {
       // 1. 基础校验
       // 2. 执行循环（最多 maxSteps 步）
       for (int i = 0; i < maxSteps && state != AgentState.FINISHED; i++) {
           String stepResult = step();
           results.add(stepResult);
       }
       // 3. 清理资源
       return String.join("\n", results);
   }
   ```

2. **`runStream(String userPrompt)`** - 流式执行（SSE）
   ```java
   public SseEmitter runStream(String userPrompt) {
       SseEmitter sseEmitter = new SseEmitter(300000L); // 5 分钟超时
       // 异步执行循环，实时推送每一步结果
       CompletableFuture.runAsync(() -> {
           // 执行逻辑...
       });
       return sseEmitter;
   }
   ```

**状态管理**：
- `IDLE` → `RUNNING` → `FINISHED` / `ERROR`

**设计模式**：
- 模板方法模式：子类实现 `step()` 方法
- 状态模式：管理智能体执行状态

---

### 📄 `ReActAgent.java`

**作用**：ReAct 模式智能体基类

**核心概念**：
- **ReAct** = Reasoning + Acting
- 思考（Think）→ 行动（Act）→ 观察（Observe）循环

**核心方法**：
- `think()` - 思考过程，决定下一步行动
- `act()` - 执行行动

---

### 📄 `ToolCallAgent.java`

**作用**：工具调用智能体基类

**继承关系**：`ToolCallAgent extends ReActAgent`

**核心属性**：
| 属性 | 类型 | 说明 |
|-----|------|------|
| availableTools | ToolCallback[] | 可用工具列表 |
| toolCallChatResponse | ChatResponse | 工具调用响应 |
| toolCallingManager | ToolCallingManager | 工具调用管理器 |
| chatOptions | ChatOptions | 聊天配置（禁用内置工具调用） |

**核心方法**：

1. **`think()`** - 思考并选择工具
   ```java
   public boolean think() {
       // 1. 拼接提示词
       // 2. 调用 AI 大模型
       ChatResponse chatResponse = getChatClient().prompt(prompt)
           .system(getSystemPrompt())
           .tools(availableTools)
           .call()
           .chatResponse();
       
       // 3. 解析工具调用结果
       List<AssistantMessage.ToolCall> toolCallList = 
           assistantMessage.getToolCalls();
       
       // 4. 如果不需要调用工具，返回 false
       if (toolCallList.isEmpty()) {
           getMessageList().add(assistantMessage);
           return false;
       }
       return true;
   }
   ```

2. **`act()`** - 执行工具调用
   ```java
   public String act() {
       // 调用工具
       ToolExecutionResult toolExecutionResult = 
           toolCallingManager.executeToolCalls(prompt, toolCallChatResponse);
       
       // 记录消息上下文
       setMessageList(toolExecutionResult.conversationHistory());
       
       // 判断是否调用了终止工具
       boolean terminateToolCalled = toolResponseMessage.getResponses().stream()
           .anyMatch(response -> response.name().equals("doTerminate"));
       if (terminateToolCalled) {
           setState(AgentState.FINISHED);
       }
       
       return results;
   }
   ```

**特点**：
- 禁用 Spring AI 内置工具调用机制
- 自主维护工具选项和消息上下文
- 支持调用多个工具

---

### 📄 `YuManus.java`

**作用**：超级智能体实现（拥有自主规划能力）

**继承关系**：`YuManus extends ToolCallAgent`

**核心配置**：
```java
public YuManus(ToolCallback[] allTools, ChatModel dashscopeChatModel) {
    super(allTools);
    this.setName("yuManus");
    
    // 系统提示词
    String SYSTEM_PROMPT = """
        You are YuManus, an all-capable AI assistant, aimed at solving any task presented by the user.
        You have various tools at your disposal that you can call upon to efficiently complete complex requests.
        """;
    this.setSystemPrompt(SYSTEM_PROMPT);
    
    // 下一步提示词
    String NEXT_STEP_PROMPT = """
        Based on user needs, proactively select the most appropriate tool or combination of tools.
        For complex tasks, you can break down the problem and use different tools step by step to solve it.
        After using each tool, clearly explain the execution results and suggest the next steps.
        If you want to stop the interaction at any point, use the `terminate` tool/function call.
        """;
    this.setNextStepPrompt(NEXT_STEP_PROMPT);
    
    this.setMaxSteps(20);
    
    // 初始化 AI 对话客户端
    ChatClient chatClient = ChatClient.builder(dashscopeChatModel)
        .defaultAdvisors(new MyLoggerAdvisor())
        .build();
    this.setChatClient(chatClient);
}
```

**特点**：
- 最大步骤数：20
- 支持自主规划和任务分解
- 可以调用所有可用工具
- 使用日志增强器记录执行过程

**使用示例**：
```java
YuManus yuManus = new YuManus(allTools, dashscopeChatModel);
SseEmitter emitter = yuManus.runStream("帮我制定一个北京三日游计划");
```

---

### 📄 `model/AgentState.java`

**作用**：智能体执行状态枚举

**枚举值**：
```java
public enum AgentState {
    IDLE,       // 空闲状态
    RUNNING,    // 运行中状态
    FINISHED,   // 已完成状态
    ERROR       // 错误状态
}
```

**状态转换**：
```
IDLE → RUNNING → FINISHED
              ↘ ERROR
```

---

## 4️⃣ app/ - AI 应用

### 📄 `LoveApp.java`

**作用**：AI 恋爱大师应用

**核心功能**：
- 多轮对话支持
- 流式响应（SSE）
- RAG 知识库问答
- 工具调用
- MCP 服务调用
- 结构化输出（恋爱报告）

**System Prompt**：
```
扮演深耕恋爱心理领域的专家。开场向用户表明身份，告知用户可倾诉恋爱难题。
围绕单身、恋爱、已婚三种状态提问：单身状态询问社交圈拓展及追求心仪对象的困扰；
恋爱状态询问沟通、习惯差异引发的矛盾；已婚状态询问家庭责任与亲属关系处理的问题。
引导用户详述事情经过、对方反应及自身想法，以便给出专属解决方案。
```

**核心方法**：

1. **`doChat(String message, String chatId)`** - 同步对话
   ```java
   public String doChat(String message, String chatId) {
       ChatResponse chatResponse = chatClient
           .prompt()
           .user(message)
           .advisors(spec -> spec.param(ChatMemory.CONVERSATION_ID, chatId))
           .call()
           .chatResponse();
       return chatResponse.getResult().getOutput().getText();
   }
   ```

2. **`doChatByStream(String message, String chatId)`** - 流式对话
   ```java
   public Flux<String> doChatByStream(String message, String chatId) {
       return chatClient
           .prompt()
           .user(message)
           .advisors(spec -> spec.param(ChatMemory.CONVERSATION_ID, chatId))
           .stream()
           .content();
   }
   ```

3. **`doChatWithRag(String message, String chatId)`** - RAG 知识库问答
   ```java
   public String doChatWithRag(String message, String chatId) {
       // 查询重写
       String rewrittenMessage = queryRewriter.doQueryRewrite(message);
       
       ChatResponse chatResponse = chatClient
           .prompt()
           .user(rewrittenMessage)
           .advisors(new QuestionAnswerAdvisor(loveAppVectorStore))
           .call()
           .chatResponse();
       return chatResponse.getResult().getOutput().getText();
   }
   ```

4. **`doChatWithTools(String message, String chatId)`** - 工具调用
   ```java
   public String doChatWithTools(String message, String chatId) {
       return chatClient
           .prompt()
           .user(message)
           .toolCallbacks(allTools)
           .call()
           .chatResponse();
   }
   ```

5. **`doChatWithMcp(String message, String chatId)`** - MCP 服务调用
   ```java
   public String doChatWithMcp(String message, String chatId) {
       return chatClient
           .prompt()
           .user(message)
           .toolCallbacks(toolCallbackProvider)
           .call()
           .chatResponse();
   }
   ```

**对话记忆配置**：
```java
// 基于内存的对话记忆
MessageWindowChatMemory chatMemory = MessageWindowChatMemory.builder()
    .chatMemoryRepository(new InMemoryChatMemoryRepository())
    .maxMessages(20)
    .build();

// 基于文件的对话记忆（可选）
String fileDir = System.getProperty("user.dir") + "/tmp/chat-memory";
ChatMemory chatMemory = new FileBasedChatMemory(fileDir);
```

---

## 5️⃣ chatmemory/ - 对话记忆

### 📄 `FileBasedChatMemory.java`

**作用**：基于文件持久化的对话记忆

**核心特性**：
- 使用 Kryo 序列化框架
- 每个对话独立存储为一个文件
- 支持对话的增删改查

**核心代码**：
```java
public class FileBasedChatMemory implements ChatMemory {
    private final String BASE_DIR;
    private static final Kryo kryo = new Kryo();

    static {
        kryo.setRegistrationRequired(false);
        kryo.setInstantiatorStrategy(new StdInstantiatorStrategy());
    }

    @Override
    public void add(String conversationId, List<Message> messages) {
        List<Message> conversationMessages = getOrCreateConversation(conversationId);
        conversationMessages.addAll(messages);
        saveConversation(conversationId, conversationMessages);
    }

    @Override
    public List<Message> get(String conversationId) {
        return getOrCreateConversation(conversationId);
    }

    @Override
    public void clear(String conversationId) {
        File file = getConversationFile(conversationId);
        if (file.exists()) {
            file.delete();
        }
    }

    private File getConversationFile(String conversationId) {
        return new File(BASE_DIR, conversationId + ".kryo");
    }
}
```

**使用示例**：
```java
String fileDir = System.getProperty("user.dir") + "/tmp/chat-memory";
ChatMemory chatMemory = new FileBasedChatMemory(fileDir);
```

---

## 6️⃣ config/ - 配置类

### 📄 `CorsConfig.java`

**作用**：全局跨域配置

**核心代码**：
```java
@Configuration
public class CorsConfig implements WebMvcConfigurer {
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/**")
            .allowCredentials(true)  // 允许发送 Cookie
            .allowedOriginPatterns("*")  // 放行所有域名
            .allowedMethods("GET", "POST", "PUT", "DELETE", "OPTIONS")
            .allowedHeaders("*")
            .exposedHeaders("*");
    }
}
```

**特点**：
- 使用 `allowedOriginPatterns("*")` 而非 `allowedOrigins("*")`
- 支持携带 Cookie 的跨域请求
- 覆盖所有 HTTP 方法和请求头

---

## 7️⃣ constant/ - 常量定义

### 📄 `FileConstant.java`

**作用**：文件相关常量定义

**典型内容**：
```java
public class FileConstant {
    // 文件路径常量
    public static final String UPLOAD_DIR = "/tmp/uploads";
    public static final String PDF_OUTPUT_DIR = "/tmp/pdf";
    
    // 文件类型常量
    public static final String PDF_EXTENSION = ".pdf";
    public static final String IMAGE_EXTENSION = ".jpg";
}
```

---

## 8️⃣ controller/ - REST 控制器

### 📄 `AiController.java`

**作用**：AI 核心接口控制器

**提供的 API 接口**：

| 接口路径 | 方法 | 功能 | 返回类型 | 说明 |
|---------|------|------|---------|------|
| `/ai/love_app/chat/sync` | GET | 同步对话 | String | AI 恋爱大师同步对话 |
| `/ai/love_app/chat/sse` | GET | 流式对话 | Flux<String> | SSE 流式响应 |
| `/ai/love_app/chat/server_sent_event` | GET | SSE 事件流 | Flux<ServerSentEvent> | 标准 SSE 格式 |
| `/ai/love_app/chat/sse_emitter` | GET | SSE Emitter | SseEmitter | 传统 SSE 实现 |
| `/ai/manus/chat` | GET | 超级智能体 | SseEmitter | YuManus 流式对话 |

**核心代码**：
```java
@RestController
@RequestMapping("/ai")
public class AiController {
    @Resource
    private LoveApp loveApp;

    @Resource
    private ToolCallback[] allTools;

    @Resource
    private ChatModel dashscopeChatModel;

    @GetMapping(value = "/love_app/chat/sse", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> doChatWithLoveAppSSE(String message, String chatId) {
        return loveApp.doChatByStream(message, chatId);
    }

    @GetMapping("/manus/chat")
    public SseEmitter doChatWithManus(String message) {
        YuManus yuManus = new YuManus(allTools, dashscopeChatModel);
        return yuManus.runStream(message);
    }
}
```

---

### 📄 `HealthController.java`

**作用**：健康检查接口

**核心代码**：
```java
@RestController
@RequestMapping("/health")
public class HealthController {
    @GetMapping
    public String healthCheck() {
        return "ok";
    }
}
```

**访问地址**：http://localhost:8123/api/health

**用途**：
- 服务可用性检查
- 负载均衡健康探测
- 部署验证

---

## 9️⃣ demo/invoke/ - AI 调用示例

### 📄 `TestApiKey.java`

**作用**：API Key 测试接口

**核心代码**：
```java
public interface TestApiKey {
    // 修改为你的阿里云百炼 API Key（从 https://dashscope.console.aliyun.com/ 获取）
    String API_KEY = "sk-你的阿里云百炼 API Key";
}
```

**使用方法**：
1. 替换 `API_KEY` 为你的真实 Key
2. 运行其他示例类测试调用

---

### 📄 `HttpAiInvoke.java`

**作用**：HTTP 方式调用阿里 AI

**核心代码**：
```java
public class HttpAiInvoke {
    public static void main(String[] args) {
        String apiKey = TestApiKey.API_KEY;
        String url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation";
        
        // 构建请求 JSON
        JSONObject requestJson = new JSONObject();
        requestJson.set("model", "qwen-plus");
        requestJson.set("input", messagesJson);
        requestJson.set("parameters", parametersJson);
        
        // 发送 HTTP POST 请求
        String result = HttpRequest.post(url)
            .header("Authorization", "Bearer " + apiKey)
            .header("Content-Type", "application/json")
            .body(requestJson.toString())
            .execute()
            .body();
        
        System.out.println(result);
    }
}
```

**特点**：
- 最原始的 HTTP 请求方式
- 不依赖任何 AI 框架
- 适合理解 API 协议

---

### 📄 `SpringAiAiInvoke.java`

**作用**：Spring AI 框架调用阿里 AI

**核心代码**：
```java
@Component  // 取消注释后，项目启动时会执行
public class SpringAiAiInvoke implements CommandLineRunner {
    @Resource
    private ChatModel dashscopeChatModel;

    @Override
    public void run(String... args) throws Exception {
        AssistantMessage assistantMessage = dashscopeChatModel
            .call(new Prompt("你好，我是鱼皮"))
            .getResult()
            .getOutput();
        System.out.println(assistantMessage.getText());
    }
}
```

**特点**：
- 使用 Spring AI 框架
- 从配置文件读取 API Key
- 项目启动时自动执行

---

### 📄 `SdkAiInvoke.java`

**作用**：阿里云 DashScope SDK 调用

**核心代码**：
```java
public class SdkAiInvoke {
    public static GenerationResult callWithMessage() throws Exception {
        Generation gen = new Generation();
        Message systemMsg = Message.builder()
            .role(Role.SYSTEM.getValue())
            .content("You are a helpful assistant.")
            .build();
        Message userMsg = Message.builder()
            .role(Role.USER.getValue())
            .content("你好，我是程序员鱼皮")
            .build();
        
        GenerationParam param = GenerationParam.builder()
            .apiKey(TestApiKey.API_KEY)
            .model("qwen-plus")
            .messages(Arrays.asList(systemMsg, userMsg))
            .resultFormat(GenerationParam.ResultFormat.MESSAGE)
            .build();
        
        return gen.call(param);
    }
}
```

**特点**：
- 使用阿里云官方 SDK
- 支持多种模型
- 完整的错误处理

---

### 📄 `OllamaAiInvoke.java`

**作用**：调用本地 Ollama 大模型

**核心代码**：
```java
@Component
public class OllamaAiInvoke implements CommandLineRunner {
    @Resource
    private ChatModel ollamaChatModel;

    @Override
    public void run(String... args) throws Exception {
        AssistantMessage assistantMessage = ollamaChatModel
            .call(new Prompt("你好，我是鱼皮"))
            .getResult()
            .getOutput();
        System.out.println(assistantMessage.getText());
    }
}
```

**前提条件**：
- 安装 Ollama：https://ollama.ai/
- 下载模型：`ollama pull gemma3:1b`
- 启动 Ollama 服务

---

### 📄 `LangChainAiInvoke.java`

**作用**：LangChain4j 框架调用 AI

**核心代码**：请查看源文件

**特点**：
- 使用 LangChain4j 框架
- 跨平台支持
- 丰富的工具链

---

## 🔟 demo/rag/ - RAG 示例

### 📄 `MultiQueryExpanderDemo.java`

**作用**：多查询扩展示例

**核心功能**：
- 将单个查询扩展为多个相关查询
- 提高 RAG 检索的覆盖范围
- 改善检索效果

**使用场景**：
- 复杂问题检索
- 多角度查询
- 提高召回率

---

## 1️⃣1️⃣ rag/ - RAG 知识库

### 📄 `QueryRewriter.java`

**作用**：查询重写器

**核心代码**：
```java
@Component
public class QueryRewriter {
    private final QueryTransformer queryTransformer;

    public QueryRewriter(ChatModel dashscopeChatModel) {
        ChatClient.Builder builder = ChatClient.builder(dashscopeChatModel);
        // 创建查询重写转换器
        queryTransformer = RewriteQueryTransformer.builder()
            .chatClientBuilder(builder)
            .build();
    }

    public String doQueryRewrite(String prompt) {
        Query query = new Query(prompt);
        Query transformedQuery = queryTransformer.transform(query);
        return transformedQuery.text();
    }
}
```

**功能**：
- 使用 AI 重写用户查询
- 提高检索准确性
- 支持多轮对话上下文

---

### 📄 `LoveAppDocumentLoader.java`

**作用**：恋爱知识库文档加载器

**功能**：
- 加载 Markdown 格式文档
- 解析恋爱知识内容
- 转换为向量存储格式

**加载的文档**：
- 恋爱常见问题和回答 - 单身篇.md
- 恋爱常见问题和回答 - 恋爱篇.md
- 恋爱常见问题和回答 - 已婚篇.md

---

### 📄 `LoveAppVectorStoreConfig.java`

**作用**：恋爱知识库向量存储配置

**功能**：
- 配置向量存储
- 初始化文档加载器
- 创建向量索引

---

### 📄 `LoveAppRagCloudAdvisorConfig.java`

**作用**：云知识库 Advisor 配置

**功能**：
- 配置云知识库服务
- 创建 RAG 增强器
- 提供检索增强建议

---

### 📄 `LoveAppRagCustomAdvisorFactory.java`

**作用**：自定义 RAG Advisor 工厂

**功能**：
- 创建自定义 RAG Advisor
- 配置文档查询器
- 配置上下文增强器

---

### 📄 `PgVectorVectorStoreConfig.java`

**作用**：PgVector 向量存储配置

**功能**：
- 配置 PostgreSQL 数据库连接
- 配置向量维度（1536）
- 配置索引类型（HNSW）
- 配置距离类型（COSINE_DISTANCE）

**配置示例**：
```yaml
spring:
  ai:
    vectorstore:
      pgvector:
        index-type: HNSW
        dimensions: 1536
        distance-type: COSINE_DISTANCE
```

---

### 📄 `MyKeywordEnricher.java`

**作用**：自定义关键词增强器

**功能**：
- 提取查询关键词
- 丰富查询上下文
- 提高检索相关性

---

### 📄 `MyTokenTextSplitter.java`

**作用**：自定义文本分割器

**功能**：
- 基于 Token 数量分割文本
- 保持语义完整性
- 优化向量检索效果

---

### 📄 `LoveAppContextualQueryAugmenterFactory.java`

**作用**：上下文查询增强器工厂

**功能**：
- 创建上下文增强器
- 添加对话历史上下文
- 提高多轮对话检索效果

---

## 1️⃣2️⃣ tools/ - AI 工具

### 📄 `WebSearchTool.java`

**作用**：联网搜索工具

**核心代码**：
```java
public class WebSearchTool {
    private static final String SEARCH_API_URL = "https://www.searchapi.io/api/v1/search";
    private final String apiKey;

    public WebSearchTool(String apiKey) {
        this.apiKey = apiKey;
    }

    @Tool(description = "Search for information from Baidu Search Engine")
    public String searchWeb(
        @ToolParam(description = "Search query keyword") String query) {
        
        Map<String, Object> paramMap = new HashMap<>();
        paramMap.put("q", query);
        paramMap.put("api_key", apiKey);
        paramMap.put("engine", "baidu");
        
        String response = HttpUtil.get(SEARCH_API_URL, paramMap);
        // 提取前 5 条结果
        JSONObject jsonObject = JSONUtil.parseObj(response);
        JSONArray organicResults = jsonObject.getJSONArray("organic_results");
        List<Object> objects = organicResults.subList(0, 5);
        
        return objects.stream()
            .map(obj -> ((JSONObject) obj).toString())
            .collect(Collectors.joining(","));
    }
}
```

**使用场景**：
- 搜索实时信息
- 查询新闻、天气等
- 获取最新数据

---

### 📄 `WebScrapingTool.java`

**作用**：网页抓取工具

**功能**：
- 抓取网页内容
- 解析 HTML
- 提取文本信息

**使用场景**：
- 获取网页文章
- 提取结构化数据
- 监控网页变化

---

### 📄 `FileOperationTool.java`

**作用**：文件操作工具

**功能**：
- 读取文件内容
- 写入文件
- 删除文件
- 列出目录文件

**使用场景**：
- 文件管理
- 数据持久化
- 批量文件处理

---

### 📄 `PDFGenerationTool.java`

**作用**：PDF 生成工具

**功能**：
- 生成 PDF 文档
- 设置中文字体
- 格式化内容

**使用场景**：
- 生成报告
- 导出文档
- 创建简历

---

### 📄 `ResourceDownloadTool.java`

**作用**：资源下载工具

**功能**：
- 下载网络资源
- 保存本地文件
- 支持多种格式

**使用场景**：
- 下载图片
- 下载文档
- 批量下载

---

### 📄 `TerminalOperationTool.java`

**作用**：终端操作工具

**功能**：
- 执行系统命令
- 获取命令输出
- 支持超时控制

**使用场景**：
- 执行脚本
- 系统管理
- 自动化任务

---

### 📄 `TerminateTool.java`

**作用**：终止工具

**功能**：
- 结束任务执行
- 返回最终结果
- 清理资源

**使用场景**：
- 任务完成
- 主动终止
- 错误处理

---

### 📄 `ToolRegistration.java`

**作用**：工具注册配置

**功能**：
- 注册所有可用工具
- 配置工具描述
- 管理工具生命周期

---

## 1️⃣3️⃣ resources/ - 资源文件

### 📄 `application.yml`

**作用**：主配置文件

**核心配置**：
```yaml
server:
  port: 8123
  servlet:
    context-path: /api

spring:
  ai:
    dashscope:
      api-key: your-api-key
      chat:
        options:
          model: qwen-plus
    ollama:
      base-url: http://localhost:11434
      chat:
        model: gemma3:1b

search-api:
  api-key: 你的 API Key

logging:
  level:
    org.springframework.ai: DEBUG
```

---

### 📄 `application-prod.yml`

**作用**：生产环境配置

**特点**：
- 使用生产环境 API Key
- 配置生产数据库
- 调整日志级别

---

### 📄 `mcp-servers.json`

**作用**：MCP 服务器配置

**核心配置**：
```json
{
  "mcpServers": {
    "amap-maps": {
      "command": "npx.cmd",
      "args": ["-y", "@amap/amap-maps-mcp-server"],
      "env": {
        "AMAP_MAPS_API_KEY": "你的 API Key"
      }
    },
    "yu-image-search-mcp-server": {
      "command": "java",
      "args": [
        "-Dspring.ai.mcp.server.stdio=true",
        "-Dspring.main.web-application-type=none",
        "-Dlogging.pattern.console=",
        "-jar",
        "yu-image-search-mcp-server/target/yu-image-search-mcp-server-0.0.1-SNAPSHOT.jar"
      ],
      "env": {}
    }
  }
}
```

**说明**：
- 配置 MCP 服务器启动命令
- 设置环境变量
- 支持多个 MCP 服务

---

### 📄 `document/` - 知识库文档

**包含文件**：
1. **恋爱常见问题和回答 - 单身篇.md**
   - 如何拓展社交圈
   - 如何追求心仪对象
   - 单身自我提升

2. **恋爱常见问题和回答 - 恋爱篇.md**
   - 沟通技巧
   - 矛盾处理
   - 习惯差异调和

3. **恋爱常见问题和回答 - 已婚篇.md**
   - 家庭责任分担
   - 亲属关系处理
   - 婚姻经营之道

**用途**：RAG 知识库的文档来源

---

## 1️⃣4️⃣ test/ - 测试类

### 测试类列表

| 测试类 | 测试对象 | 说明 |
|-------|---------|------|
| `YuAiAgentApplicationTests.java` | 主应用 | 应用启动测试 |
| `YuManusTest.java` | 超级智能体 | 智能体功能测试 |
| `LoveAppTest.java` | 恋爱应用 | 对话功能测试 |
| `MultiQueryExpanderDemoTest.java` | RAG 查询扩展 | 查询扩展测试 |
| `LoveAppDocumentLoaderTest.java` | 文档加载器 | 文档加载测试 |
| `PgVectorVectorStoreConfigTest.java` | 向量存储配置 | 向量存储测试 |
| `FileOperationToolTest.java` | 文件操作工具 | 文件功能测试 |
| `PDFGenerationToolTest.java` | PDF 生成工具 | PDF 生成测试 |
| `ResourceDownloadToolTest.java` | 资源下载工具 | 下载功能测试 |
| `TerminalOperationToolTest.java` | 终端操作工具 | 命令执行测试 |
| `WebScrapingToolTest.java` | 网页抓取工具 | 网页抓取测试 |
| `WebSearchToolTest.java` | 联网搜索工具 | 搜索功能测试 |

---

## 📊 总结

### 核心组件

1. **智能体系列**（4 个类）
   - `BaseAgent` - 基础代理
   - `ReActAgent` - ReAct 模式
   - `ToolCallAgent` - 工具调用
   - `YuManus` - 超级智能体

2. **AI 应用**（1 个类）
   - `LoveApp` - AI 恋爱大师

3. **增强器**（2 个类）
   - `MyLoggerAdvisor` - 日志增强
   - `ReReadingAdvisor` - 重读增强

4. **RAG 知识库**（9 个类）
   - 文档加载、向量存储、查询重写等

5. **工具集合**（8 个类）
   - 文件操作、PDF 生成、联网搜索等

6. **控制器**（2 个类）
   - AI 接口、健康检查

### 技术亮点

- ✅ Spring AI 1.0.0 框架
- ✅ ReAct Agent 自主规划
- ✅ RAG 知识库检索增强
- ✅ Tool Calling 工具调用
- ✅ MCP 协议集成
- ✅ SSE 流式响应
- ✅ 多轮对话记忆
- ✅ 结构化输出

### 启动方式

```bash
cd e:\yu-ai-agent
mvnw.cmd clean spring-boot:run
```

**访问地址**：
- API 文档：http://localhost:8123/api/swagger-ui.html
- 健康检查：http://localhost:8123/api/health

---

本文档详细解析了 `e:\yu-ai-agent\src` 目录下的所有文件，涵盖了从智能体、应用到工具、配置的完整实现。通过学习这些代码，你可以掌握 Spring AI 的核心特性和 AI 应用开发的最佳实践！
