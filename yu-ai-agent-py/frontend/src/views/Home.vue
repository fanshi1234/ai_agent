<script setup>
import { useRouter } from 'vue-router'
import { useHead } from '@vueuse/head'
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

// 设置页面标题和元数据
useHead({
  title: 'gy AI 超级智能体应用平台 - 首页',
  meta: [
    {
      name: 'description',
      content: 'gy AI 超级智能体应用平台提供 AI 恋爱大师、AI 健康大师和 AI 超级智能体服务，满足您的各种 AI 对话需求'
    },
    {
      name: 'keywords',
      content: 'AI 智能体，AI 应用，AI 恋爱大师，AI 健康大师，AI 助手，智能对话，gy，AI 超级智能体，首页'
    }
  ]
})

const router = useRouter()
const isLoggedIn = ref(false)
const currentUser = ref(null)
const showMenu = ref(false)
const showChangePasswordModal = ref(false)
const userWrapper = ref(null)

// 修改密码表单
const changePasswordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 检查登录状态
onMounted(() => {
  const token = localStorage.getItem('token')
  const username = localStorage.getItem('username')
  
  if (token && username) {
    isLoggedIn.value = true
    currentUser.value = { username }
  }
  
  // 点击外部关闭菜单
  document.addEventListener('click', handleClickOutside)
})

// 切换菜单显示
const toggleMenu = () => {
  showMenu.value = !showMenu.value
}

// 点击外部关闭菜单
const handleClickOutside = (event) => {
  if (userWrapper.value && !userWrapper.value.contains(event.target)) {
    showMenu.value = false
  }
}

const navigateTo = (path) => {
  router.push(path)
}

const goToAuth = () => {
  router.push('/auth')
}

const handleLogout = () => {
  showMenu.value = false
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  isLoggedIn.value = false
  currentUser.value = null
  ElMessage.success('已退出登录')
}

// 修改密码
const handleChangePassword = async () => {
  if (!changePasswordForm.value.oldPassword || !changePasswordForm.value.newPassword) {
    ElMessage.error('请填写所有密码字段')
    return
  }
  
  if (changePasswordForm.value.newPassword !== changePasswordForm.value.confirmPassword) {
    ElMessage.error('两次输入的新密码不一致')
    return
  }
  
  if (changePasswordForm.value.newPassword.length < 6) {
    ElMessage.error('密码长度不能少于 6 位')
    return
  }
  
  try {
    const token = localStorage.getItem('token')
    const username = localStorage.getItem('username')
    
    const response = await fetch('http://localhost:8122/api/user/change-password', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        username: username,
        old_password: changePasswordForm.value.oldPassword,
        new_password: changePasswordForm.value.newPassword
      })
    })
    
    const data = await response.json()
    
    if (response.ok) {
      ElMessage.success('密码修改成功，请重新登录')
      showChangePasswordModal.value = false
      // 清空表单
      changePasswordForm.value = {
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      }
      // 退出登录，让用户重新登录
      setTimeout(() => {
        handleLogout()
      }, 1000)
    } else {
      ElMessage.error(data.detail || '密码修改失败')
    }
  } catch (error) {
    console.error('修改密码错误:', error)
    ElMessage.error('网络错误，请稍后重试')
  }
}
</script>

