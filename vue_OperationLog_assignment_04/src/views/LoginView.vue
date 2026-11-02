<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Lock, Right, User } from '@element-plus/icons-vue'
import { useRoute, useRouter } from 'vue-router'

import { DEMO_CREDENTIALS } from '@/services/authService'
import { useAuditTrail } from '@/composables/useAuditTrail'
import { OPERATION_TYPES } from '@/constants/audit'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { recordLog } = useAuditTrail()

const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  account: '',
  password: '',
})

const rules = {
  account: [{ required: true, message: '请输入登录账号', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入登录密码', trigger: 'blur' },
    { min: 6, message: '密码至少 6 位', trigger: 'blur' },
  ],
}

function fillDemoAccount() {
  form.account = DEMO_CREDENTIALS.account
  form.password = DEMO_CREDENTIALS.password
  formRef.value?.clearValidate()
}

async function handleLogin() {
  if (loading.value) return

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  loading.value = true

  try {
    const user = await authStore.login(form.account, form.password)

    // 埋点 1/4：登录接口成功后再记录，失败登录不会产生日志。
    await recordLog(OPERATION_TYPES.LOGIN, {
      description: `账号 ${user.account} 登录审计工作台`,
      objectId: user.id,
      objectName: user.name,
      source: 'AUTH',
    })

    ElMessage.success('登录成功')
    const redirect =
      typeof route.query.redirect === 'string' &&
      route.query.redirect.startsWith('/') &&
      !route.query.redirect.startsWith('//')
        ? route.query.redirect
        : '/logs'
    await router.replace(redirect)
  } catch (error) {
    ElMessage.error(error?.message || '登录失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <section class="login-story" aria-label="审计工作台介绍">
      <div class="story-rules" aria-hidden="true">
        <span></span>
        <span></span>
        <span></span>
        <span></span>
      </div>
      <span class="story-ghost" aria-hidden="true">04</span>

      <header class="story-top">
        <div class="story-brand">
          <span class="story-mark">04</span>
          <div>
            <strong>OPERATION LEDGER</strong>
            <span>操作台账 · 内部审计</span>
          </div>
        </div>
        <span class="story-code">INTERNAL / 2026</span>
      </header>

      <div class="story-body">
        <p class="story-eyebrow"><span></span> AUDIT TRAIL / SYSTEM 04</p>
        <h1>每一次操作，<br /><em>都有迹可循。</em></h1>
        <p class="story-lead">
          登录、创建、修改与删除，都会在成功之后留下记录。<br />
          这份台账只允许新增和查看，不允许编辑与删除。
        </p>

        <div class="story-facts">
          <div>
            <span>01</span>
            <p>成功才记录<small>失败操作不会产生无效日志</small></p>
          </div>
          <div>
            <span>02</span>
            <p>只读审计<small>日志不可编辑、不可删除</small></p>
          </div>
          <div>
            <span>03</span>
            <p>全量留痕<small>操作人、对象、时间与 IP</small></p>
          </div>
        </div>
      </div>

      <footer class="story-footer">
        <span>READ ONLY / AUDIT READY</span>
        <span>LOCAL MOCK · V0.4</span>
      </footer>
    </section>

    <section class="login-panel" aria-label="登录">
      <header class="panel-top">
        <span>SECURE ACCESS</span>
        <span>内部系统 / 仅限授权人员</span>
      </header>

      <div class="login-form-wrap">
        <p class="form-eyebrow">WELCOME BACK</p>
        <h2>登录审计工作台</h2>
        <p class="form-lead">使用管理员账号进入操作台账。</p>

        <el-form
          ref="formRef"
          class="login-form"
          :model="form"
          :rules="rules"
          label-position="top"
          hide-required-asterisk
        >
          <el-form-item prop="account">
            <label class="field-label" for="login-account">
              账号
              <span>ACCOUNT</span>
            </label>
            <el-input
              id="login-account"
              v-model="form.account"
              size="large"
              :prefix-icon="User"
              placeholder="请输入账号"
              autocomplete="username"
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <el-form-item prop="password">
            <label class="field-label" for="login-password">
              密码
              <span>PASSWORD</span>
            </label>
            <el-input
              id="login-password"
              v-model="form.password"
              type="password"
              size="large"
              :prefix-icon="Lock"
              placeholder="请输入密码"
              autocomplete="current-password"
              show-password
              @keyup.enter="handleLogin"
            />
          </el-form-item>

          <el-button
            class="login-button"
            type="primary"
            native-type="button"
            :loading="loading"
            @click="handleLogin"
          >
            <span>{{ loading ? '正在验证身份' : '进入工作台' }}</span>
            <el-icon v-if="!loading"><Right /></el-icon>
          </el-button>
        </el-form>

        <div class="demo-box">
          <div class="demo-head">
            <span>DEMO ACCESS / 演示账号</span>
            <button type="button" @click="fillDemoAccount">一键填入</button>
          </div>
          <div class="demo-values">
            <span>账号 <code>{{ DEMO_CREDENTIALS.account }}</code></span>
            <span>密码 <code>{{ DEMO_CREDENTIALS.password }}</code></span>
          </div>
        </div>

        <p class="login-note">
          本项目使用纯前端 Mock 与 localStorage。 所有业务操作都会在成功后写入日志，刷新页面不会丢失。
        </p>
      </div>

      <footer class="panel-footer">
        <span>INTERNAL USE ONLY</span>
        <span>MOCK API · LOCAL STORAGE</span>
      </footer>
    </section>
  </div>
</template>

<style scoped>
.login-page {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(460px, 0.92fr);
  min-height: 100vh;
  background: var(--paper);
}

.login-story {
  position: relative;
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  padding: 36px 48px 28px;
  overflow: hidden;
  color: #ede6d7;
  background: var(--ink-950);
  border-right: 1px solid #2f4036;
}

.story-rules {
  position: absolute;
  inset: 0;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  pointer-events: none;
}

.story-rules span {
  border-right: 1px solid rgba(240, 233, 219, 0.045);
}

.story-ghost {
  position: absolute;
  right: -50px;
  bottom: -150px;
  color: rgba(238, 229, 211, 0.035);
  font-family: var(--serif);
  font-size: 460px;
  font-weight: 700;
  line-height: 0.8;
  letter-spacing: -0.1em;
  pointer-events: none;
  user-select: none;
}

.story-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.story-brand {
  display: flex;
  align-items: center;
  gap: 11px;
}

.story-mark {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  color: var(--ink-950);
  background: #eee7d7;
  font-family: var(--mono);
  font-size: 13px;
  font-weight: 700;
  box-shadow: 3px 3px 0 var(--accent);
}

.story-brand div {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.story-brand strong {
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.13em;
}

.story-brand span {
  color: #849487;
  font-size: 8px;
  letter-spacing: 0.06em;
}

.story-code {
  color: #6f8175;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.09em;
}

.story-body {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 650px;
  margin: auto 0;
  padding: 58px 0 48px;
}

.story-eyebrow,
.form-eyebrow {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  color: #a9826f;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.14em;
}

.story-eyebrow span {
  width: 22px;
  height: 1px;
  background: var(--accent);
}

.story-body h1 {
  max-width: 620px;
  margin: 18px 0 0;
  color: #f0e9da;
  font-family: var(--serif);
  font-size: clamp(42px, 4.6vw, 64px);
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: -0.055em;
}

.story-body h1 em {
  color: #c4866d;
  font-style: normal;
}

.story-lead {
  max-width: 450px;
  margin: 22px 0 0;
  color: #98a79b;
  font-size: 12px;
  line-height: 1.95;
  letter-spacing: 0.03em;
}

.story-facts {
  display: grid;
  max-width: 590px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
  margin-top: 44px;
  padding-top: 16px;
  border-top: 1px solid #2f4036;
}

.story-facts > div {
  display: flex;
  gap: 8px;
}

.story-facts > div > span {
  color: #b1745a;
  font-family: var(--mono);
  font-size: 7px;
}

.story-facts p {
  margin: 0;
  color: #c9c3b5;
  font-size: 9px;
  font-weight: 600;
  line-height: 1.5;
}

.story-facts small {
  display: block;
  margin-top: 2px;
  color: #718276;
  font-size: 7.5px;
  font-weight: 400;
  line-height: 1.6;
}

.story-footer {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 14px;
  border-top: 1px solid #2f4036;
  color: #66786c;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.09em;
}

.login-panel {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
  padding: 30px 48px 22px;
  background: var(--paper-soft);
}

.panel-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--line);
  color: #8d9287;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.06em;
}

.panel-top span:last-child {
  color: #a0a398;
  font-size: 7px;
}

.login-form-wrap {
  width: 100%;
  max-width: 380px;
  margin: auto;
  padding: 40px 0;
}

.login-form-wrap h2 {
  margin: 11px 0 0;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 31px;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: -0.04em;
}

.form-lead {
  margin: 8px 0 30px;
  color: var(--muted);
  font-size: 10.5px;
  line-height: 1.7;
}

.login-form :deep(.el-form-item) {
  display: block;
  margin-bottom: 18px;
}

.login-form :deep(.el-form-item__content) {
  display: block;
  line-height: 1.4;
}

.field-label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 6px;
  color: var(--ink-700);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.03em;
}

.field-label span {
  color: #a5a79c;
  font-family: var(--mono);
  font-size: 6px;
  font-weight: 400;
  letter-spacing: 0.08em;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 45px;
  background: var(--surface);
}

.login-form :deep(.el-input__inner) {
  font-size: 12px;
}

.login-form :deep(.el-input__prefix-inner) {
  color: #8e998d;
}

.login-button {
  display: flex;
  width: 100%;
  height: 47px;
  align-items: center;
  justify-content: space-between;
  margin-top: 7px;
  padding: 0 16px;
  font-size: 11px;
}

.login-button :deep(.el-icon) {
  font-size: 14px;
}

.demo-box {
  margin-top: 28px;
  padding: 13px 14px;
  border: 1px solid var(--line);
  background: #f2ede2;
}

.demo-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: #8b8f83;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.05em;
}

.demo-head button {
  padding: 0;
  color: var(--accent);
  background: transparent;
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 700;
  cursor: pointer;
}

.demo-head button:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}

