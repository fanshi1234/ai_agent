<template>
  <div class="auth-container">
    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <span class="back-icon">←</span>
    </button>
    
    <div class="auth-card">
      <div class="card-glow"></div>
      
      <!-- 切换按钮 -->
      <div class="auth-tabs">
        <button 
          :class="['tab-btn', { active: isLogin }]" 
          @click="isLogin = true"
        >
          登录
        </button>
        <button 
          :class="['tab-btn', { active: !isLogin }]" 
          @click="isLogin = false"
        >
          注册
        </button>
      </div>
      
      <!-- 登录表单 -->
      <div v-if="isLogin" class="auth-form">
        <h2 class="form-title">用户登录</h2>
        
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            v-model="loginForm.username" 
            type="text" 
            class="form-input"
            placeholder="请输入用户名"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">密码</label>
          <div class="password-input-wrapper">
            <input 
              v-model="loginForm.password" 
              :type="showLoginPassword ? 'text' : 'password'" 
              class="form-input"
              placeholder="请输入密码"
            />
            <button 
              type="button"
              class="password-toggle-btn" 
              @click="showLoginPassword = !showLoginPassword"
              tabindex="-1"
            >
              <span class="eye-icon">{{ showLoginPassword ? '👁️' : '👁️‍🗨️' }}</span>
            </button>
          </div>
        </div>
        
        <button class="submit-btn" @click="handleLogin">
          登录
        </button>
      </div>
      
      <!-- 注册表单 -->
      <div v-else class="auth-form">
        <h2 class="form-title">用户注册</h2>
        
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            v-model="registerForm.username" 
            type="text" 
            class="form-input"
            placeholder="请输入用户名"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">密码</label>
          <div class="password-input-wrapper">
            <input 
              v-model="registerForm.password" 
              :type="showRegisterPassword ? 'text' : 'password'" 
              class="form-input"
              placeholder="请输入密码"
            />
            <button 
              type="button"
              class="password-toggle-btn" 
              @click="showRegisterPassword = !showRegisterPassword"
              tabindex="-1"
            >
              <span class="eye-icon">{{ showRegisterPassword ? '👁️' : '👁️‍🗨️' }}</span>
            </button>
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label">确认密码</label>
          <div class="password-input-wrapper">
            <input 
              v-model="registerForm.confirmPassword" 
              :type="showConfirmPassword ? 'text' : 'password'" 
              class="form-input"
              placeholder="请再次输入密码"
            />
            <button 
              type="button"
              class="password-toggle-btn" 
              @click="showConfirmPassword = !showConfirmPassword"
              tabindex="-1"
            >
              <span class="eye-icon">{{ showConfirmPassword ? '👁️' : '👁️‍🗨️' }}</span>
            </button>
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label">邮箱（可选）</label>
          <input 
            v-model="registerForm.email" 
            type="email" 
            class="form-input"
            placeholder="请输入邮箱"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">手机号（可选）</label>
          <input 
            v-model="registerForm.phone" 
            type="tel" 
            class="form-input"
            placeholder="请输入手机号"
          />
        </div>
        
        <button class="submit-btn" @click="handleRegister">
          注册
        </button>
      </div>
      
      <!-- 已登录状态 -->
      <div v-if="isLoggedIn" class="user-info">
        <div class="avatar-circle">
          <span class="avatar-text">{{ currentUser?.username?.charAt(0)?.toUpperCase() }}</span>
        </div>
        <div class="username">{{ currentUser?.username }}</div>
        
        <div class="user-actions">
          <button class="action-btn delete-btn" @click="showDeleteModal = true">
            删除账户
          </button>
          <button class="action-btn logout-btn" @click="handleLogout">
            退出登录
          </button>
        </div>
      </div>
    </div>
    
    <!-- 删除账户确认模态框 -->
    <div v-if="showDeleteModal" class="modal-overlay" @click="showDeleteModal = false">
      <div class="modal-content" @click.stop>
        <h3 class="modal-title">确认删除账户</h3>
        <p class="modal-text">此操作不可恢复，确定要删除账户吗？</p>
        
        <div class="form-group">
          <label class="form-label">请输入密码确认</label>
          <input 
            v-model="deleteForm.password" 
            type="password" 
            class="form-input"
            placeholder="请输入密码"
          />
        </div>
        
        <div class="modal-actions">
          <button class="modal-btn cancel-btn" @click="showDeleteModal = false">
            取消
          </button>
          <button class="modal-btn delete-btn" @click="handleDeleteAccount">
            确认删除
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useHead } from '@vueuse/head'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

