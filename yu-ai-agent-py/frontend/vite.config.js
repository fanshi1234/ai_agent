import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  server: {
    port: 8123,
    cors: true,
    proxy: {
      // 开发环境代理 API 请求到 Python 后端
      '/api': {
        target: 'http://localhost:8122',
        changeOrigin: true,
        secure: false,
        // SSE 需要配置 ws
        ws: true
      }
    }
  }
})