.demo-values {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 20px;
  margin-top: 8px;
  color: var(--muted);
  font-size: 9px;
}

.demo-values code {
  margin-left: 4px;
  color: var(--ink-800);
  font-family: var(--mono);
  font-size: 9px;
}

.login-note {
  margin: 18px 0 0;
  color: #a0a398;
  font-size: 8px;
  line-height: 1.7;
}

.panel-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  color: #a0a398;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.08em;
}

@media (max-width: 980px) {
  .login-page {
    grid-template-columns: 1fr;
  }

  .login-story {
    min-height: 330px;
    padding: 24px 26px 20px;
    border-right: 0;
    border-bottom: 1px solid #2f4036;
  }

  .story-body {
    margin: 0;
    padding: 34px 0 20px;
  }

  .story-body h1 {
    max-width: 560px;
    font-size: 42px;
  }

  .story-lead {
    max-width: 560px;
    margin-top: 14px;
  }

  .story-facts,
  .story-footer {
    display: none;
  }

  .story-ghost {
    right: 10px;
    bottom: -90px;
    font-size: 300px;
  }

  .login-panel {
    min-height: calc(100vh - 330px);
    padding: 22px 26px 18px;
  }

  .login-form-wrap {
    max-width: 480px;
    margin: 0 auto;
    padding: 38px 0;
  }
}

@media (max-width: 560px) {
  .login-story {
    min-height: 250px;
    padding: 18px 18px 15px;
  }

  .story-code,
  .story-brand div span {
    display: none;
  }

  .story-body {
    padding: 24px 0 10px;
  }

  .story-body h1 {
    font-size: 33px;
  }

  .story-lead {
    display: none;
  }

  .story-ghost {
    font-size: 220px;
  }

  .login-panel {
    min-height: calc(100vh - 250px);
    padding: 18px 18px 16px;
  }

  .panel-top span:last-child,
  .panel-footer {
    display: none;
  }

  .login-form-wrap {
    padding: 30px 0;
  }

  .login-form-wrap h2 {
    font-size: 27px;
  }
}
</style>
