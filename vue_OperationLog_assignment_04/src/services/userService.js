import { createSeedUsers } from '@/mock/seedData'
import { delay } from '@/utils/delay'
import { formatDateTime } from '@/utils/date'
import { readStorage, STORAGE_KEYS, writeStorage } from '@/utils/storage'

const EDITABLE_FIELDS = ['name', 'account', 'phone', 'email', 'department', 'role', 'status']

function readUsers() {
  const saved = readStorage(STORAGE_KEYS.USERS, null)
  if (Array.isArray(saved)) return saved

  const seeded = createSeedUsers()
  writeStorage(STORAGE_KEYS.USERS, seeded)
  return seeded
}

function persistUsers(users) {
  writeStorage(STORAGE_KEYS.USERS, users)
  return users
}

function createUserId(users) {
  const maxId = users.reduce((max, user) => {
    const numeric = Number(String(user.id).replace(/\D/g, ''))
    return Number.isFinite(numeric) ? Math.max(max, numeric) : max
  }, 1000)

  return `U-${maxId + 1}`
}

function assertUniqueAccount(users, account, ignoredId = null) {
  const normalized = String(account).trim().toLowerCase()
  const exists = users.some(
    (user) => user.id !== ignoredId && user.account.toLowerCase() === normalized,
  )

  if (exists) throw new Error('该登录账号已存在，请更换账号')
}

export async function listUsers({ keyword = '' } = {}) {
  await delay(320)
  const users = readUsers()
  const needle = String(keyword).trim().toLowerCase()

  return users
    .filter((user) => {
      if (!needle) return true
      return [user.name, user.account, user.phone, user.email].some((value) =>
        String(value ?? '')
          .toLowerCase()
          .includes(needle),
      )
    })
    .slice()
    .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)))
}

export async function createUser(payload) {
  await delay(420)
  const users = readUsers()
  const name = String(payload.name ?? '').trim()
  const account = String(payload.account ?? '').trim()

  if (!name || !account) throw new Error('姓名和登录账号不能为空')
  assertUniqueAccount(users, account)

  const now = new Date()
  const user = {
    id: createUserId(users),
    name,
    account,
    phone: String(payload.phone ?? '').trim(),
    email: String(payload.email ?? '').trim(),
    department: String(payload.department ?? '').trim(),
    role: String(payload.role ?? '').trim(),
    status: payload.status === 'disabled' ? 'disabled' : 'active',
    createdAt: formatDateTime(now),
    lastLoginAt: null,
    updatedAt: formatDateTime(now),
  }

  users.unshift(user)
  persistUsers(users)
  return { ...user }
}

export async function updateUser(id, payload) {
  await delay(420)
  const users = readUsers()
  const index = users.findIndex((user) => user.id === id)

  if (index === -1) throw new Error('用户不存在或已被移除')

  const current = users[index]
  const next = { ...current }

  if (payload.account && payload.account !== current.account) {
    assertUniqueAccount(users, payload.account, id)
  }

  EDITABLE_FIELDS.forEach((field) => {
    if (payload[field] !== undefined) {
      next[field] = String(payload[field]).trim()
    }
  })

  next.status = payload.status === 'disabled' ? 'disabled' : 'active'
  next.updatedAt = formatDateTime()
  users[index] = next
  persistUsers(users)
  return { ...next }
}

export async function deleteUser(id) {
  await delay(420)
  const users = readUsers()
  const index = users.findIndex((user) => user.id === id)

  if (index === -1) throw new Error('用户不存在或已被移除')

  const [removed] = users.splice(index, 1)
  persistUsers(users)
  return { ...removed }
}