// 设置页面标题
useHead({
  title: '用户登录 - gyAI 超级智能体',
  meta: [
    {
      name: 'description',
      content: '用户登录注册页面'
    }
  ]
})

const router = useRouter()

// 返回主页
const goBack = () => {
  router.push('/')
}

// 状态管理
const isLogin = ref(true) // true=登录，false=注册
const isLoggedIn = ref(false)
const showDeleteModal = ref(false)
const showLoginPassword = ref(false)
const showRegisterPassword = ref(false)
const showConfirmPassword = ref(false)

// 登录表单
const loginForm = ref({
  username: '',
  password: ''
})

// 注册表单
const registerForm = ref({
  username: '',
  password: '',
  confirmPassword: '',
  email: '',
  phone: ''
})

// 删除账户表单
const deleteForm = ref({
  password: ''
})

// 当前用户信息
const currentUser = ref(null)

// API 基础 URL
const API_BASE_URL = 'http://localhost:8122/api'

// 检查登录状态
onMounted(() => {
  const token = localStorage.getItem('token')
  const username = localStorage.getItem('username')
  
  if (token && username) {
    isLoggedIn.value = true
    currentUser.value = { username }
  }
})

// 处理登录
const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.error('请输入用户名和密码')
    return
  }
  
  try {
    const response = await fetch(`${API_BASE_URL}/user/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(loginForm.value)
    })
    
    const data = await response.json()
    
    if (response.ok) {
      // 保存 token 和用户信息
      localStorage.setItem('token', data.access_token)
      localStorage.setItem('username', data.username)
      
      isLoggedIn.value = true
      currentUser.value = { username: data.username }
      
      ElMessage.success('登录成功')
      
      // 清空表单
      loginForm.value = {
        username: '',
        password: ''
      }
      
      // 跳转到首页
      setTimeout(() => {
        router.push('/')
      }, 500)
    } else {
      ElMessage.error(data.detail || '登录失败')
    }
  } catch (error) {
    console.error('登录错误:', error)
    // 显示更详细的错误信息
    if (error.message) {
      ElMessage.error(`网络错误：${error.message}`)
    } else {
      ElMessage.error('网络错误，请稍后重试')
    }
  }
}

// 处理注册
const handleRegister = async () => {
  if (!registerForm.value.username || !registerForm.value.password) {
    ElMessage.error('请输入用户名和密码')
    return
  }
  
  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    ElMessage.error('两次输入的密码不一致')
    return
  }
  
  if (registerForm.value.password.length < 6) {
    ElMessage.error('密码长度不能少于 6 位')
    return
  }
  
  try {
    const response = await fetch(`${API_BASE_URL}/user/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: registerForm.value.username,
        password: registerForm.value.password,
        email: registerForm.value.email || undefined,
        phone: registerForm.value.phone || undefined
      })
    })
    
    const data = await response.json()
    
    if (response.ok) {
      ElMessage.success('注册成功，请登录')
      isLogin.value = true
      
      // 清空表单
      registerForm.value = {
        username: '',
        password: '',
        confirmPassword: '',
        email: '',
        phone: ''
      }
    } else {
      ElMessage.error(data.detail || '注册失败')
    }
  } catch (error) {
    console.error('注册错误:', error)
    // 显示更详细的错误信息
    if (error.message) {
      ElMessage.error(`网络错误：${error.message}`)
    } else {
      ElMessage.error('网络错误，请稍后重试')
    }
  }
}

// 处理登出
const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  
  isLoggedIn.value = false
  currentUser.value = null
  
  ElMessage.success('已退出登录')
}

// 处理删除账户
const handleDeleteAccount = async () => {
  const token = localStorage.getItem('token')
  const username = localStorage.getItem('username')
  
  if (!deleteForm.value.password) {
    ElMessage.error('请输入密码')
    return
  }
  
  try {
    const response = await fetch(`${API_BASE_URL}/user/delete`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: username,
        password: deleteForm.value.password
      })
    })
    
    const data = await response.json()
    
    if (response.ok) {
      ElMessage.success('账户已删除')
      showDeleteModal.value = false
      handleLogout()
    } else {
      ElMessage.error(data.detail || '删除失败')
    }
  } catch (error) {
    console.error('删除错误:', error)
    ElMessage.error('网络错误，请稍后重试')
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700&display=swap');

/* 全局样式重置 */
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

#app {
  width: 100%;
  height: 100%;
}

