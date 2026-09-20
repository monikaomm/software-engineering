import { createRouter, createWebHistory } from 'vue-router'

import Layout from '@/layout/Layout.vue'
import LoginPage from '@/views/LoginPage.vue'
import UserList from '@/views/UserList.vue'

const routes = [
  // 根路径直接进后台（没登录的话会被下面的守卫送去登录页）
  {
    path: '/',
    redirect: '/admin'
  },

  // 登录页（沿用第一次作业的登录页）
  {
    path: '/login',
    name: 'login',
    component: LoginPage
  },

  // 后台布局容器：左侧菜单 + 右侧内容
  {
    path: '/admin',
    component: Layout,
    redirect: '/admin/user',
    children: [
      {
        path: 'user',
        name: 'admin-user',
        component: UserList,
        meta: { title: '用户管理' }
      }
    ]
  },

  // 其它乱七八糟的地址一律回后台
  {
    path: '/:pathMatch(.*)*',
    redirect: '/admin'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// ========================
// 路由守卫
// ------------------------------------------------------------
// 登录状态看 localStorage 里的 token（登录成功时由登录页写入）。
//   * 没登录访问 /admin/**  -> 跳登录页，并把原地址放进 query.redirect
//   * 已登录还想去 /login   -> 直接送进后台
// ========================
router.beforeEach((to) => {
  const token = localStorage.getItem('token')

  if (to.path.startsWith('/admin') && !token) {
    return {
      path: '/login',
      query: { redirect: to.fullPath }
    }
  }

  if (to.path === '/login' && token) {
    return { path: '/admin/user' }
  }

  return true
})

export default router
