import { request } from './request'

// ========================
// 用户相关接口
// ========================

// 用户列表：GET /api/user/list?username=&page=&pageSize=
// 三个参数都交给 mock 处理（查询和分页都在"后端"做，前端只管传参）
export function fetchUserList({ username = '', page = 1, pageSize = 5 } = {}) {

  const query = new URLSearchParams({
    username,
    page: String(page),
    pageSize: String(pageSize)
  })

  return request({
    url: `/api/user/list?${query.toString()}`
  })
}

// 删除用户：POST /api/user/delete
export function deleteUser(id) {

  return request({
    url: '/api/user/delete',
    method: 'POST',
    data: { id }
  })
}
