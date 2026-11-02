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
            <strong>操作台账</strong>
            <span>内部审计系统</span>
          </div>
        </div>
      </header>

      <div class="story-body">
        <h1>操作日志<br /><em>审计工作台</em></h1>
      </div>
    </section>

    <section class="login-panel" aria-label="登录">
      <div class="login-form-wrap">
        <h2>登录审计工作台</h2>
        <p class="form-lead">使用管理员账号登录。</p>

        <el-form
          ref="formRef"
          class="login-form"
          :model="form"
          :rules="rules"
          label-position="top"
          hide-required-asterisk
        >
          <el-form-item prop="account">
            <label class="field-label" for="login-account">账号</label>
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
            <label class="field-label" for="login-password">密码</label>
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
            <span>{{ loading ? '登录中' : '登录' }}</span>
            <el-icon v-if="!loading"><Right /></el-icon>
          </el-button>
        </el-form>

        <div class="demo-box">
          <div class="demo-head">
            <span>演示账号</span>
            <button type="button" @click="fillDemoAccount">一键填入</button>
          </div>
          <div class="demo-values">
            <span>账号 <code>{{ DEMO_CREDENTIALS.account }}</code></span>
            <span>密码 <code>{{ DEMO_CREDENTIALS.password }}</code></span>
          </div>
        </div>
      </div>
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
  width: 38px;
  height: 38px;
  place-items: center;
  color: var(--ink-950);
  background: #eee7d7;
  font-family: var(--mono);
  font-size: 15px;
  font-weight: 700;
  box-shadow: 3px 3px 0 var(--accent);
}

.story-brand div {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.story-brand strong {
  color: #f0e9da;
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.story-brand span {
  color: #91a093;
  font-size: 11px;
  letter-spacing: 0.03em;
}

.story-body {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 700px;
  margin: auto 0;
  padding: 0;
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
  max-width: 700px;
  margin: 0;
  color: #f0e9da;
  font-family: var(--serif);
  font-size: clamp(48px, 5vw, 72px);
  font-weight: 700;
  line-height: 1.18;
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
  color: #7d8e81;
  font-size: 11.5px;
  letter-spacing: 0.03em;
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
  font-size: 10.5px;
  letter-spacing: 0.03em;
}

.login-form-wrap {
  width: 100%;
  max-width: 400px;
  margin: auto;
  padding: 40px 0;
}

.login-form-wrap h2 {
  margin: 0;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 34px;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: -0.04em;
}

.form-lead {
  margin: 8px 0 30px;
  color: var(--muted);
  font-size: 13px;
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
  margin-bottom: 7px;
  color: var(--ink-700);
  font-size: 12.5px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.login-form :deep(.el-input__wrapper) {
  min-height: 48px;
  background: var(--surface);
}

.login-form :deep(.el-input__inner) {
  font-size: 14px;
}

.login-form :deep(.el-input__prefix-inner) {
  color: #8e998d;
}

.login-button {
  display: flex;
  width: 100%;
  height: 50px;
  align-items: center;
  justify-content: space-between;
  margin-top: 8px;
  padding: 0 18px;
  font-size: 13px;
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
  color: #7f877c;
  font-size: 11px;
  letter-spacing: 0.02em;
}

.demo-head button {
  padding: 0;
  color: var(--accent);
  background: transparent;
  font-family: var(--sans);
  font-size: 11.5px;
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
  gap: 10px 22px;
  margin-top: 9px;
  color: var(--muted);
  font-size: 11.5px;
}

.demo-values code {
  margin-left: 4px;
  color: var(--ink-800);
  font-family: var(--mono);
  font-size: 11.5px;
}

.panel-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  color: #969b90;
  font-size: 11.5px;
  letter-spacing: 0.03em;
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
    padding: 28px 0 18px;
  }

  .story-body h1 {
    max-width: 560px;
    font-size: 46px;
  }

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
    padding: 22px 0 10px;
  }

  .story-body h1 {
    font-size: 38px;
  }

  .story-ghost {
    font-size: 220px;
  }

  .login-panel {
    min-height: calc(100vh - 250px);
    padding: 18px 18px 16px;
  }

  .panel-footer {
    display: none;
  }

  .login-form-wrap {
    padding: 30px 0;
  }

  .login-form-wrap h2 {
    font-size: 30px;
  }
}
</style>
