export const STORAGE_KEYS = Object.freeze({
  AUTH: 'se04:auth',
  USERS: 'se04:users',
  AUDIT_LOGS: 'se04:audit-logs',
})

export function readStorage(key, fallback = null) {
  try {
    const raw = localStorage.getItem(key)
    if (raw === null) return fallback
    return JSON.parse(raw)
  } catch (error) {
    console.warn(`[storage] 读取 ${key} 失败`, error)
    return fallback
  }
}

export function writeStorage(key, value) {
  localStorage.setItem(key, JSON.stringify(value))
  return value
}

export function removeStorage(key) {
  try {
    localStorage.removeItem(key)
  } catch (error) {
    console.warn(`[storage] 移除 ${key} 失败`, error)
  }
}