<template>
  <div class="home-container">
    <!-- 右上角按钮组 -->
    <div class="auth-button-container">
      <template v-if="isLoggedIn">
        <div class="user-info">
          <div class="user-name-wrapper" ref="userWrapper">
            <span class="user-name" @click="toggleMenu">{{ currentUser?.username }}</span>
            <span class="dropdown-arrow" :class="{ 'rotate': showMenu }">▼</span>
            
            <!-- 弹出菜单 -->
            <div v-if="showMenu" class="user-menu">
              <div class="menu-item" @click="showChangePasswordModal = true">
                <span class="menu-icon">🔑</span>
                <span>修改密码</span>
              </div>
              <div class="menu-item" @click="handleLogout">
                <span class="menu-icon">🚪</span>
                <span>退出登录</span>
              </div>
            </div>
          </div>
        </div>
      </template>
      <template v-else>
        <button class="login-btn" @click="goToAuth">登录/注册</button>
      </template>
    </div>
    
    <div class="header">
      <div class="glitch-wrapper">
        <h1 class="glitch-title">gy AI 超级智能体</h1>
      </div>
      <p class="subtitle">/ 探索 AI 的无限可能 /</p>
      <div class="cyber-line"></div>
    </div>
    
    <div class="apps-container">
      <div class="app-card" @click="navigateTo('/love-master')">
        <div class="card-glow"></div>
        <div class="app-icon love-icon">❤️</div>
        <div class="app-info">
          <div class="app-title">AI 恋爱大师</div>
          <div class="app-desc">智能情感顾问，帮你解答恋爱烦恼</div>
        </div>
        <div class="app-button">
          <span class="btn-text">立即体验</span>
          <span class="btn-icon">→</span>
        </div>
      </div>
      
      <div class="app-card" @click="navigateTo('/health-master')">
        <div class="card-glow"></div>
        <div class="app-icon health-icon">🏥</div>
        <div class="app-info">
          <div class="app-title">AI 健康大师</div>
          <div class="app-desc">专业健康顾问，提供健康咨询建议</div>
        </div>
        <div class="app-button">
          <span class="btn-text">立即体验</span>
          <span class="btn-icon">→</span>
        </div>
      </div>

    </div>
    
    <div class="cyber-circles">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
    </div>
    
    <!-- 修改密码模态框 -->
    <div v-if="showChangePasswordModal" class="modal-overlay" @click="showChangePasswordModal = false">
      <div class="modal-content" @click.stop>
        <h3 class="modal-title">修改密码</h3>
        
        <div class="form-group">
          <label class="form-label">当前密码</label>
          <input 
            v-model="changePasswordForm.oldPassword" 
            type="password" 
            class="form-input"
            placeholder="请输入当前密码"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">新密码</label>
          <input 
            v-model="changePasswordForm.newPassword" 
            type="password" 
            class="form-input"
            placeholder="请输入新密码"
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">确认新密码</label>
          <input 
            v-model="changePasswordForm.confirmPassword" 
            type="password" 
            class="form-input"
            placeholder="请再次输入新密码"
          />
        </div>
        
        <div class="modal-actions">
          <button class="modal-btn cancel-btn" @click="showChangePasswordModal = false">
            取消
          </button>
          <button class="modal-btn confirm-btn" @click="handleChangePassword">
            确认修改
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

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

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700&display=swap');

/* 全局样式变量 */
:root {
  --primary-color: #5CDB8F;
  --secondary-color: #3AC8A7;
  --accent-color: #77E1C1;
  --light-accent: #91E5B9;
  --background-primary: #F7F9FC;
  --background-secondary: #F2F5F9;
  --border-light: #B0C0D0;
  --border-dark: #8A9FB3;
  --text-primary: #2D3748;
  --text-secondary: #4A5568;
  --success-color: #5CDB8F;
  --warning-color: #FFAB60;
  --danger-color: #FF8888;
}

.home-container {
  display: flex;
  flex-direction: column;
  width: 100vw;
  height: 100vh;
  background-color: var(--background-primary);
  background-image: 
    linear-gradient(0deg, rgba(242, 245, 249, 0.9), rgba(247, 249, 252, 0.9)),
    url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><rect x="0" y="0" width="100" height="1" fill="%23E1E8F0" opacity="0.3"/><rect x="0" y="0" width="1" height="100" fill="%23E1E8F0" opacity="0.3"/></svg>');
  background-size: auto, 40px 40px;
  font-family: 'Orbitron', sans-serif;
  overflow: hidden;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
}

/* 右上角按钮容器 */
.auth-button-container {
  position: absolute;
  top: 20px;
  right: 20px;
  z-index: 100;
  display: flex;
  align-items: center;
  gap: 10px;
}

.login-btn, .logout-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 25px;
  font-family: 'Orbitron', sans-serif;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  text-decoration: none;
  display: inline-block;
}

.login-btn {
  background: linear-gradient(90deg, #0088ff, #00b2ff);
  color: white;
  box-shadow: 0 0 10px rgba(0, 178, 255, 0.3);
}

.login-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(0, 178, 255, 0.5);
}

.logout-btn {
  background: linear-gradient(90deg, #ff4757, #ff6b81);
  color: white;
  box-shadow: 0 0 10px rgba(255, 71, 87, 0.3);
  margin-left: 10px;
}

.logout-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(255, 71, 87, 0.5);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-name-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  cursor: pointer;
}

