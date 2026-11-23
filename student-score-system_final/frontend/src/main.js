import { createApp } from 'vue'
import { createPinia } from 'pinia'

import './style.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)

// Pinia 要先于 router 安装：
// 路由守卫里会读登录状态（useAuthStore），那时 store 必须已经可用。
app.use(createPinia())
app.use(router)

app.mount('#app')
