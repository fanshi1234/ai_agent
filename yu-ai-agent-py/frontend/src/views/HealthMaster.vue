<template>
  <div class="health-master-container">
    <!-- 顶部导航栏 -->
    <div class="header">
      <div class="header-left">
        <div class="back-button" @click="goBack">
          <span class="back-icon">←</span>
        </div>
        <div class="app-title">
          <span class="app-name">AI 健康大师</span>
        </div>
        <div class="user-info" v-if="currentUser">
          <span class="user-avatar">{{ currentUser.charAt(0).toUpperCase() }}</span>
          <span class="user-name">{{ currentUser }}</span>
        </div>
      </div>
      <div class="header-right">
        <button class="header-btn">应用配置</button>
        <button class="header-btn">发布调试</button>
      </div>
    </div>

    <!-- 主体内容区 -->
    <div class="main-content">
      <!-- 左侧配置面板 -->
      <div class="left-panel">
        <!-- 指令/提示词编辑区 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">💡</span>
            <span class="section-title">指令</span>
          </div>
          <div class="prompt-editor">
            <div class="editor-toolbar">
              <span class="toolbar-label">提示词</span>
              <div class="toolbar-buttons">
                <button class="toolbar-btn" @click="insertTemplate">模板</button>
                <button class="toolbar-btn" @click="optimizePrompt">优化</button>
              </div>
            </div>
            <textarea 
              v-model="promptText" 
              class="prompt-textarea"
              placeholder="请输入提示词..."
              @click="saveCursorPosition"
            ></textarea>
            <div class="editor-footer">
              <button class="insert-var-btn" @click="insertVariable">
                <span class="insert-icon">+</span>
                插入变量
              </button>
              <span class="char-count">{{ charCount }} / 30720</span>
            </div>
          </div>
        </div>

        <!-- 视觉开关 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">👁️</span>
            <span class="section-title">视觉</span>
            <label class="toggle-switch">
              <input type="checkbox" v-model="visualEnabled" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>

        <!-- 知识库 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">📚</span>
            <span class="section-title">知识</span>
          </div>
          <div class="knowledge-base">
            <div class="kb-header">
              <span class="kb-label">知识库</span>
              <span class="kb-count">{{ knowledgeBases.length }} / 5</span>
              <label class="toggle-switch small">
                <input type="checkbox" v-model="kbEnabled" />
                <span class="toggle-slider"></span>
              </label>
              <button class="icon-btn" title="权重">⚖️</button>
              <button class="icon-btn" title="添加知识库" @click="addKnowledgeBase">＋</button>
              <button class="icon-btn" title="配置">⚙️</button>
            </div>
            <div class="kb-list">
              <div v-for="(kb, index) in knowledgeBases" :key="index" class="kb-item">
                <span class="kb-icon">📄</span>
                <span class="kb-name">{{ kb.name }}</span>
                <span class="kb-weight">权重{{ kb.weight }}</span>
                <button class="delete-btn" @click="removeKnowledgeBase(index)">🗑️</button>
              </div>
            </div>
          </div>
        </div>

        <!-- 动态文件解析 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">📎</span>
            <span class="section-title">动态文件解析</span>
            <label class="toggle-switch">
              <input type="checkbox" v-model="fileParseEnabled" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>

        <!-- 联网搜索 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">🌐</span>
            <span class="section-title">联网搜索</span>
            <label class="toggle-switch">
              <input type="checkbox" v-model="webSearchEnabled" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>

        <!-- 样例库 -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">📋</span>
            <span class="section-title">样例库</span>
            <label class="toggle-switch">
              <input type="checkbox" v-model="exampleEnabled" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>

        <!-- 技能区 (MCP 服务) -->
        <div class="config-section">
          <div class="section-header">
            <span class="section-icon">⚡</span>
            <span class="section-title">技能</span>
          </div>
          <div class="mcp-section">
            <div class="mcp-header">
              <span class="mcp-label">MCP 服务</span>
              <span class="mcp-count">{{ mcpServices.length }} / 5</span>
              <button class="add-mcp-btn" @click="addMCPService">+ MCP</button>
            </div>
            <div class="mcp-list">
              <div v-for="(service, index) in mcpServices" :key="index" class="mcp-item">
                <span class="mcp-icon">🔧</span>
                <span class="mcp-name">{{ service.name }}</span>
                <span class="mcp-tools">工具{{ service.tools }}</span>
                <button class="delete-btn" @click="removeMCPService(index)">🗑️</button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧对话执行区 -->
      <div class="right-panel">
        <!-- 顶部工具栏 -->
        <div class="right-toolbar">
          <div class="mode-selector">
            <span class="mode-label">文本对话</span>
            <span class="mode-arrow">▼</span>
          </div>
          <div class="right-actions">
            <button class="action-btn">
              <span class="action-icon">📋</span>
              版本管理
            </button>
            <button class="publish-btn">
              <span class="publish-icon">🚀</span>
              发布
            </button>
          </div>
        </div>

        <!-- 对话与执行日志区 -->
        <div class="chat-exec-area">
          <!-- 消息列表 -->
          <div class="messages-container">
            <div v-for="(msg, msgIndex) in messages" :key="msgIndex" class="message-group">
              <!-- 用户消息 -->
              <div class="user-message">
                <span class="user-avatar">👤</span>
                <div class="message-content">{{ msg.userQuery }}</div>
              </div>

              <!-- 执行状态卡 -->
              <div class="execution-card">
                <div class="exec-status" :class="msg.execStatus">
                  <span class="status-icon">{{ msg.execStatus === 'completed' ? '✅' : '⏳' }}</span>
                  <span class="status-text">{{ msg.execStatus === 'completed' ? '执行完成' : '执行中' }}</span>
                </div>

                <!-- 执行步骤折叠面板 -->
                <div class="exec-steps">
                  <!-- 步骤 1: 知识库检索 -->
                  <div class="exec-step" :class="getStepStatus(msg, 0)">
                    <div class="step-header" @click="toggleStep(msg, 0)">
                      <span class="step-icon">{{ getStepIcon(msg, 0) }}</span>
                      <span class="step-title">知识库检索</span>
                      <span class="step-arrow">{{ msg.steps[0]?.expanded ? '▲' : '▼' }}</span>
                    </div>
                    <div v-if="msg.steps[0]?.expanded" class="step-content">
                      <div class="step-detail">
                        <div class="detail-label">检索命中:</div>
                        <pre class="detail-json">{{ msg.steps[0]?.output || '等待执行...' }}</pre>
                      </div>
                    </div>
                  </div>

                  <!-- 步骤 2: MCP maps_geo -->
                  <div class="exec-step" :class="getStepStatus(msg, 1)">
                    <div class="step-header" @click="toggleStep(msg, 1)">
                      <span class="step-icon">{{ getStepIcon(msg, 1) }}</span>
                      <span class="step-title">MCP: maps_geo</span>
                      <span class="step-arrow">{{ msg.steps[1]?.expanded ? '▲' : '▼' }}</span>
                    </div>
                    <div v-if="msg.steps[1]?.expanded" class="step-content">
                      <div class="step-detail">
                        <div class="detail-label">输入参数:</div>
                        <pre class="detail-json">{{ JSON.stringify(msg.steps[1]?.input || {}, null, 2) }}</pre>
                        <div class="detail-label">输出结果:</div>
                        <pre class="detail-json">{{ msg.steps[1]?.output || '等待执行...' }}</pre>
                      </div>
                    </div>
                  </div>

                  <!-- 步骤 3: MCP maps_around_search -->
                  <div class="exec-step" :class="getStepStatus(msg, 2)">
                    <div class="step-header" @click="toggleStep(msg, 2)">
                      <span class="step-icon">{{ getStepIcon(msg, 2) }}</span>
                      <span class="step-title">MCP: maps_around_search</span>
                      <span class="step-arrow">{{ msg.steps[2]?.expanded ? '▲' : '▼' }}</span>
                    </div>
                    <div v-if="msg.steps[2]?.expanded" class="step-content">
                      <div class="step-detail">
                        <div class="detail-label">输入参数:</div>
                        <pre class="detail-json">{{ JSON.stringify(msg.steps[2]?.input || {}, null, 2) }}</pre>
                        <div class="detail-label">输出结果:</div>
                        <pre class="detail-json">{{ msg.steps[2]?.output || '等待执行...' }}</pre>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- AI 最终回答 -->
              <div v-if="msg.execStatus === 'completed' && msg.aiResponse" class="ai-response">
                <span class="ai-avatar">🏥</span>
                <div class="response-content">
                  <div class="response-text" v-html="renderMarkdown(msg.aiResponse)"></div>
                </div>
              </div>
            </div>
          </div>

          <!-- 输入区 -->
          <div class="input-area">
            <div class="input-wrapper">
              <textarea 
                v-model="userInput" 
                class="input-textarea"
                placeholder="请输入您想问的问题..."
                @keydown.enter.exact.prevent="sendMessage"
              ></textarea>
              <div class="input-footer">
                <span class="input-tips">服务生成的所有内容均由人工智能生成，其生成的准确性和完整性无法保证，不代表我们的态度或观点</span>
                <div class="input-actions">
                  <span class="char-count">{{ userInput.length }} / 30720</span>
                  <button 
                    class="send-btn" 
                    @click="sendMessage"
                    :disabled="!userInput.trim()"
                  >
                    <span class="send-icon">➤</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useHead } from '@vueuse/head'