.user-name {
  color: #ffffff;
  font-family: 'Orbitron', sans-serif;
  font-size: 0.9rem;
  margin-right: 5px;
  text-shadow: 0 0 10px rgba(0, 240, 255, 0.8), 0 0 20px rgba(0, 240, 255, 0.5);
  font-weight: 600;
  transition: all 0.3s;
}

.user-name:hover {
  text-shadow: 0 0 15px rgba(0, 240, 255, 1), 0 0 30px rgba(0, 240, 255, 0.7);
}

.dropdown-arrow {
  font-size: 0.7rem;
  color: rgba(255, 255, 255, 0.7);
  transition: transform 0.3s;
}

.dropdown-arrow.rotate {
  transform: rotate(180deg);
}

/* 用户菜单 */
.user-menu {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 8px;
  background: rgba(17, 23, 41, 0.95);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 8px;
  box-shadow: 0 8px 32px rgba(0, 240, 255, 0.2);
  min-width: 150px;
  z-index: 1000;
  animation: menuSlideDown 0.3s ease-out;
}

@keyframes menuSlideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  cursor: pointer;
  transition: all 0.3s;
  color: rgba(255, 255, 255, 0.9);
  font-size: 0.9rem;
}

.menu-item:hover {
  background: rgba(0, 240, 255, 0.1);
  color: #ffffff;
}

.menu-icon {
  font-size: 1.1rem;
}

/* 模态框样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  animation: fadeIn 0.3s;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-content {
  background: rgba(17, 23, 41, 0.95);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 12px;
  padding: 30px;
  min-width: 400px;
  box-shadow: 0 8px 32px rgba(0, 240, 255, 0.2);
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.modal-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.5rem;
  color: #ffffff;
  margin-bottom: 25px;
  text-align: center;
  text-shadow: 0 0 10px rgba(0, 240, 255, 0.5);
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  color: rgba(255, 255, 255, 0.8);
  font-size: 0.9rem;
  margin-bottom: 8px;
  font-family: 'Orbitron', sans-serif;
}

.form-input {
  width: 100%;
  padding: 12px 16px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 8px;
  color: white;
  font-size: 0.95rem;
  outline: none;
  transition: all 0.3s;
  box-sizing: border-box;
}

.form-input:focus {
  border-color: rgba(0, 240, 255, 0.6);
  box-shadow: 0 0 10px rgba(0, 240, 255, 0.3);
}

.form-input::placeholder {
  color: rgba(255, 255, 255, 0.4);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 25px;
}

.modal-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  font-family: 'Orbitron', sans-serif;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.cancel-btn {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.cancel-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
}

.confirm-btn {
  background: linear-gradient(90deg, #0088ff, #00b2ff);
  color: white;
  box-shadow: 0 0 10px rgba(0, 178, 255, 0.3);
}

.confirm-btn:hover {
  box-shadow: 0 0 20px rgba(0, 178, 255, 0.5);
  transform: translateY(-2px);
}

/* 赛博朋克风格标题 */
.header {
  padding: 70px 20px 50px;
  text-align: center;
  background-color: transparent;
  position: relative;
  z-index: 2;
}

.glitch-wrapper {
  position: relative;
  display: inline-block;
  margin-bottom: 20px;
}

.glitch-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 3.2rem;
  font-weight: 700;
  color: var(--cyber-light);
  text-shadow: 
    0 0 5px rgba(0, 240, 255, 0.7),
    0 0 10px rgba(0, 240, 255, 0.5),
    0 0 20px rgba(0, 240, 255, 0.3);
  letter-spacing: 2px;
  position: relative;
  animation: glitch 3s infinite;
}

.glitch-title::before,
.glitch-title::after {
  content: 'gy AI 超级智能体';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0.8;
}

.glitch-title::before {
  color: var(--neon-pink);
  z-index: -1;
  animation: glitch-anim 2s infinite;
}

.glitch-title::after {
  color: var(--neon-blue);
  z-index: -2;
  animation: glitch-anim-2 3s infinite;
}

.subtitle {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.2rem;
  color: rgba(255, 255, 255, 0.7);
  max-width: 600px;
  margin: 0 auto 20px;
  letter-spacing: 3px;
  text-transform: uppercase;
}

