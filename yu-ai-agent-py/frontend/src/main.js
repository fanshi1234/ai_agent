import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createHead } from '@vueuse/head'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './style.css'

const app = createApp(App)
const head = createHead()

app.use(router)
app.use(head)
app.use(ElementPlus)
app.mount('#app')