import { ElMessage } from 'element-plus'

// 设置页面标题
useHead({
  title: 'AI 健康大师 - 配置与执行 - gyAI 超级智能体',
  meta: [
    {
      name: 'description',
      content: 'AI 健康大师配置与执行页面'
    }
  ]
})

const router = useRouter()
const currentUser = ref(null)

// 获取当前登录用户
const getCurrentUser = () => {
  return localStorage.getItem('username')
}

// 返回上一页
const goBack = () => {
  router.push('/')
}

// 页面加载时获取用户信息
getCurrentUser()
currentUser.value = getCurrentUser()

// ========== 左侧配置面板状态 ==========
const promptText = ref(`你是一位 AI 健康大师，可以根据我的需求提供健康建议。
# 知识库
请记住以下材料，他们可能对回答问题有帮助。
\${documents}`)

const visualEnabled = ref(false)
const kbEnabled = ref(true)
const fileParseEnabled = ref(false)
const webSearchEnabled = ref(true)
const exampleEnabled = ref(false)

// 知识库列表
const knowledgeBases = ref([
  { name: '恋爱大师', weight: 1 }
])

// MCP 服务列表
const mcpServices = ref([
  { name: 'Amap Maps', tools: 12 }
])

// 光标位置
let cursorPosition = 0