.cyber-line {
  height: 2px;
  width: 80%;
  max-width: 600px;
  margin: 0 auto;
  background: linear-gradient(90deg, transparent, var(--neon-blue), transparent);
  position: relative;
}

.cyber-line::before,
.cyber-line::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 10px;
  height: 10px;
  background-color: var(--neon-blue);
  border-radius: 50%;
  transform: translateY(-50%);
  box-shadow: 0 0 10px 2px var(--neon-blue);
}

.cyber-line::before {
  left: 20%;
}

.cyber-line::after {
  right: 20%;
}

.apps-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 50px;
  max-width: 1200px;
  margin: 60px auto;
  padding: 0 20px;
  flex: 1;
  position: relative;
  z-index: 2;
}

.app-card {
  width: 340px;
  background-color: rgba(17, 23, 41, 0.7);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  box-shadow: 
    0 8px 32px rgba(0, 240, 255, 0.2),
    inset 0 0 0 1px rgba(255, 255, 255, 0.1);
  padding: 30px;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  display: flex;
  flex-direction: column;
  align-items: center;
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
    rgba(var(--neon-blue-rgb), 0.1) 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.5s;
  pointer-events: none;
}

.app-card:hover {
  transform: translateY(-15px) scale(1.03);
  box-shadow: 
    0 15px 50px rgba(0, 240, 255, 0.3),
    inset 0 0 0 1px rgba(0, 240, 255, 0.5);
}

.app-card:hover .card-glow {
  opacity: 1;
}

.app-icon {
  font-size: 4rem;
  margin-bottom: 25px;
  width: 90px;
  height: 90px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  position: relative;
  z-index: 1;
}

