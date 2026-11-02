export const OPERATION_TYPES = Object.freeze({
  LOGIN: 'LOGIN',
  CREATE: 'CREATE',
  UPDATE: 'UPDATE',
  DELETE: 'DELETE',
})

export const OPERATION_ALL = 'ALL'

export const OPERATION_META = Object.freeze({
  LOGIN: {
    label: '登录',
    tone: 'login',
    hint: '身份进入',
    source: '登录模块',
  },
  CREATE: {
    label: '新增',
    tone: 'create',
    hint: '新建主体',
    source: '用户管理',
  },
  UPDATE: {
    label: '修改',
    tone: 'update',
    hint: '字段变更',
    source: '用户管理',
  },
  DELETE: {
    label: '删除',
    tone: 'delete',
    hint: '移除主体',
    source: '用户管理',
  },
})

export const OPERATION_OPTIONS = [
  { value: OPERATION_ALL, label: '全部' },
  { value: OPERATION_TYPES.LOGIN, label: '登录' },
  { value: OPERATION_TYPES.CREATE, label: '新增' },
  { value: OPERATION_TYPES.UPDATE, label: '修改' },
  { value: OPERATION_TYPES.DELETE, label: '删除' },
]

export const AUDIT_PAGE_SIZES = [10, 20, 50]

export const FIXED_CLIENT_IP = '10.24.8.16'

export const AUDIT_SOURCES = Object.freeze({
  AUTH: '登录模块',
  USER_MANAGEMENT: '用户管理',
})

export function getOperationMeta(type) {
  return (
    OPERATION_META[type] ?? {
      label: type || '未知',
      tone: 'default',
      hint: '未知操作',
      source: '系统',
    }
  )
}