// 保存光标位置
const saveCursorPosition = (event) => {
  cursorPosition = event.target.selectionStart
}

// 插入变量
const insertVariable = () => {
  const textarea = document.querySelector('.prompt-textarea')
  const text = promptText.value
  const variable = '${documents}'
  
  promptText.value = text.slice(0, cursorPosition) + variable + text.slice(cursorPosition)
  cursorPosition += variable.length
  
  nextTick(() => {
    textarea.focus()
    textarea.setSelectionRange(cursorPosition, cursorPosition)
  })
}

// 插入模板
const insertTemplate = () => {
  ElMessage.info('模板功能开发中')
}

// 优化提示词
const optimizePrompt = () => {
  ElMessage.info('优化功能开发中')
}

// 添加知识库
const addKnowledgeBase = () => {
  ElMessage.info('添加知识库功能开发中')
}

// 删除知识库
const removeKnowledgeBase = (index) => {
  knowledgeBases.value.splice(index, 1)
}

// 添加 MCP 服务
const addMCPService = () => {
  ElMessage.info('添加 MCP 服务功能开发中')
}

// 删除 MCP 服务
const removeMCPService = (index) => {
  mcpServices.value.splice(index, 1)
}

// 字符计数
const charCount = computed(() => {
  return promptText.value.length
})

// ========== 右侧对话执行区状态 ==========
const userInput = ref('')
const messages = ref([])

// 发送消息
const sendMessage = async () => {
  if (!userInput.value.trim()) return

  const query = userInput.value
  userInput.value = ''

  // 添加新消息
  const newMessage = {
    userQuery: query,
    execStatus: 'pending',
    steps: [
      { name: '知识库检索', status: 'waiting', expanded: false, input: null, output: null },
      { name: 'MCP: maps_geo', status: 'waiting', expanded: false, input: null, output: null },
      { name: 'MCP: maps_around_search', status: 'waiting', expanded: false, input: null, output: null }
    ],
    aiResponse: ''
  }

  messages.value.push(newMessage)
  const msgIndex = messages.value.length - 1

  // 模拟执行流程
  await executeSteps(msgIndex)
}

// 执行步骤
const executeSteps = async (msgIndex) => {
  const msg = messages.value[msgIndex]

  // 步骤 1: 知识库检索
  msg.execStatus = 'running'
  msg.steps[0].status = 'running'
  await sleep(800)
  msg.steps[0].status = 'success'
  msg.steps[0].output = `命中知识库片段:
- 健康饮食原则：均衡营养，控制热量
- 运动建议：每周 150 分钟中等强度有氧运动
- 睡眠管理：保持 7-8 小时高质量睡眠`

  // 步骤 2: MCP maps_geo
  msg.steps[1].status = 'running'
  msg.steps[1].input = { address: '上海静安区' }
  await sleep(1000)
  msg.steps[1].status = 'success'
  msg.steps[1].output = JSON.stringify({
    latitude: 31.227718,
    longitude: 121.447348,
    formatted_address: '上海市静安区'
  }, null, 2)

  // 步骤 3: MCP maps_around_search
  msg.steps[2].status = 'running'
  msg.steps[2].input = {
    location: '31.227718,121.447348',
    radius: 5000,
    types: ['park', 'restaurant', 'cafe']
  }
  await sleep(1200)
  msg.steps[2].status = 'success'
  msg.steps[2].output = JSON.stringify({
    results: [
      { name: '静安公园', type: 'park', distance: '1.2km' },
      { name: '星巴克 (南京西路店)', type: 'cafe', distance: '0.8km' },
      { name: '王品台菜 (静安店)', type: 'restaurant', distance: '1.5km' }
    ]
  }, null, 2)

  // 执行完成
  msg.execStatus = 'completed'

  // 生成 AI 回答
  msg.aiResponse = `为了制定一份详细的约会计划，我为您检索了上海静安区 5 公里内的合适地点。

**步骤 1: 获取静安区的经纬度**
- 📍 静安区中心坐标：纬度 31.227718, 经度 121.447348

**步骤 2: 检索周边地点**
基于您的位置，我找到了以下推荐地点：

**步骤 3: 推荐约会计划**

### 🌸 地点 1: 静安公园 (距离 1.2km)
- **类型**: 城市公园
- **推荐理由**: 环境幽静，适合散步聊天，园内有湖泊和花园
- **建议时间**: 下午 2:00 - 4:00
- **活动**: 漫步、拍照、野餐

### ☕ 地点 2: 星巴克 (南京西路店) (距离 0.8km)
- **类型**: 咖啡厅
- **推荐理由**: 经典约会场所，氛围轻松，适合深入交流
- **建议时间**: 下午 4:30 - 6:00
- **推荐**: 手冲咖啡 + 提拉米苏

### 🍽️ 地点 3: 王品台菜 (静安店) (距离 1.5km)
- **类型**: 高档餐厅
- **推荐理由**: 精致台菜，环境优雅，适合浪漫晚餐
- **建议时间**: 晚上 6:30 - 8:30
- **推荐菜**: 台塑牛排、三杯鸡

---

**💡 完整约会路线建议**:
14:00 静安公园漫步 → 16:30 星巴克小憩 → 18:30 王品台菜晚餐

祝您约会愉快！💕`
}

