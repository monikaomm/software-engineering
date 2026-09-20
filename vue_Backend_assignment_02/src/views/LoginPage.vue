<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'

// 第二次作业新增：登录成功后要存 token、并跳进后台，所以这里用上路由。
// 其余（验证码、表单校验、mock 登录请求）与第一次作业一致。
const route = useRoute()
const router = useRouter()

const isLoggedIn = ref(false)
const currentUser = ref('')

const username = ref('')
const password = ref('')
const captchaInput = ref('')
const canvasRef = ref(null)
const captchaCode = ref('')
const errorMsg = ref('')
const successMsg = ref('')
const loading = ref(false)

const CAPTCHA_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789'

function randomColor(min, max) {
  const r = Math.floor(Math.random() * (max - min) + min)
  const g = Math.floor(Math.random() * (max - min) + min)
  const b = Math.floor(Math.random() * (max - min) + min)
  return `rgb(${r}, ${g}, ${b})`
}

function generateCaptcha() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  const width = 120
  const height = 40
  canvas.width = width
  canvas.height = height

  // 背景
  ctx.fillStyle = '#f0f2f5'
  ctx.fillRect(0, 0, width, height)

  // 干扰线
  for (let i = 0; i < 4; i++) {
    ctx.strokeStyle = randomColor(150, 230)
    ctx.beginPath()
    ctx.moveTo(Math.random() * width, Math.random() * height)
    ctx.lineTo(Math.random() * width, Math.random() * height)
    ctx.stroke()
  }

  // 干扰点
  for (let i = 0; i < 40; i++) {
    ctx.fillStyle = randomColor(150, 230)
    ctx.beginPath()
    ctx.arc(Math.random() * width, Math.random() * height, 1, 0, Math.PI * 2)
    ctx.fill()
  }

  // 绘制 4 位验证码字符
  let code = ''
  for (let i = 0; i < 4; i++) {
    const char = CAPTCHA_CHARS[Math.floor(Math.random() * CAPTCHA_CHARS.length)]
    code += char
    const x = 16 + i * 26
    const y = height / 2 + (Math.random() * 10 - 5)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate((Math.random() - 0.5) * 0.6)
    ctx.font = `${Math.floor(Math.random() * 8) + 22}px bold Arial`
    ctx.fillStyle = randomColor(50, 150)
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(char, 0, 0)
    ctx.restore()
  }

  captchaCode.value = code
  captchaInput.value = ''
}

function mockLoginApi(username, password) {
  return new Promise((resolve, reject) => {
    // 模拟网络延迟，让"登录中..."状态可见
    setTimeout(() => {
      const xhr = new XMLHttpRequest()
      xhr.open('POST', '/api/login')
      xhr.setRequestHeader('Content-Type', 'application/json;charset=UTF-8')
      xhr.onreadystatechange = () => {
        if (xhr.readyState !== 4) return
        try {
          resolve(JSON.parse(xhr.responseText))
        } catch (e) {
          reject(new Error('响应解析失败'))
        }
      }
      xhr.onerror = () => reject(new Error('网络请求出错'))
      xhr.send(JSON.stringify({ username, password }))
    }, 500)
  })
}

async function handleLogin() {
  errorMsg.value = ''
  successMsg.value = ''

  if (!username.value) {
    errorMsg.value = '请输入账号'
    return
  }

  if (!password.value) {
    errorMsg.value = '请输入密码'
    return
  }

  if (!captchaInput.value.trim()) {
    errorMsg.value = '请输入验证码'
    generateCaptcha()
    return
  }

  if (captchaInput.value.trim().toLowerCase() !== captchaCode.value.toLowerCase()) {
    errorMsg.value = '验证码错误'
    generateCaptcha()
    return
  }

  loading.value = true
  try {
    const result = await mockLoginApi(username.value, password.value)

    if (result.code === 200) {
      successMsg.value = result.message
      currentUser.value = result.data.username
      // 第二次作业新增：把 mock 返回的 token 存到 localStorage，
      // 路由守卫就是靠它判断"有没有登录"。
      localStorage.setItem('token', result.data.token)
      localStorage.setItem('username', result.data.username)
      // 延迟一小会儿再跳转，让用户看到"登录成功"的提示。
      // 如果是被守卫从后台拦过来的，query 里带着 redirect，登录后回到那一页。
      setTimeout(() => {
        router.push(route.query.redirect || '/admin/user')
      }, 500)
    } else {
      errorMsg.value = result.message
      generateCaptcha()
    }
  } catch (e) {
    errorMsg.value = '请求出错，请重试'
  } finally {
    loading.value = false
  }
}

