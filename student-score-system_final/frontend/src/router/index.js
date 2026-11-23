import Ranking from '../views/Ranking.vue'
import Subjects from '../views/Subjects.vue'
import Classes from '../views/Classes.vue'
import { createRouter, createWebHistory } from 'vue-router'

import { cancelPendingRequests } from '../http.js'

import Home from '../views/Home.vue'
import Students from '../views/Students.vue'
import Scores from '../views/Scores.vue'
import BatchScores from '../views/BatchScores.vue'
import Warnings from '../views/Warnings.vue'
import StudentDashboard from '../views/StudentDashboard.vue'
import Help from '../views/Help.vue'

import LoginView from '../views/LoginView.vue'
import AdminHome from '../views/admin/AdminHome.vue'
import UsersView from '../views/admin/UsersView.vue'
import LogsView from '../views/admin/LogsView.vue'

import { useAuthStore } from '../stores/auth.js'

const routes = [
  {
    path: '/login',
    component: LoginView,
    meta: { public: true, title: '登录' }
  },
  {
    path: '/',
    component: Home,
    meta: { title: '数据分析' }
  },
  {
    path: '/students',
    component: Students,
    meta: { title: '学生管理' }
  },
  {
    path: '/classes',
    component: Classes,
    meta: { title: '班级管理' }
  },
  {
    path: '/subjects',
    component: Subjects,
    meta: { title: '科目管理' }
  },
  {
    path: '/scores',
    component: Scores,
    meta: { title: '成绩管理' }
  },
  {
    path: '/ranking',
    component: Ranking,
    meta: { title: '成绩排名' }
  },
  {
    path: '/batch-scores',
    component: BatchScores,
    meta: { title: '批量录入' }
  },
  {
    path: '/warnings',
    component: Warnings,
    meta: { title: '成绩预警' }
  },
  {
    path: '/student-dashboard',
    component: StudentDashboard,
    meta: { title: '个人成绩' }
  },
  {
    path: '/help',
    component: Help,
    meta: { title: '使用方法' }
  },

  // ---------- 后台管理（仅管理员） ----------
  {
    path: '/admin',
    component: AdminHome,
    meta: { title: '后台管理', admin: true }
  },
  {
    path: '/admin/users',
    component: UsersView,
    meta: { title: '账号管理', admin: true }
  },
  {
    path: '/admin/logs',
    component: LogsView,
    meta: { title: '操作日志', admin: true }
  },

  // 没匹配上的路径回首页（避免刷新深链接时白屏）
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,

  // 切页回到顶部，详情页不会停在上一页的滚动位置
  scrollBehavior: () => ({ top: 0 })
})

// 开始切换路由时，把上一个页面还没回来的接口请求中止掉。
// 否则快速切页会积压一堆没人要的请求，占满浏览器的并发连接，
// 当前页面拿不到数据，看起来就像卡死了。
router.beforeEach((to) => {

  cancelPendingRequests()

  const auth = useAuthStore()

  // 登录页：已经登录的人不用再看
  if (to.meta.public) {

    if (to.path === '/login' && auth.isLoggedIn) {
      return '/'
    }

    return true
  }

  // 没登录：一律回登录页，并记住原本要去的地址
  if (!auth.isLoggedIn) {

    return {
      path: '/login',
      query: to.fullPath === '/' ? {} : { redirect: to.fullPath }
    }

  }

  // 登录了但不是管理员：后台页面不能进
  if (to.meta.admin && !auth.isAdmin) {
    return '/'
  }

  return true

})

export default router
