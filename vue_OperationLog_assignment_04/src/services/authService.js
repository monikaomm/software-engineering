import { FIXED_CLIENT_IP } from '@/constants/audit'
import { delay } from '@/utils/delay'

export const DEMO_CREDENTIALS = Object.freeze({
  account: 'super_admin',
  password: '123456Ab.',
})

const DEMO_USER = Object.freeze({
  id: 'U-1001',
  name: '林砚',
  account: 'super_admin',
  role: '系统管理员',
  department: '平台运营部',
  clientIp: FIXED_CLIENT_IP,
})

export async function loginRequest({ account, password }) {
  await delay(520)

  const normalizedAccount = String(account ?? '').trim()

  if (normalizedAccount !== DEMO_CREDENTIALS.account || password !== DEMO_CREDENTIALS.password) {
    throw new Error('账号或密码错误，请使用页面上的演示账号')
  }

  return {
    user: { ...DEMO_USER },
    token: 'mock-token-operation-log-04',
    clientIp: FIXED_CLIENT_IP,
  }
}
