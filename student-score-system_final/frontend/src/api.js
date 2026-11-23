// ============================================================
// 统一的后端请求封装
// ------------------------------------------------------------
// 后端在开发模式跑在 8000，打包后由 FastAPI 自己托管（同源），
// 所以这里按环境切换基地址，页面里就不用到处写 127.0.0.1:8000。
//
// 每个请求自动带 Authorization；401 统一清登录态并回登录页。
// ============================================================

export const API_BASE = import.meta.env.DEV
  ? 'http://127.0.0.1:8000'
  : ''

const TOKEN_KEY = 'score.token'
const USER_KEY = 'score.user'


export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}


function clearSessionAndRedirect() {

  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)

  if (!window.location.pathname.startsWith('/login')) {
    window.location.replace('/login')
  }

}


/**
 * 发一个 JSON 请求。
 *
 * @param {string} path  形如 /api/admin/users
 * @param {object} options  method / body / params / silent
 * @returns {Promise<any>} 解析后的 JSON
 */
export async function request(path, options = {}) {

  const {
    method = 'GET',
    body,
    params,
    silent = false
  } = options

  let url = API_BASE + path

  // 拼查询串，空值不带上（否则后端会把空字符串当成筛选条件）
  if (params) {

    const search = new URLSearchParams()

    Object.entries(params).forEach(([key, value]) => {

      if (value !== '' && value !== null && value !== undefined) {
        search.append(key, value)
      }

    })

    const query = search.toString()

    if (query) url += `?${query}`

  }

  const headers = {}

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  const token = getToken()

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const response = await fetch(url, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body)
  })

  if (response.status === 401 && !silent) {

    clearSessionAndRedirect()

    throw new Error('登录状态已失效')

  }

  let data = null

  try {
    data = await response.json()
  } catch (error) {
    data = null
  }

  if (!response.ok) {

    const message = data?.message || `请求失败（${response.status}）`

    const error = new Error(message)

    error.status = response.status

    error.data = data

    throw error

  }

  return data

}


export const api = {

  get: (path, params, options = {}) =>
    request(path, { ...options, params }),

  post: (path, body, options = {}) =>
    request(path, { ...options, method: 'POST', body: body ?? {} }),

  put: (path, body, options = {}) =>
    request(path, { ...options, method: 'PUT', body: body ?? {} }),

  delete: (path, params, options = {}) =>
    request(path, { ...options, method: 'DELETE', params })

}