// 获取步骤状态
const getStepStatus = (msg, stepIndex) => {
  const step = msg.steps[stepIndex]
  if (!step) return ''
  return `step-${step.status}`
}

// 获取步骤图标
const getStepIcon = (msg, stepIndex) => {
  const step = msg.steps[stepIndex]
  if (!step) return '⚡'
  
  switch (step.status) {
    case 'waiting': return '⏳'
    case 'running': return '⚡'
    case 'success': return '✅'
    case 'error': return '❌'
    default: return '⚡'
  }
}

// 切换步骤展开/收起
const toggleStep = (msg, stepIndex) => {
  if (msg.steps[stepIndex]) {
    msg.steps[stepIndex].expanded = !msg.steps[stepIndex].expanded
  }
}

// 简单的 Markdown 渲染
const renderMarkdown = (text) => {
  if (!text) return ''
  
  // 粗体
  let html = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
  // 斜体
  html = html.replace(/\*(.*?)\*/g, '<em>$1</em>')
  // 列表
  html = html.replace(/^- (.*$)/gm, '<li>$1</li>')
  html = html.replace(/<li>(.*?)<\/li>/gs, '<ul><li>$1</li></ul>')
  // 标题
  html = html.replace(/^### (.*$)/gm, '<h3>$1</h3>')
  html = html.replace(/^## (.*$)/gm, '<h2>$1</h2>')
  // 换行
  html = html.replace(/\n/g, '<br>')
  
  return html
}

// 辅助函数：睡眠
const sleep = (ms) => {
  return new Promise(resolve => setTimeout(resolve, ms))
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700&display=swap');

/* ========== 全局样式重置 ========== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
}

/* ========== 全局样式变量 - 自然治愈风格 ========== */
:root {
  /* 主色 - 自然治愈绿 */
  --primary-green: #5CDB8F;
  --primary-teal: #3AC8A7;
  
  /* 柔和青柠薄荷 */
  --mint-green: #77E1C1;
  --mint-light: #91E5B9;
  
  /* 辅助色 */
  --bg-light: #F7F9FC;
  --bg-gray: #F2F5F9;
  
  /* 强调色 */
  --accent-orange: #FFAB60;
  
  /* 警示色 */
  --warning-red: #FF8888;
  
  /* 文字色 */
  --text-dark: #2C3E50;
  --text-medium: #5A6C7D;
  --text-light: #8A9BA8;
  
  /* 边框色 */
--border-light: #B0C0D0;
--border-medium: #8A9FB3;
  
  /* 阴影 */
  --shadow-soft: 0 2px 8px rgba(92, 219, 143, 0.1);
  --shadow-hover: 0 4px 16px rgba(92, 219, 143, 0.2);
}

/* ========== 全局布局 ========== */
.health-master-container {
  display: flex;
  flex-direction: column;
  width: 100vw;
  max-width: 100vw;
  height: 100vh;
  max-height: 100vh;
  background: linear-gradient(135deg, var(--bg-light) 0%, var(--bg-gray) 100%);
  font-family: 'Noto Sans SC', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  overflow: hidden;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.health-master-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: radial-gradient(circle at 20% 30%, rgba(92, 219, 143, 0.05) 0%, transparent 50%),
              radial-gradient(circle at 80% 70%, rgba(58, 200, 167, 0.05) 0%, transparent 50%);
  pointer-events: none;
  z-index: 0;
}

/* ========== 顶部导航栏 ========== */
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 3px solid var(--border-medium);
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.1);
  position: sticky;
  top: 0;
  left: 0;
  right: 0;
  z-index: 10;
  flex-shrink: 0;
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.back-button {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: all 0.3s;
}

.back-button:hover {
  background: rgba(92, 219, 143, 0.1);
  box-shadow: var(--shadow-soft);
}

.back-icon {
  font-size: 20px;
  color: var(--primary-teal);
}

.app-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.app-name {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-dark);
  letter-spacing: 0.5px;
}

.save-time {
  font-size: 12px;
  color: var(--text-light);
}

/* 用户信息 */
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  border: 1px solid rgba(92, 219, 143, 0.2);
  border-radius: 20px;
  box-shadow: var(--shadow-soft);
  transition: all 0.3s;
}

.user-info:hover {
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.15), rgba(58, 200, 167, 0.15));
  box-shadow: var(--shadow-hover);
  transform: translateY(-1px);
}

.user-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary-green), var(--primary-teal));
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 14px;
  font-family: inherit;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.3);
}

