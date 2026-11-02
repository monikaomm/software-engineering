import { FIXED_CLIENT_IP, OPERATION_ALL, OPERATION_TYPES } from '@/constants/audit'
import { createSeedLogs } from '@/mock/seedData'
import { dateRangeToBounds, formatDateTime } from '@/utils/date'
import { delay } from '@/utils/delay'
import { readStorage, STORAGE_KEYS, writeStorage } from '@/utils/storage'

const VALID_TYPES = new Set(Object.values(OPERATION_TYPES))

function readLogs() {
  const saved = readStorage(STORAGE_KEYS.AUDIT_LOGS, null)
  if (Array.isArray(saved)) {
    return saved.slice().sort((a, b) => b.timestamp - a.timestamp)
  }

  const seeded = createSeedLogs()
  writeStorage(STORAGE_KEYS.AUDIT_LOGS, seeded)
  return seeded
}

function buildOverview(logs) {
  const now = new Date()
  const todayStart = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime()
  const byType = Object.values(OPERATION_TYPES).reduce((result, type) => {
    result[type] = logs.filter((log) => log.type === type).length
    return result
  }, {})

  return {
    total: logs.length,
    today: logs.filter((log) => log.timestamp >= todayStart).length,
    byType,
    lastLogAt: logs[0]?.timestamp ?? null,
  }
}

function createLogId(timestamp) {
  const random = Math.random().toString(36).slice(2, 6).toUpperCase()
  return `LOG-${timestamp}-${random}`
}

/**
 * 审计日志只提供 append / query 两类能力。
 * 文件里没有 updateLog、deleteLog，页面也不提供编辑、删除入口。
 */
export async function appendLog(input) {
  await delay(160)

  const type = String(input.type ?? '')
  if (!VALID_TYPES.has(type)) throw new Error('未知的操作类型')
  if (!input.operatorAccount) throw new Error('缺少操作人账号')
  if (!input.description) throw new Error('缺少操作描述')
  if (!input.objectId || !input.objectName) throw new Error('缺少操作对象信息')

  const now = new Date()
  const log = {
    id: createLogId(now.getTime()),
    operatorAccount: String(input.operatorAccount),
    operatorName: String(input.operatorName ?? ''),
    type,
    description: String(input.description).trim(),
    objectId: String(input.objectId),
    objectName: String(input.objectName),
    timestamp: now.getTime(),
    createdAt: formatDateTime(now),
    clientIp: input.clientIp || FIXED_CLIENT_IP,
    source: input.source || (type === OPERATION_TYPES.LOGIN ? 'AUTH' : 'USER_MANAGEMENT'),
  }

  const logs = readLogs()
  logs.unshift(log)
  writeStorage(STORAGE_KEYS.AUDIT_LOGS, logs)
  return log
}

export async function queryLogs({
  operator = '',
  type = OPERATION_ALL,
  startDate = null,
  endDate = null,
  page = 1,
  pageSize = 10,
} = {}) {
  await delay(380)
  const logs = readLogs()
  const overview = buildOverview(logs)
  const operatorNeedle = String(operator).trim().toLowerCase()
  const { start, end } = dateRangeToBounds([startDate, endDate])

  const filtered = logs.filter((log) => {
    if (operatorNeedle && !log.operatorAccount.toLowerCase().includes(operatorNeedle)) {
      return false
    }
    if (type && type !== OPERATION_ALL && log.type !== type) return false
    if (start !== null && log.timestamp < start) return false
    if (end !== null && log.timestamp > end) return false
    return true
  })

  const safePageSize = Math.min(100, Math.max(1, Number(pageSize) || 10))
  const safePage = Math.max(1, Number(page) || 1)
  const startIndex = (safePage - 1) * safePageSize

  return {
    list: filtered.slice(startIndex, startIndex + safePageSize).map((log) => ({ ...log })),
    total: filtered.length,
    overview,
  }
}
