// ============================================================
// 登录状态（Pinia）
// ------------------------------------------------------------
// 第四次作业用的是 Pinia 管状态，这里沿用同一套思路：
// 令牌和当前用户放 store，同时写一份到 localStorage，
// 刷新页面不掉登录；退出登录两边一起清。
// ============================================================

import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

const TOKEN_KEY = 'score.token'
const USER_KEY = 'score.user'

function readUser() {

  try {
    return JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  } catch (error) {
    return null
  }

}

export const useAuthStore = defineStore('auth', () => {

  const token = ref(localStorage.getItem(TOKEN_KEY) || '')

  const user = ref(readUser())

  const isLoggedIn = computed(() => Boolean(token.value))

  const isAdmin = computed(() => user.value?.role === 'admin')

  const displayName = computed(
    () => user.value?.real_name || user.value?.username || ''
  )

  const roleLabel = computed(
    () => (user.value?.role === 'admin' ? '管理员' : '教师')
  )

  function setSession(nextToken, nextUser) {

    token.value = nextToken || ''

    user.value = nextUser || null

    if (token.value) {
      localStorage.setItem(TOKEN_KEY, token.value)
    } else {
      localStorage.removeItem(TOKEN_KEY)
    }

    if (user.value) {
      localStorage.setItem(USER_KEY, JSON.stringify(user.value))
    } else {
      localStorage.removeItem(USER_KEY)
    }

  }

  function clear() {

    token.value = ''
    user.value = null

    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)

  }

  return {
    token,
    user,
    isLoggedIn,
    isAdmin,
    displayName,
    roleLabel,
    setSession,
    clear
  }

})