.user-name {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-dark);
  font-family: inherit;
}

.header-right {
  display: flex;
  gap: 12px;
}

.header-btn {
  padding: 8px 16px;
  border: 1px solid rgba(92, 219, 143, 0.3);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-radius: 8px;
  font-size: 14px;
  color: var(--primary-teal);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  font-weight: 500;
}

.header-btn:hover {
  border-color: var(--primary-teal);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  box-shadow: var(--shadow-soft);
  transform: translateY(-1px);
  color: var(--primary-green);
}

/* ========== 主体内容区 ========== */
.main-content {
  display: flex;
  flex: 1;
  width: 100%;
  height: calc(100vh - 60px);
  overflow: hidden;
  position: relative;
  z-index: 1;
  box-sizing: border-box;
}

/* ========== 左侧配置面板 ========== */
.left-panel {
  width: 400px;
  min-width: 320px;
  height: 100%;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  border-right: 3px solid var(--border-medium);
  overflow-y: auto;
  padding: 16px;
  box-sizing: border-box;
  flex-shrink: 0;
}

.config-section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-light);
}

.config-section:last-child {
  border-bottom: none;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.section-icon {
  font-size: 16px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-dark);
}

/* 提示词编辑器 */
.prompt-editor {
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

.editor-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-bottom: 1px solid var(--border-light);
}

.toolbar-label {
  font-size: 13px;
  color: var(--text-medium);
  font-weight: 500;
}

.toolbar-buttons {
  display: flex;
  gap: 8px;
}

.toolbar-btn {
  padding: 4px 12px;
  border: 1px solid rgba(92, 219, 143, 0.3);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  border-radius: 6px;
  font-size: 12px;
  color: var(--primary-teal);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  font-weight: 500;
}

.toolbar-btn:hover {
  border-color: var(--primary-teal);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.15), rgba(58, 200, 167, 0.15));
  box-shadow: var(--shadow-soft);
  transform: translateY(-1px);
  color: var(--primary-green);
}

.prompt-textarea {
  width: 100%;
  min-height: 200px;
  padding: 12px;
  border: none;
  resize: vertical;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-dark);
  outline: none;
  background: transparent;
  caret-color: var(--primary-teal);
}

.prompt-textarea:focus {
  background: rgba(92, 219, 143, 0.03);
}

.prompt-textarea::selection {
  background: rgba(92, 219, 143, 0.2);
  color: var(--text-dark);
}

.prompt-textarea::placeholder {
  color: var(--text-light);
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-top: 1px solid var(--border-light);
}

.insert-var-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border: 1px dashed rgba(92, 219, 143, 0.3);
  background: rgba(92, 219, 143, 0.05);
  border-radius: 6px;
  font-size: 12px;
  color: var(--primary-teal);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  font-weight: 500;
}

.insert-var-btn:hover {
  border-color: var(--primary-teal);
  background: rgba(92, 219, 143, 0.1);
  box-shadow: var(--shadow-soft);
  color: var(--primary-green);
}

.insert-icon {
  font-size: 14px;
  font-weight: bold;
}

.char-count {
  font-size: 12px;
  color: var(--text-light);
}

/* 开关 */
.toggle-switch {
  position: relative;
  display: inline-flex;
  align-items: center;
  cursor: pointer;
  margin-left: auto;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: relative;
  display: inline-block;
  width: 44px;
  height: 22px;
  background: #E8ECEF;
  border: 2px solid #C5D0E0;
  border-radius: 22px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 1px;
  bottom: 1px;
  background: white;
  border-radius: 50%;
  transition: all 0.3s ease;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15), 0 1px 3px rgba(0, 0, 0, 0.1);
}

