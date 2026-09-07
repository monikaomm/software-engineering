import Mock from 'mockjs'

// 拦截 POST /api/login 请求，模拟后端验证逻辑
Mock.mock('/api/login', 'post', (options) => {
  const body = JSON.parse(options.body)
  const { username, password } = body

  // 模拟：只有 super_admin / 123456Ab. 是正确账号
  if (username === 'super_admin' && password === '123456Ab.') {
    return {
      code: 200,
      message: '登录成功',
      data: { username, token: 'mock-token-123456' }
    }
  } else {
    return {
      code: 401,
      message: '账号或密码错误'
    }
  }
})