function handleLogout() {
  isLoggedIn.value = false
  username.value = ''
  password.value = ''
  captchaInput.value = ''
  errorMsg.value = ''
  successMsg.value = ''
  nextTick(() => generateCaptcha())
}

onMounted(() => {
  generateCaptcha()
})
</script>

<template>
  <!-- 登录成功后显示的主页 -->
  <div v-if="isLoggedIn" class="dashboard">
    <header class="dashboard-header">
      <div class="header-left">
        <svg class="brand-icon-sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
          <rect x="5" y="11" width="14" height="9" rx="2"/>
          <path d="M8 11V7a4 4 0 0 1 8 0v4"/>
        </svg>
        <span>我的系统</span>
      </div>
      <div class="header-right">
        <span class="hello-text">你好，{{ currentUser }}</span>
        <button class="logout-btn" @click="handleLogout">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <path d="M16 17l5-5-5-5"/>
            <path d="M21 12H9"/>
          </svg>
          退出登录
        </button>
      </div>
    </header>

    <main class="dashboard-main">
      <div class="welcome-card">
        <h1>欢迎回来，{{ currentUser }}</h1>
        <p>你已成功登录系统</p>
      </div>

      <div class="info-grid">
        <div class="info-card">
          <div class="info-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="5" width="18" height="16" rx="2"/>
              <path d="M16 3v4M8 3v4M3 10h18"/>
            </svg>
          </div>
          <div class="info-title">登录时间</div>
          <div class="info-value">{{ new Date().toLocaleString() }}</div>
        </div>
        <div class="info-card">
          <div class="info-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="8.5" cy="14" r="4"/>
              <path d="M11.5 11l7.5-7.5M16.5 4.5l2 2M13.5 7.5l2 2"/>
            </svg>
          </div>
          <div class="info-title">登录方式</div>
          <div class="info-value">账号密码登录</div>
        </div>
        <div class="info-card">
          <div class="info-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="9"/>
              <path d="M8.5 12.5l2.3 2.3L16 9.3"/>
            </svg>
          </div>
          <div class="info-title">账号状态</div>
          <div class="info-value">正常</div>
        </div>
      </div>
    </main>
  </div>

  <!-- 登录页 -->
  <div v-else class="login-page">
    <div class="login-panel">
      <div class="brand-side">
        <div class="brand-content">
          <div class="brand-mark">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <rect x="5" y="11" width="14" height="9" rx="2"/>
              <path d="M8 11V7a4 4 0 0 1 8 0v4"/>
            </svg>
          </div>
          <h1>欢迎回来</h1>
          <p>登录以继续访问你的账户，管理你的数据与内容</p>
          <ul class="feature-list">
            <li>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="9"/>
                <path d="M8.5 12.5l2.3 2.3L16 9.3"/>
              </svg>
              <span>安全的身份验证</span>
            </li>
            <li>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="9"/>
                <path d="M8.5 12.5l2.3 2.3L16 9.3"/>
              </svg>
              <span>Canvas 图形验证码防机器人</span>
            </li>
            <li>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="9"/>
                <path d="M8.5 12.5l2.3 2.3L16 9.3"/>
              </svg>
              <span>模拟接口演示登录流程</span>
            </li>
          </ul>
        </div>
      </div>

      <div class="form-side">
        <div class="form-wrapper">
          <h2>账号登录</h2>
          <p class="subtitle">请输入你的账号信息</p>

          <div class="form-item">
            <label>账号</label>
            <input v-model="username" type="text" placeholder="请输入账号" />
          </div>

          <div class="form-item">
            <label>密码</label>
            <input v-model="password" type="password" placeholder="请输入密码" @keyup.enter="handleLogin" />
          </div>

          <div class="form-item">
            <label>验证码</label>
            <div class="captcha-row">
              <canvas
                ref="canvasRef"
                class="captcha-canvas"
                title="点击刷新验证码"
                @click="generateCaptcha"
              ></canvas>
              <input
                v-model="captchaInput"
                type="text"
                placeholder="请输入验证码"
                class="captcha-input"
                @keyup.enter="handleLogin"
              />
            </div>
          </div>

          <button class="submit-btn" :disabled="loading" @click="handleLogin">
            <span v-if="loading" class="btn-spinner" aria-hidden="true"></span>
            <span>{{ loading ? '登录中…' : '登录' }}</span>
          </button>

          <p v-if="errorMsg" class="msg msg-error">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="9"/>
              <path d="M12 7.5v5.5M12 16v.01"/>
            </svg>
            {{ errorMsg }}
          </p>
          <p v-if="successMsg" class="msg msg-success">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="9"/>
              <path d="M8.5 12.5l2.3 2.3L16 9.3"/>
            </svg>
            {{ successMsg }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
* {
  box-sizing: border-box;
}

/* ===== 登录页样式 ===== */
.login-page {
  --ink: #171b24;
  --ink-soft: #2b3244;
  --accent: #bd8a45;
  --accent-dark: #a3763a;
  --accent-soft: #f6ecd9;
  --bg: #eef0f3;
  --surface: #ffffff;
  --border: #e3e5ea;
  --text: #1f2430;
  --text-muted: #767c8a;
  --danger: #c0392b;
  --danger-soft: #fbeaea;
  --success: #227a52;
  --success-soft: #e7f5ee;

  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  color: var(--text);
  padding: 2rem;
}

.login-panel {
  display: flex;
  width: 100%;
  max-width: 980px;
  min-height: 580px;
  background: var(--surface);
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 24px 60px -24px rgba(23, 27, 36, 0.35);
  animation: panelIn 0.5s cubic-bezier(0.16, 1, 0.3, 1) both;
}

@media (prefers-reduced-motion: reduce) {
  .login-panel {
    animation: none;
  }
}

@keyframes panelIn {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.985);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.brand-side {
  flex: 1;
  background: linear-gradient(160deg, var(--ink) 0%, var(--ink-soft) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 3rem;
  color: #f4f1ea;
  position: relative;
}

.brand-content {
  max-width: 340px;
}

.brand-mark {
  width: 46px;
  height: 46px;
  border-radius: 12px;
  background: rgba(189, 138, 69, 0.16);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1.75rem;
}

.brand-mark svg {
  width: 22px;
  height: 22px;
}

.brand-content h1 {
  font-size: 1.9rem;
  font-weight: 700;
  letter-spacing: -0.01em;
  margin: 0 0 0.75rem;
}

.brand-content p {
  color: #c7cad3;
  line-height: 1.6;
  font-size: 0.92rem;
  margin-bottom: 2.25rem;
}

.feature-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.feature-list li {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  margin-bottom: 0.9rem;
  font-size: 0.88rem;
  color: #dfe1e8;
}

.feature-list li svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
  color: var(--accent);
}

.form-side {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 3rem;
}

.form-wrapper {
  width: 100%;
  max-width: 340px;
}

.form-wrapper h2 {
  margin: 0 0 0.35rem;
  color: var(--text);
  font-size: 1.4rem;
  font-weight: 700;
}

.subtitle {
  color: var(--text-muted);
  margin: 0 0 2rem;
  font-size: 0.87rem;
}

.form-item {
  margin-bottom: 1.2rem;
}

label {
  display: block;
  margin-bottom: 0.4rem;
  font-size: 0.83rem;
  color: var(--text-muted);
  font-weight: 500;
}

input {
  width: 100%;
  padding: 0.65rem 0.85rem;
  border: 1px solid var(--border);
  border-radius: 10px;
  font-size: 0.92rem;
  color: var(--text);
  background: var(--surface);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

input::placeholder {
  color: #a7abb6;
}

input:focus-visible {
  outline: none;
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(189, 138, 69, 0.18);
}

.captcha-row {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.captcha-canvas {
  flex-shrink: 0;
  height: 42px;
  border: 1px solid var(--border);
  border-radius: 10px;
  cursor: pointer;
  transition: border-color 0.15s ease;
}

.captcha-canvas:hover {
  border-color: var(--accent);
}

.captcha-input {
  flex: 1;
  min-width: 0;
}

.submit-btn {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  background: var(--ink);
  color: #f4f1ea;
  border: none;
  padding: 0.75rem;
  border-radius: 10px;
  font-size: 0.94rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 0.6rem;
  transition: background 0.15s ease, transform 0.05s ease;
}

.submit-btn:hover:not(:disabled) {
  background: var(--ink-soft);
}

.submit-btn:active:not(:disabled) {
  transform: scale(0.99);
}

.submit-btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px rgba(23, 27, 36, 0.25);
}

.submit-btn:disabled {
  background: #9aa0ac;
  cursor: not-allowed;
}

.btn-spinner {
  width: 15px;
  height: 15px;
  border: 2px solid rgba(244, 241, 234, 0.4);
  border-top-color: #f4f1ea;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.msg {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  font-size: 0.83rem;
  margin-top: 1rem;
  padding: 0.55rem 0.7rem;
  border-radius: 8px;
}

.msg svg {
  width: 15px;
  height: 15px;
  flex-shrink: 0;
}

.msg-error {
  color: var(--danger);
  background: var(--danger-soft);
}

.msg-success {
  color: var(--success);
  background: var(--success-soft);
}

@media (max-width: 768px) {
  .brand-side {
    display: none;
  }
}

/* ===== 登录后主页样式 ===== */
.dashboard {
  --ink: #171b24;
  --ink-soft: #2b3244;
  --accent: #bd8a45;
  --accent-soft: #f6ecd9;
  --bg: #eef0f3;
  --surface: #ffffff;
  --border: #e3e5ea;
  --text: #1f2430;
  --text-muted: #767c8a;

  min-height: 100vh;
  background: var(--bg);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  color: var(--text);
}

.dashboard-header {
  background: var(--surface);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--border);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--ink);
}

