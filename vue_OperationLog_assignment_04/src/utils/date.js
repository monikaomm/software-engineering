const pad = (value) => String(value).padStart(2, '0')

export function toDate(value = new Date()) {
  let normalized = value
  if (typeof value === 'string') {
    if (/^\d{4}-\d{2}-\d{2}$/.test(value)) normalized = `${value}T00:00:00`
    else if (value.includes(' ')) normalized = value.replace(' ', 'T')
  }

  const date = normalized instanceof Date ? normalized : new Date(normalized)
  return Number.isNaN(date.getTime()) ? null : date
}

export function formatDate(value = new Date()) {
  const date = toDate(value)
  if (!date) return '—'
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

export function formatTime(value = new Date()) {
  const date = toDate(value)
  if (!date) return '—'
  return `${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
}

export function formatDateTime(value = new Date()) {
  const date = toDate(value)
  if (!date) return '—'
  return `${formatDate(date)} ${formatTime(date)}`
}

export function formatChineseDate(value = new Date()) {
  const date = toDate(value)
  if (!date) return '—'
  const weekdays = ['日', '一', '二', '三', '四', '五', '六']
  return `${date.getFullYear()}.${pad(date.getMonth() + 1)}.${pad(date.getDate())} / 周${
    weekdays[date.getDay()]
  }`
}

export function formatRelativeTime(value = new Date()) {
  const date = toDate(value)
  if (!date) return '—'
  const diff = Date.now() - date.getTime()
  if (diff < 0) return formatDateTime(date)
  if (diff < 60 * 1000) return '刚刚'
  if (diff < 60 * 60 * 1000) return `${Math.floor(diff / (60 * 1000))} 分钟前`
  if (diff < 24 * 60 * 60 * 1000) return `${Math.floor(diff / (60 * 60 * 1000))} 小时前`
  if (diff < 7 * 24 * 60 * 60 * 1000) return `${Math.floor(diff / (24 * 60 * 60 * 1000))} 天前`
  return formatDate(date)
}

export function isToday(value) {
  const date = toDate(value)
  if (!date) return false
  const now = new Date()
  return (
    date.getFullYear() === now.getFullYear() &&
    date.getMonth() === now.getMonth() &&
    date.getDate() === now.getDate()
  )
}

/**
 * 日期选择器返回的是 YYYY-MM-DD 字符串。
 * 起始日从 00:00:00 开始，结束日到 23:59:59.999，保证起止当天都被包含。
 */
export function dateRangeToBounds(range) {
  if (!Array.isArray(range) || range.length !== 2) {
    return { start: null, end: null }
  }

  const [startDate, endDate] = range
  const start = /^\d{4}-\d{2}-\d{2}$/.test(startDate)
    ? new Date(`${startDate}T00:00:00`).getTime()
    : null
  const end = /^\d{4}-\d{2}-\d{2}$/.test(endDate)
    ? new Date(`${endDate}T23:59:59.999`).getTime()
    : null

  return { start, end }
}