.toggle-switch input:checked + .toggle-slider {
  background: linear-gradient(135deg, #5CDB8F, #3AC8A7);
  border-color: #3AC8A7;
  box-shadow: 0 2px 6px rgba(92, 219, 143, 0.3);
}

.toggle-switch input:checked + .toggle-slider:before {
  transform: translateX(22px);
  background: white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
}

.toggle-switch.small .toggle-slider {
  width: 36px;
  height: 18px;
  background: #E8ECEF;
  border: 2px solid #C5D0E0;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
}

.toggle-switch.small .toggle-slider:before {
  height: 14px;
  width: 14px;
  left: 1px;
  bottom: 1px;
}

.toggle-switch.small input:checked + .toggle-slider {
  background: linear-gradient(135deg, #5CDB8F, #3AC8A7);
  border-color: #3AC8A7;
  box-shadow: 0 2px 6px rgba(92, 219, 143, 0.3);
}

.toggle-switch.small input:checked + .toggle-slider:before {
  transform: translateX(18px);
  background: white;
}

/* 知识库 */
.knowledge-base {
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

.kb-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-bottom: 1px solid var(--border-light);
}

.kb-label {
  font-size: 13px;
  color: var(--text-medium);
  font-weight: 500;
}

.kb-count {
  font-size: 12px;
  color: var(--text-light);
  margin-left: auto;
}

.icon-btn {
  padding: 4px 8px;
  border: none;
  background: none;
  font-size: 14px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s;
  color: var(--primary-teal);
}

.icon-btn:hover {
  background: rgba(92, 219, 143, 0.1);
  color: var(--primary-green);
}

.icon-btn:hover {
  background: rgba(92, 219, 143, 0.1);
  box-shadow: var(--shadow-soft);
}

.kb-list {
  padding: 8px;
}

.kb-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: var(--bg-light);
  border-radius: 8px;
  margin-bottom: 8px;
  border: 3px solid var(--border-light);
}

.kb-item:last-child {
  margin-bottom: 0;
}

.kb-icon {
  font-size: 16px;
}

.kb-name {
  flex: 1;
  font-size: 13px;
  color: var(--text-dark);
  font-weight: 500;
}

.kb-weight {
  font-size: 12px;
  color: var(--text-light);
}

.delete-btn {
  padding: 4px 8px;
  border: none;
  background: none;
  font-size: 14px;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.3s;
  color: var(--warning-red);
}

.delete-btn:hover {
  background: rgba(255, 136, 136, 0.1);
  color: var(--warning-red);
}

/* MCP 服务 */
.mcp-section {
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

.mcp-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-bottom: 1px solid var(--border-light);
}

.mcp-label {
  font-size: 13px;
  color: var(--text-medium);
  font-weight: 500;
}

.mcp-count {
  font-size: 12px;
  color: var(--text-light);
  margin-left: auto;
}

.add-mcp-btn {
  padding: 4px 12px;
  border: 1px dashed rgba(92, 219, 143, 0.3);
  background: rgba(92, 219, 143, 0.05);
  border-radius: 6px;
  font-size: 12px;
  color: var(--primary-teal);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  font-weight: 500;
}

.add-mcp-btn:hover {
  border-color: var(--primary-teal);
  background: rgba(92, 219, 143, 0.1);
  box-shadow: var(--shadow-soft);
  color: var(--primary-green);
}

.mcp-list {
  padding: 8px;
}

.mcp-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: var(--bg-light);
  border-radius: 8px;
  border: 3px solid var(--border-light);
}

.mcp-icon {
  font-size: 16px;
}

.mcp-name {
  flex: 1;
  font-size: 13px;
  color: var(--text-dark);
  font-weight: 500;
}

.mcp-tools {
  font-size: 12px;
  color: var(--text-light);
}

/* ========== 右侧对话执行区 ========== */
.right-panel {
  flex: 1;
  min-width: 300px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 100%;
  box-sizing: border-box;
}

.right-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-bottom: 3px solid var(--border-medium);
}

.mode-selector {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.3s;
}

.mode-selector:hover {
  background: rgba(92, 219, 143, 0.1);
  box-shadow: var(--shadow-soft);
}

.mode-label {
  font-size: 14px;
  color: var(--text-dark);
  font-weight: 500;
}

.mode-arrow {
  font-size: 12px;
  color: var(--text-light);
}

.right-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border: 1px solid rgba(92, 219, 143, 0.3);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  border-radius: 8px;
  font-size: 14px;
  color: var(--primary-teal);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  font-weight: 500;
}

.action-btn:hover {
  border-color: var(--primary-teal);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.15), rgba(58, 200, 167, 0.15));
  box-shadow: var(--shadow-soft);
  transform: translateY(-1px);
  color: var(--primary-green);
}

.publish-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 20px;
  border: 1px solid rgba(92, 219, 143, 0.3);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.15), rgba(58, 200, 167, 0.15));
  color: var(--primary-green);
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
  box-shadow: var(--shadow-soft);
}

.publish-btn:hover {
  border-color: var(--primary-teal);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.2), rgba(58, 200, 167, 0.2));
  box-shadow: var(--shadow-hover);
  transform: translateY(-1px);
  color: var(--primary-teal);
}

.publish-icon {
  font-size: 16px;
}

.action-icon, .publish-icon {
  font-size: 16px;
}

/* 对话与执行日志区 */
.chat-exec-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: var(--bg-gray);
  border: 3px solid var(--border-medium);
}

.message-group {
  margin-bottom: 24px;
}

.user-message {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.user-avatar {
  font-size: 32px;
  flex-shrink: 0;
}

.message-content {
  flex: 1;
  padding: 12px 16px;
  background: white;
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-dark);
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

/* 执行状态卡 */
.execution-card {
  background: white;
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 16px;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

.exec-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  font-size: 14px;
  font-weight: 500;
  font-family: inherit;
}

.exec-status.completed {
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  color: var(--primary-green);
  border-bottom: 1px solid var(--border-light);
}

.exec-status.running {
  background: linear-gradient(135deg, rgba(255, 171, 96, 0.1), rgba(255, 136, 136, 0.1));
  color: var(--accent-orange);
  border-bottom: 1px solid var(--border-light);
}

.status-icon {
  font-size: 16px;
}

/* 执行步骤 */
.exec-steps {
  border-top: 3px solid var(--border-medium);
}

.exec-step {
  border-bottom: 3px solid var(--border-light);
}

.exec-step:last-child {
  border-bottom: none;
}

.step-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
}

.step-header:hover {
  background: rgba(92, 219, 143, 0.05);
}