.brand-icon-sm {
  width: 20px;
  height: 20px;
  color: var(--accent);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 1.1rem;
}

.hello-text {
  font-size: 0.9rem;
  color: var(--text-muted);
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  background: transparent;
  border: 1px solid var(--border);
  padding: 0.45rem 0.9rem;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.85rem;
  color: var(--text-muted);
  transition: border-color 0.15s ease, color 0.15s ease;
}

.logout-btn svg {
  width: 15px;
  height: 15px;
}

.logout-btn:hover {
  border-color: var(--danger, #c0392b);
  color: #c0392b;
}

.dashboard-main {
  max-width: 1000px;
  margin: 0 auto;
  padding: 3rem 2rem;
}

.welcome-card {
  background: linear-gradient(160deg, var(--ink) 0%, var(--ink-soft) 100%);
  color: #f4f1ea;
  border-radius: 18px;
  padding: 2.75rem 3rem;
  margin-bottom: 2rem;
}

.welcome-card h1 {
  margin: 0 0 0.5rem;
  font-size: 1.55rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}

.welcome-card p {
  margin: 0;
  color: #c7cad3;
  font-size: 0.92rem;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.25rem;
}

.info-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.4rem;
  box-shadow: 0 8px 24px -18px rgba(23, 27, 36, 0.35);
}

.info-icon {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: var(--accent-soft);
  color: var(--accent-dark, #a3763a);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.85rem;
}

.info-icon svg {
  width: 17px;
  height: 17px;
}

.info-title {
  color: var(--text-muted);
  font-size: 0.8rem;
  margin-bottom: 0.3rem;
}

.info-value {
  color: var(--text);
  font-weight: 600;
  font-size: 0.95rem;
}

@media (max-width: 768px) {
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>