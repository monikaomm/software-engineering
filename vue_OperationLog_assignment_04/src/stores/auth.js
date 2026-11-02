import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { FIXED_CLIENT_IP } from '@/constants/audit'
import { loginRequest } from '@/services/authService'
import { readStorage, removeStorage, STORAGE_KEYS, writeStorage } from '@/utils/storage'

export const useAuthStore = defineStore('auth', () => {
  const savedSession = readStorage(STORAGE_KEYS.AUTH, null)

  const currentUser = ref(savedSession?.user ?? null)
  const token = ref(savedSession?.token ?? '')
  const loginAt = ref(savedSession?.loginAt ?? '')
  const clientIp = ref(savedSession?.clientIp ?? FIXED_CLIENT_IP)

  const isAuthenticated = computed(() => Boolean(currentUser.value?.account && token.value))
  const displayName = computed(() => currentUser.value?.name || '未登录用户')
  const account = computed(() => currentUser.value?.account || '')
  const initials = computed(() => displayName.value.slice(0, 1))

  function persist() {
    try {
      writeStorage(STORAGE_KEYS.AUTH, {
        user: currentUser.value,
        token: token.value,
        loginAt: loginAt.value,
        clientIp: clientIp.value,
      })
    } catch (error) {
      // 存储不可用时仍保留内存中的登录态，不阻断业务流程。
      console.warn('[auth] 登录态持久化失败', error)
    }
  }

  async function login(accountValue, password) {
    const result = await loginRequest({ account: accountValue, password })
    currentUser.value = result.user
    token.value = result.token
    clientIp.value = result.clientIp
    loginAt.value = new Date().toISOString()
    persist()
    return result.user
  }

  function updateCurrentUser(patch) {
    if (!currentUser.value) return
    currentUser.value = { ...currentUser.value, ...patch }
    persist()
  }

  function logout() {
    currentUser.value = null
    token.value = ''
    loginAt.value = ''
    removeStorage(STORAGE_KEYS.AUTH)
  }

  return {
    currentUser,
    token,
    loginAt,
    clientIp,
    isAuthenticated,
    displayName,
    account,
    initials,
    login,
    updateCurrentUser,
    logout,
  }
})