:root {
  --neon-blue: #00f0ff;
  --neon-purple: #9000ff;
  --neon-pink: #ff00d4;
  --neon-green: #00ff88;
  --neon-red: #ff4757;
  --cyber-black: #0a0a12;
  --cyber-dark: #111122;
  --cyber-light: #edf7ff;
}

.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100vw;
  height: 100vh;
  background-color: var(--cyber-dark);
  background-image: 
    linear-gradient(0deg, rgba(8, 17, 34, 0.9), rgba(5, 8, 20, 0.9)),
    url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><rect x="0" y="0" width="100" height="1" fill="%23111133" opacity="0.3"/><rect x="0" y="0" width="1" height="100" fill="%23111133" opacity="0.3"/></svg>');
  background-size: auto, 40px 40px;
  padding: 20px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
}

.auth-card {
  width: 100%;
  max-width: 450px;
  background-color: rgba(17, 23, 41, 0.7);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  box-shadow: 
    0 8px 32px rgba(0, 240, 255, 0.2),
    inset 0 0 0 1px rgba(255, 255, 255, 0.1);
  padding: 40px;
  position: relative;
  overflow: hidden;
}

.card-glow {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(
    circle at center,
    rgba(0, 240, 255, 0.1) 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.5s;
  pointer-events: none;
}

.card-glow {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(
    circle at center,
    rgba(0, 240, 255, 0.1) 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.5s;
  pointer-events: none;
}

.auth-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
}

.tab-btn {
  flex: 1;
  padding: 12px;
  background-color: rgba(0, 240, 255, 0.1);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 8px;
  color: white; /* 更亮的白色 */
  font-family: 'Orbitron', sans-serif;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
  text-shadow: 0 0 5px rgba(0, 240, 255, 0.5);
}

.tab-btn.active {
  background-color: rgba(0, 240, 255, 0.2);
  border-color: var(--neon-blue);
  box-shadow: 
    0 0 10px rgba(0, 240, 255, 0.3),
    0 0 20px rgba(0, 240, 255, 0.2);
  color: white;
  text-shadow: 
    0 0 10px rgba(0, 240, 255, 0.8),
    0 0 20px rgba(0, 240, 255, 0.6);
}

.form-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.8rem;
  font-weight: 700;
  color: white; /* 更亮的白色 */
  text-align: center;
  margin-bottom: 30px;
  text-shadow: 
    0 0 10px rgba(0, 240, 255, 0.8),
    0 0 20px rgba(0, 240, 255, 0.6),
    0 0 30px rgba(0, 240, 255, 0.4); /* 更强的发光效果 */
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  color: white; /* 更亮的白色 */
  font-size: 0.9rem;
  margin-bottom: 8px;
  font-family: 'Orbitron', sans-serif;
  text-shadow: 0 0 5px rgba(0, 240, 255, 0.5); /* 添加发光效果 */
}

.form-input {
  width: 100%;
  padding: 12px 16px;
  background-color: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 8px;
  color: white; /* 白色文字 */
  font-size: 1rem;
  transition: all 0.3s;
  caret-color: white; /* 白色光标 */
}

.form-input:focus {
  outline: none;
  border-color: var(--neon-blue);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
}

.form-input::placeholder {
  color: rgba(255, 255, 255, 0.3);
}

/* 密码输入框包装器 */
.password-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.password-input-wrapper .form-input {
  padding-right: 45px; /* 为眼睛图标留出空间 */
}

/* 密码切换按钮 */
.password-toggle-btn {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  padding: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  outline: none;
}

.password-toggle-btn:hover {
  opacity: 0.8;
  transform: translateY(-50%) scale(1.1);
}

.eye-icon {
  font-size: 18px;
  filter: drop-shadow(0 0 5px rgba(0, 240, 255, 0.5));
}

.submit-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(90deg, #0088ff, #00b2ff);
  border: none;
  border-radius: 8px;
  color: white;
  font-family: 'Orbitron', sans-serif;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 10px;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(0, 178, 255, 0.5);
}

.user-info {
  text-align: center;
  padding: 20px 0;
}

.avatar-circle {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #00c853, #69f0ae);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  box-shadow: 0 0 20px rgba(0, 200, 83, 0.5);
}