.step-icon {
  font-size: 16px;
}

.step-title {
  flex: 1;
  font-size: 14px;
  color: var(--text-dark);
  font-weight: 500;
}

.step-arrow {
  font-size: 12px;
  color: var(--text-light);
}

/* 步骤状态 */
.step-waiting .step-header {
  background: var(--bg-gray);
}

.step-waiting .step-title {
  color: var(--text-light);
}

.step-running .step-header {
  background: linear-gradient(135deg, rgba(255, 171, 96, 0.05), rgba(255, 136, 136, 0.05));
}

.step-running .step-title {
  color: var(--accent-orange);
}

.step-success .step-header {
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
}

.step-success .step-title {
  color: var(--primary-green);
}

.step-error .step-header {
  background: linear-gradient(135deg, rgba(255, 136, 136, 0.05), rgba(255, 171, 96, 0.05));
}

.step-error .step-title {
  color: var(--warning-red);
}

.step-content {
  padding: 12px 16px;
  background: var(--bg-light);
  border-top: 3px solid var(--border-medium);
}

.step-detail {
  font-size: 13px;
  line-height: 1.6;
  font-family: 'Consolas', 'Monaco', monospace;
}

.detail-label {
  font-weight: 600;
  color: var(--text-dark);
  margin-bottom: 8px;
}

.detail-json {
  background: var(--bg-gray);
  color: var(--primary-teal);
  padding: 12px;
  border-radius: 6px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 12px;
  line-height: 1.5;
  overflow-x: auto;
  margin-bottom: 12px;
  border: 1px solid var(--border-light);
}

.detail-json:last-child {
  margin-bottom: 0;
}

/* AI 回答 */
.ai-response {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-top: 16px;
}

.ai-avatar {
  font-size: 32px;
  flex-shrink: 0;
}

.response-content {
  flex: 1;
  padding: 16px;
  background: white;
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(92, 219, 143, 0.15);
}

.response-text {
  font-size: 14px;
  line-height: 1.8;
  color: var(--text-dark);
}

.response-text h2, .response-text h3 {
  margin: 16px 0 8px;
  color: var(--primary-green);
  font-family: inherit;
  font-weight: 600;
}

.response-text ul {
  margin: 8px 0;
  padding-left: 20px;
}

.response-text li {
  margin: 4px 0;
}

.response-text strong {
  font-weight: 600;
  color: var(--primary-teal);
}

/* 输入区 */
.input-area {
  padding: 16px 20px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-top: 3px solid var(--border-medium);
}

.input-wrapper {
  border: 3px solid var(--border-medium);
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;
  background: white;
}

.input-wrapper:focus-within {
  border-color: var(--primary-teal);
  box-shadow: 0 0 0 4px rgba(58, 200, 167, 0.15);
}

.input-textarea {
  width: 100%;
  min-height: 80px;
  padding: 12px 16px;
  border: none;
  resize: vertical;
  font-family: inherit;
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-dark);
  outline: none;
  background: transparent;
  caret-color: var(--primary-teal);
  font-weight: 500;
}

.input-textarea::placeholder {
  color: var(--text-light);
}

.input-textarea::selection {
  background: rgba(92, 219, 143, 0.2);
  color: var(--text-dark);
}

.input-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 16px;
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.05), rgba(58, 200, 167, 0.05));
  border-top: 1px solid var(--border-light);
}

.input-tips {
  font-size: 12px;
  color: var(--text-light);
}

.input-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.send-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 1px solid rgba(92, 219, 143, 0.3);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.1), rgba(58, 200, 167, 0.1));
  color: var(--primary-green);
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: var(--shadow-soft);
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.1) rotate(-10deg);
  box-shadow: var(--shadow-hover);
  border-color: var(--primary-teal);
  background: linear-gradient(135deg, rgba(92, 219, 143, 0.15), rgba(58, 200, 167, 0.15));
}

.send-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.send-icon {
  font-size: 18px;
}

/* 滚动条样式 */
.left-panel::-webkit-scrollbar,
.messages-container::-webkit-scrollbar {
  width: 8px;
}

.left-panel::-webkit-scrollbar-track,
.messages-container::-webkit-scrollbar-track {
  background: var(--bg-gray);
  border-radius: 4px;
}

.left-panel::-webkit-scrollbar-thumb,
.messages-container::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, var(--primary-green), var(--primary-teal));
  border-radius: 4px;
  box-shadow: 0 0 5px rgba(92, 219, 143, 0.3);
}

.left-panel::-webkit-scrollbar-thumb:hover,
.messages-container::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, var(--primary-teal), var(--mint-green));
  box-shadow: 0 0 10px rgba(92, 219, 143, 0.5);
}

/* ========== 响应式设计 ========== */

/* 大屏幕桌面 (1920px+) */
@media (min-width: 1920px) {
  .left-panel {
    width: 450px;
    min-width: 400px;
  }
  
  .header {
    padding: 14px 24px;
  }
  
  .app-name {
    font-size: 22px;
  }
}

/* 中等屏幕桌面 (1366px - 1919px) */
@media (min-width: 1366px) and (max-width: 1919px) {
  .left-panel {
    width: 380px;
    min-width: 320px;
  }
}

