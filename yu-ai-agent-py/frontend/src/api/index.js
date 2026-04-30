import axios from 'axios'

// API 基础 URL 配置
// 开发环境：使用 Vite 代理到 Python 后端 (http://localhost:8123)
// 生产环境：使用相对路径 (/api)，由 Nginx 代理到后端
const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? '/api'
  : 'http://localhost:8123/api'

// 创建 axios 实例
const request = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    // 可以在这里添加 token 等认证信息
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('响应错误:', error)
    return Promise.reject(error)
  }
)

// 封装 SSE 连接
export const connectSSE = (url, params, onMessage, onError) => {
  // 构建带参数的 URL
  const queryString = Object.keys(params)
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
  
  const fullUrl = `${API_BASE_URL}${url}?${queryString}`
  
  console.log('SSE 连接:', fullUrl)
  
  // 创建 EventSource
  const eventSource = new EventSource(fullUrl)
  
  eventSource.onmessage = event => {
    let data = event.data
    
    console.log('收到 SSE 消息:', data)
    
    // 检查是否是特殊标记
    if (data === '[DONE]') {
      if (onMessage) onMessage('[DONE]')
    } else {
      // 处理普通消息
      if (onMessage) onMessage(data)
    }
  }
  
  eventSource.onerror = error => {
    console.error('SSE 连接错误:', error)
    if (onError) onError(error)
    eventSource.close()
  }
  
  // 返回 eventSource 实例，以便后续可以关闭连接
  return eventSource
}

// AI 恋爱大师聊天（SSE 流式）
export const chatWithLoveApp = (message, chatId) => {
  return connectSSE('/ai/love_app/chat/sse', { message, chatId })
}

// AI 健康大师聊天（SSE 流式）
export const chatWithHealthApp = (message, chatId) => {
  return connectSSE('/ai/health_app/chat/sse', { message, chatId })
}

// AI 超级智能体聊天（SSE 流式）
export const chatWithManus = (message) => {
  return connectSSE('/ai/manus/chat', { message })
}

// 健康检查
export const checkHealth = () => {
  return request.get('/health')
}

export default {
  chatWithLoveApp,
  chatWithHealthApp,
  chatWithManus,
  checkHealth
}