.avatar-text {
  font-size: 2.5rem;
  font-weight: bold;
  color: white;
  font-family: 'Orbitron', sans-serif;
}

.username {
  font-size: 1.5rem;
  color: white; /* 更亮的白色 */
  font-family: 'Orbitron', sans-serif;
  margin-bottom: 30px;
  text-shadow: 0 0 10px rgba(0, 240, 255, 0.6);
}

.user-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
}

.action-btn {
  flex: 1;
  padding: 12px 20px;
  border: none;
  border-radius: 8px;
  font-family: 'Orbitron', sans-serif;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.delete-btn {
  background: linear-gradient(90deg, #ff4757, #ff6b81);
  color: white;
}

.delete-btn:hover {
  box-shadow: 0 0 15px rgba(255, 71, 87, 0.5);
  transform: translateY(-2px);
}

.logout-btn {
  background: linear-gradient(90deg, #57606f, #747d8c);
  color: white;
}

.logout-btn:hover {
  box-shadow: 0 0 15px rgba(116, 125, 140, 0.5);
  transform: translateY(-2px);
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.7);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background-color: rgba(17, 23, 41, 0.95);
  border-radius: 16px;
  padding: 30px;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 8px 32px rgba(255, 71, 87, 0.3);
  border: 1px solid rgba(255, 71, 87, 0.3);
}

.modal-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--neon-red);
  text-align: center;
  margin-bottom: 15px;
}

.modal-text {
  color: var(--cyber-light);
  text-align: center;
  margin-bottom: 25px;
  font-size: 1rem;
}

.modal-actions {
  display: flex;
  gap: 15px;
  margin-top: 25px;
}

.modal-btn {
  flex: 1;
  padding: 12px;
  border: none;
  border-radius: 8px;
  font-family: 'Orbitron', sans-serif;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.cancel-btn {
  background-color: rgba(255, 255, 255, 0.1);
  color: var(--cyber-light);
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.cancel-btn:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

.modal-btn.delete-btn {
  background: linear-gradient(90deg, #ff4757, #ff6b81);
  color: white;
}

.modal-btn.delete-btn:hover {
  box-shadow: 0 0 15px rgba(255, 71, 87, 0.5);
  transform: translateY(-2px);
}

/* 返回按钮 */
.back-btn {
  position: fixed;
  top: 20px;
  left: 20px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(90deg, #57606f, #747d8c);
  color: white;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  box-shadow: 0 0 10px rgba(116, 125, 140, 0.3);
  z-index: 1000;
}

.back-btn:hover {
  transform: scale(1.1);
  box-shadow: 0 0 20px rgba(116, 125, 140, 0.5);
}

.back-icon {
  font-size: 1.5rem;
  line-height: 1;
}
/* 响应式设计 */
@media (max-width: 480px) {
  .auth-card {
    padding: 30px 20px;
  }
  
  .form-title {
    font-size: 1.5rem;
  }
  
  .user-actions {
    flex-direction: column;
  }
  
  .modal-actions {
    flex-direction: column;
  }
  
  .back-btn {
    top: 10px;
    left: 10px;
    width: 32px;
    height: 32px;
  }
  
  .back-icon {
    font-size: 1.2rem;
  }
}

/* 平板响应式 (481px - 768px) */
@media (min-width: 481px) and (max-width: 768px) {
  .auth-card {
    max-width: 400px;
    padding: 35px 25px;
  }
  
  .form-title {
    font-size: 1.6rem;
  }
}

/* 小屏桌面响应式 (769px - 1024px) */
@media (min-width: 769px) and (max-width: 1024px) {
  .auth-card {
    max-width: 420px;
  }
}

/* 横屏模式优化 */
@media (max-height: 500px) and (orientation: landscape) {
  .auth-container {
    padding: 10px;
  }
  
  .auth-card {
    padding: 20px;
    max-width: 500px;
  }
  
  .auth-tabs {
    margin-bottom: 20px;
  }
  
  .tab-btn {
    padding: 10px;
  }
  
  .form-group {
    margin-bottom: 15px;
  }
  
  .form-title {
    font-size: 1.4rem;
    margin-bottom: 20px;
  }
  
  .submit-btn {
    padding: 12px;
    margin-top: 5px;
  }
  
  .back-btn {
    top: 8px;
    left: 8px;
    width: 32px;
    height: 32px;
  }
}
</style>