.love-icon {
  background: linear-gradient(135deg, #ff007a, #ff5722);
  box-shadow: 0 0 20px rgba(255, 0, 122, 0.5);
}

.health-icon {
  background: linear-gradient(135deg, #00c853, #69f0ae);
  box-shadow: 0 0 20px rgba(0, 200, 83, 0.5);
}

.robot-icon {
  background: linear-gradient(135deg, #00b2ff, #4f56ff);
  box-shadow: 0 0 20px rgba(0, 178, 255, 0.5);
}

.app-info {
  text-align: center;
  margin-bottom: 30px;
  width: 100%;
}

.app-title {
  font-family: 'Orbitron', sans-serif;
  font-size: 1.6rem;
  font-weight: bold;
  color: white;
  margin-bottom: 12px;
  text-shadow: 0 0 10px rgba(0, 240, 255, 0.5);
}

.app-desc {
  font-size: 1rem;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.6;
}

.app-button {
  background: linear-gradient(90deg, #0088ff, #00b2ff);
  color: white;
  padding: 12px 28px;
  border-radius: 30px;
  font-weight: 500;
  transition: all 0.3s;
  margin-top: auto;
  display: flex;
  align-items: center;
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(0, 240, 255, 0.3);
}

.app-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.7s;
}

.app-button:hover {
  box-shadow: 0 0 15px rgba(0, 178, 255, 0.7);
  transform: scale(1.05);
}

.app-button:hover::before {
  left: 100%;
}

.btn-text {
  margin-right: 8px;
  letter-spacing: 1px;
}

.btn-icon {
  font-size: 1.2rem;
  transition: transform 0.3s;
}

.app-button:hover .btn-icon {
  transform: translateX(4px);
}

/* 背景圆圈动画 */
.cyber-circles {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  z-index: 1;
}

.circle {
  position: absolute;
  border-radius: 50%;
  opacity: 0.15;
}

.circle-1 {
  width: 300px;
  height: 300px;
  top: -100px;
  right: -100px;
  background: linear-gradient(135deg, var(--neon-blue), var(--neon-purple));
  animation: float 15s infinite alternate;
}

.circle-2 {
  width: 500px;
  height: 500px;
  bottom: -200px;
  left: -200px;
  background: linear-gradient(135deg, var(--neon-purple), var(--neon-pink));
  animation: float 20s infinite alternate-reverse;
}

.circle-3 {
  width: 200px;
  height: 200px;
  top: 40%;
  right: 15%;
  background: linear-gradient(135deg, var(--neon-pink), var(--neon-blue));
  animation: float 12s infinite alternate;
}

/* 动画效果 */
@keyframes float {
  0% {
    transform: translate(0, 0) rotate(0deg);
  }
  100% {
    transform: translate(50px, 50px) rotate(10deg);
  }
}

@keyframes glitch {
  0% {
    text-shadow: 
      0 0 5px rgba(0, 240, 255, 0.7),
      0 0 10px rgba(0, 240, 255, 0.5);
  }
  50% {
    text-shadow: 
      0 0 5px rgba(0, 240, 255, 0.7),
      0 0 10px rgba(0, 240, 255, 0.5),
      0 0 20px rgba(0, 240, 255, 0.3);
  }
  100% {
    text-shadow: 
      0 0 5px rgba(0, 240, 255, 0.7),
      0 0 10px rgba(0, 240, 255, 0.5);
  }
}

@keyframes glitch-anim {
  0%, 100% {
    transform: translate(0);
  }
  20% {
    transform: translate(-5px, 5px);
  }
  40% {
    transform: translate(-5px, -5px);
  }
  60% {
    transform: translate(5px, 5px);
  }
  80% {
    transform: translate(5px, -5px);
  }
}

@keyframes glitch-anim-2 {
  0%, 100% {
    transform: translate(0);
  }
  20% {
    transform: translate(3px, -3px);
  }
  40% {
    transform: translate(3px, 3px);
  }
  60% {
    transform: translate(-3px, -3px);
  }
  80% {
    transform: translate(-3px, 3px);
  }
}

/* 响应式设计 */
@media (max-width: 480px) {
  /* 小屏手机 */
  .header {
    padding: 40px 15px 30px;
  }
  
  .glitch-title {
    font-size: 1.8rem;
  }
  
  .subtitle {
    font-size: 0.85rem;
    letter-spacing: 1px;
  }
  
  .apps-container {
    gap: 20px;
    margin: 20px auto;
    padding: 0 15px;
  }
  
  .app-card {
    width: 100%;
    padding: 20px;
  }
  
  .app-icon {
    font-size: 3rem;
    margin-bottom: 15px;
    width: 70px;
    height: 70px;
  }
  
  .app-title {
    font-size: 1.3rem;
  }
  
  .app-desc {
    font-size: 0.85rem;
  }
  
  .auth-button-container {
    top: 10px;
    right: 10px;
  }
  
  .login-btn {
    padding: 8px 16px;
    font-size: 0.8rem;
  }
  
  .circle-1, .circle-2, .circle-3 {
    opacity: 0.1;
  }
}

@media (min-width: 481px) and (max-width: 768px) {
  /* 平板 */
  .header {
    padding: 50px 20px 40px;
  }
  
  .glitch-title {
    font-size: 2.2rem;
  }
  
  .subtitle {
    font-size: 0.95rem;
  }
  
  .apps-container {
    gap: 30px;
    margin: 30px auto;
    padding: 0 20px;
  }
  
  .app-card {
    width: 100%;
    max-width: 400px;
    padding: 25px;
  }
  
  .app-icon {
    font-size: 3.5rem;
    width: 80px;
    height: 80px;
  }
}

@media (min-width: 769px) and (max-width: 1024px) {
  /* 小屏桌面 */
  .glitch-title {
    font-size: 2.8rem;
  }
  
  .apps-container {
    gap: 40px;
    margin: 40px auto;
  }
  
  .app-card {
    width: 320px;
    padding: 28px;
  }
}

@media (min-width: 1025px) and (max-width: 1366px) {
  /* 中屏桌面 */
  .apps-container {
    max-width: 1000px;
  }
}

@media (min-width: 1367px) and (max-width: 1920px) {
  /* 大屏桌面 */
  .apps-container {
    max-width: 1200px;
  }
}

@media (min-width: 1921px) {
  /* 超大屏 */
  .apps-container {
    max-width: 1600px;
  }
  
  .glitch-title {
    font-size: 3.5rem;
  }
}

@media (max-height: 500px) and (orientation: landscape) {
  /* 横屏模式 */
  .home-container {
    overflow-y: auto;
  }
  
  .header {
    padding: 30px 20px 20px;
  }
  
  .apps-container {
    margin: 20px auto;
    flex-direction: row;
  }
}
</style>
