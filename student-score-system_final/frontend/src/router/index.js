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

const routes = [
  {
    path: '/',
    component: Home
  },
  {
    path: '/students',
    component: Students
  },
  {
    path: '/classes',
    component: Classes
  },
  {
    path: '/subjects',
    component: Subjects
  },
  {
    path: '/scores',
    component: Scores
  },
  {
    path: '/ranking',
    component: Ranking
  },
  {
    path: '/batch-scores',
    component: BatchScores
  },
  {
    path: '/warnings',
    component: Warnings
  },
  {
    path: '/student-dashboard',
    component: StudentDashboard
  },
  {
    path: '/help',
    component: Help
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 开始切换路由时，把上一个页面还没回来的接口请求中止掉。
// 否则快速切页会积压一堆没人要的请求，占满浏览器的并发连接，
// 当前页面拿不到数据，看起来就像卡死了。
router.beforeEach(() => {

  cancelPendingRequests()

})

export default router