/* 小屏幕桌面/平板横屏 (1024px - 1365px) */
@media (min-width: 1024px) and (max-width: 1365px) {
  .left-panel {
    width: 340px;
    min-width: 300px;
  }
  
  .header {
    padding: 10px 16px;
  }
  
  .app-name {
    font-size: 18px;
  }
  
  .header-btn {
    padding: 6px 12px;
    font-size: 13px;
  }
}

/* 平板竖屏 (768px - 1023px) */
@media (min-width: 768px) and (max-width: 1023px) {
  .main-content {
    flex-direction: column;
    height: calc(100vh - 56px);
  }
  
  .left-panel {
    width: 100%;
    min-width: auto;
    height: auto;
    max-height: 40vh;
    border-right: none;
    border-bottom: 3px solid var(--border-medium);
    flex-shrink: 0;
  }
  
  .right-panel {
    min-width: auto;
    flex: 1;
  }
  
  .header {
    padding: 10px 14px;
  }
  
  .app-name {
    font-size: 17px;
  }
  
  .user-info {
    display: none;
  }
  
  .save-time {
    display: none;
  }
}

/* 大屏手机 (540px - 767px) */
@media (min-width: 540px) and (max-width: 767px) {
  .main-content {
    flex-direction: column;
    height: calc(100vh - 52px);
  }
  
  .left-panel {
    width: 100%;
    min-width: auto;
    height: auto;
    max-height: 35vh;
    border-right: none;
    border-bottom: 3px solid var(--border-medium);
    padding: 12px;
  }
  
  .right-panel {
    min-width: auto;
  }
  
  .header {
    padding: 8px 12px;
  }
  
  .app-name {
    font-size: 16px;
  }
  
  .header-btn {
    padding: 6px 10px;
    font-size: 12px;
  }
  
  .user-info {
    display: none;
  }
  
  .save-time {
    display: none;
  }
  
  .mode-label {
    font-size: 13px;
  }
  
  .action-btn {
    padding: 6px 12px;
    font-size: 13px;
  }
}

/* 小屏手机 (320px - 539px) */
@media (max-width: 539px) {
  .header {
    padding: 8px 10px;
    height: 52px;
  }
  
  .main-content {
    flex-direction: column;
    height: calc(100vh - 52px);
  }
  
  .left-panel {
    width: 100%;
    min-width: auto;
    height: auto;
    max-height: 30vh;
    border-right: none;
    border-bottom: 3px solid var(--border-medium);
    padding: 10px;
  }
  
  .right-panel {
    min-width: auto;
  }
  
  .app-name {
    font-size: 15px;
  }
  
  .back-button {
    padding: 6px;
  }
  
  .back-icon {
    font-size: 18px;
  }
  
  .header-btn {
    padding: 5px 8px;
    font-size: 11px;
  }
  
  .user-info {
    display: none;
  }
  
  .save-time {
    display: none;
  }
  
  .mode-selector {
    padding: 6px 8px;
  }
  
  .mode-label {
    font-size: 12px;
  }
  
  .action-btn {
    padding: 5px 10px;
    font-size: 12px;
    gap: 4px;
  }
  
  .publish-btn {
    padding: 5px 12px;
    font-size: 12px;
  }
  
  .messages-container {
    padding: 12px;
  }
  
  .message-content {
    padding: 10px 12px;
    font-size: 13px;
  }
  
  .response-content {
    padding: 12px;
  }
  
  .response-text {
    font-size: 13px;
  }
  
  .input-area {
    padding: 12px;
  }
  
  .input-textarea {
    font-size: 13px;
    min-height: 70px;
  }
  
  .send-btn {
    width: 32px;
    height: 32px;
  }
  
  .send-icon {
    font-size: 16px;
  }
  
  /* 隐藏次要元素，优化小屏显示 */
  .mode-arrow {
    display: none;
  }
  
  .input-tips {
    font-size: 11px;
  }
  
  .section-title {
    font-size: 13px;
  }
  
  .toolbar-label {
    font-size: 12px;
  }
  
  .kb-label,
  .mcp-label {
    font-size: 12px;
  }
  
  .toggle-switch {
    transform: scale(0.9);
    transform-origin: right center;
  }
}

/* 横屏模式优化 */
@media (max-height: 500px) and (orientation: landscape) {
  .header {
    height: 48px;
    padding: 8px 12px;
  }
  
  .main-content {
    height: calc(100vh - 48px);
  }
  
  .left-panel {
    max-height: none;
    width: 280px;
  }
  
  .app-name {
    font-size: 16px;
  }
  
  .header-btn {
    padding: 6px 10px;
    font-size: 12px;
  }
  
  .messages-container {
    padding: 12px;
  }
  
  .input-area {
    padding: 10px;
  }
  
  .input-textarea {
    min-height: 60px;
  }
}

/* 打印样式 */
@media print {
  .header,
  .left-panel,
  .input-area,
  .right-toolbar {
    display: none;
  }
  
  .right-panel {
    width: 100%;
  }
  
  .messages-container {
    overflow: visible;
  }
}
</style>
