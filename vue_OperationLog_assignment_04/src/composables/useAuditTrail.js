import { ElMessage } from 'element-plus'

import { FIXED_CLIENT_IP, OPERATION_TYPES } from '@/constants/audit'
import { appendLog } from '@/services/auditLogService'
import { useAuthStore } from '@/stores/auth'

/**
 * 统一日志埋点入口。
 * 只由业务成功回调调用；操作人信息强制从 Pinia 的登录态读取。
 */
export function useAuditTrail() {
  const authStore = useAuthStore()

  async function recordLog(type, payload) {
    const user = authStore.currentUser

    if (!user?.account) {
      ElMessage.warning('未读取到当前登录用户，操作日志未记录')
      return null
    }

    try {
      return await appendLog({
        type,
        description: payload.description,
        objectId: payload.objectId,
        objectName: payload.objectName,
        source:
          payload.source ??
          (type === OPERATION_TYPES.LOGIN ? 'AUTH' : 'USER_MANAGEMENT'),
        operatorAccount: user.account,
        operatorName: user.name,
        clientIp: authStore.clientIp || FIXED_CLIENT_IP,
      })
    } catch (error) {
      console.error('[audit] 日志写入失败', error)
      ElMessage.warning('操作已完成，但操作日志写入失败')
      return null
    }
  }

  return { recordLog }
}
