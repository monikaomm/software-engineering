import Mock from 'mockjs'

// ========================
// Mock：GET /api/user/list
// ============================================================
// 数据放在模块级数组里：
//   * 页面内删除会立即生效（刷新列表就少一条）
//   * 刷新浏览器后恢复成初始的 12 条
//     —— 因为 mock 数据是随页面加载重新生成的。
// 如果要"删了就真没了"，把删除结果写进 localStorage 再读回来即可。
// ========================

const users = [
  { id: 1,  username: 'zhangsan',  phone: '13800138000', email: 'zhangsan@test.com',  status: 1, createTime: '2026-05-10' },
  { id: 2,  username: 'lisi',      phone: '13900139001', email: 'lisi@test.com',      status: 1, createTime: '2026-05-11' },
  { id: 3,  username: 'wangwu',    phone: '15000150002', email: 'wangwu@test.com',    status: 1, createTime: '2026-05-12' },
  { id: 4,  username: 'zhaoliu',   phone: '15100151003', email: 'zhaoliu@test.com',   status: 0, createTime: '2026-05-13' },
  { id: 5,  username: 'sunqi',     phone: '18600186004', email: 'sunqi@test.com',     status: 1, createTime: '2026-05-14' },
  { id: 6,  username: 'zhouba',    phone: '18700187005', email: 'zhouba@test.com',    status: 1, createTime: '2026-05-15' },
  { id: 7,  username: 'wujiu',     phone: '18800188006', email: 'wujiu@test.com',     status: 0, createTime: '2026-05-16' },
  { id: 8,  username: 'zhengshi',  phone: '13300133007', email: 'zhengshi@test.com',  status: 1, createTime: '2026-05-17' },
  { id: 9,  username: 'chenyi',    phone: '13500135008', email: 'chenyi@test.com',    status: 1, createTime: '2026-05-18' },
  { id: 10, username: 'liuer',     phone: '13600136009', email: 'liuer@test.com',     status: 1, createTime: '2026-05-19' },
  { id: 11, username: 'admin',     phone: '13700137010', email: 'admin@test.com',     status: 1, createTime: '2026-05-20' },
  { id: 12, username: 'test_user', phone: '18900189011', email: 'test@test.com',      status: 0, createTime: '2026-05-21' }
]

// 注意：mockjs 是拿「整个 URL（含查询串）」去匹配的，
// 所以带参数的接口必须用正则，否则 /api/user/list?page=1 匹配不上，
// 请求会真的发出去然后 404。
Mock.mock(/\/api\/user\/list(\?.*)?$/, 'get', (options) => {

  const query = options.url.split('?')[1] || ''
  const params = new URLSearchParams(query)

  const keyword = (params.get('username') || '').trim().toLowerCase()
  const page = Number(params.get('page')) || 1
  const pageSize = Number(params.get('pageSize')) || 5

  // 按用户名模糊筛选
  const filtered = keyword
    ? users.filter((user) => user.username.toLowerCase().includes(keyword))
    : users

  // 分页切片
  const start = (page - 1) * pageSize

  return {
    code: 200,
    message: '查询成功',
    data: {
      total: filtered.length,
      list: filtered.slice(start, start + pageSize)
    }
  }
})

// ========================
// Mock：POST /api/user/delete
// ========================

Mock.mock('/api/user/delete', 'post', (options) => {

  const { id } = JSON.parse(options.body)

  const index = users.findIndex((user) => user.id === Number(id))

  if (index === -1) {
    return {
      code: 404,
      message: '用户不存在'
    }
  }

  users.splice(index, 1)

  return {
    code: 200,
    message: '删除成功',
    data: { id: Number(id) }
  }
})
