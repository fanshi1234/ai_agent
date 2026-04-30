import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue'),
    meta: {
      title: '首页 - gyAI 超级智能体应用平台',
      description: 'gyAI 超级智能体应用平台提供 AI 恋爱大师、AI 健康大师和 AI 超级智能体服务，满足您的各种 AI 对话需求'
    }
  },
  {
    path: '/love-master',
    name: 'LoveMaster',
    component: () => import('../views/LoveMaster.vue'),
    meta: {
      title: 'AI 恋爱大师 - gyAI 超级智能体应用平台',
      description: 'AI 恋爱大师是 gyAI 超级智能体应用平台的专业情感顾问，帮你解答各种恋爱问题，提供情感建议'
    }
  },
  {
    path: '/health-master',
    name: 'HealthMaster',
    component: () => import('../views/HealthMaster.vue'),
    meta: {
      title: 'AI 健康大师 - gyAI 超级智能体应用平台',
      description: 'AI 健康大师是 gyAI 超级智能体应用平台的专业健康顾问，提供健康咨询、运动指导、饮食建议等服务'
    }
  },
  {
    path: '/auth',
    name: 'Auth',
    component: () => import('../views/Auth.vue'),
    meta: {
      title: '用户登录 - gyAI 超级智能体应用平台',
      description: '用户登录注册页面'
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局导航守卫，设置文档标题
router.beforeEach((to, from, next) => {
  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title
  }
  next()
})

export default router 