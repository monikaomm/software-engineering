import './assets/main.css'
// mock 必须在最前面引入：它拦截的是 XMLHttpRequest，
// 要赶在页面发出第一个请求之前装上。
import './mock'

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')
