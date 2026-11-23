<template>
  <div class="login">

    <!-- 左：品牌 + 墨色数据波纹 -->
    <section class="login-brand">

      <div class="brand-canvas">
        <InkField />
      </div>

      <header class="brand-head">
        <div class="brand-mark">成绩册</div>
        <p class="brand-sub">学生成绩多维分析系统</p>
        <span class="brand-rule"></span>
      </header>

    </section>


    <!-- 右：登录表单 -->
    <section class="login-panel">

      <form class="login-card" @submit.prevent="submit">

        <header class="login-head">
          <h1>登录</h1>
          <p>管理员可以进后台，教师只能使用教学功能。</p>
        </header>


        <div class="field">
          <label for="login-username">用户名</label>
          <input
            id="login-username"
            v-model.trim="form.username"
            type="text"
            autocomplete="username"
            placeholder="admin"
          />
        </div>


        <div class="field">
          <label for="login-password">密码</label>
          <input
            id="login-password"
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            placeholder="至少 6 位"
          />
        </div>


        <div class="field">
          <label for="login-captcha">验证码</label>

          <div class="captcha-row">
            <input
              id="login-captcha"
              v-model.trim="form.captcha_code"
              type="text"
              inputmode="numeric"
              placeholder="算一下结果"
              autocomplete="off"
            />

            <button
              type="button"
              class="captcha-image"
              title="看不清？点一下换一张"
              :disabled="loadingCaptcha"
              @click="loadCaptcha"
            >
              <img v-if="captchaImage" :src="captchaImage" alt="验证码" />
              <span v-else class="captcha-placeholder">换一张</span>
            </button>
          </div>
        </div>


        <p v-if="message" class="login-error">{{ message }}</p>

        <button type="submit" class="login-submit" :disabled="submitting">
          {{ submitting ? '正在登录…' : '登录' }}
        </button>

        <p class="login-foot">
          默认账号
          <b>admin / admin123</b>
          <span class="sep">·</span>
          <b>teacher / teacher123</b>
        </p>

      </form>

    </section>

  </div>
</template>


<script setup>

import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { api } from '../api.js'
import InkField from '../components/InkField.vue'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({
  username: '',
  password: '',
  captcha_id: '',
  captcha_code: ''
})

const captchaImage = ref('')
const loadingCaptcha = ref(false)
const submitting = ref(false)
const message = ref('')


async function loadCaptcha() {

  loadingCaptcha.value = true

  try {

    const data = await api.get('/api/auth/captcha', null, { silent: true })

    form.captcha_id = data.captcha_id
    form.captcha_code = ''
    captchaImage.value = data.image

  } catch (error) {

    message.value = '验证码加载失败，请检查后端是否在运行。'

  } finally {

    loadingCaptcha.value = false

  }

}


async function submit() {

  message.value = ''

  if (!form.username || !form.password) {
    message.value = '请输入用户名和密码。'
    return
  }

  if (!form.captcha_code) {
    message.value = '请输入验证码。'
    return
  }

  submitting.value = true

  try {

    const data = await api.post('/api/auth/login', { ...form }, { silent: true })

    if (!data?.success) {

      message.value = data?.message || '登录失败。'

      await loadCaptcha()

      return

    }

    auth.setSession(data.token, data.user)

    const redirect = typeof route.query.redirect === 'string'
      ? route.query.redirect
      : '/'

    router.replace(redirect === '/login' ? '/' : redirect)

  } catch (error) {

    message.value = error.message || '登录失败，请稍后再试。'

    await loadCaptcha()

  } finally {

    submitting.value = false

  }

}


onMounted(() => {
  loadCaptcha()
})

</script>


<style scoped>

.login {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(360px, .95fr);
  min-height: 100vh;
  background: var(--paper);
}


/* ---------------- 左：品牌 + 图案 ---------------- */

.login-brand {
  position: relative;
  overflow: hidden;

  display: flex;
  flex-direction: column;

  padding: 52px 56px;

  background: var(--sheet);
  border-right: 1px solid var(--rule);
}

/* 图案铺满整块，文字浮在它上面 */
.brand-canvas {
  position: absolute;
  inset: 0;
  z-index: 1;
}

.brand-head {
  position: relative;
  z-index: 2;

  animation: brand-in .7s cubic-bezier(.22, .61, .36, 1) both;
}

.brand-mark {
  font-size: 23px;
  font-weight: 600;
  letter-spacing: .3em;
  text-indent: .3em;
}

.brand-sub {
  margin: 8px 0 0;
  color: var(--ink-45);
  font-size: 12px;
  letter-spacing: .14em;
}

/* 一条会「画」出来的短横线（错题本里 v-ink 的同款节奏） */
.brand-rule {
  display: block;
  width: 0;
  height: 1px;
  margin-top: 22px;

  background: var(--ink);

  animation: rule-in .9s cubic-bezier(.22, .61, .36, 1) .3s forwards;
}

@keyframes brand-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}

@keyframes rule-in {
  to {
    width: 64px;
  }
}


/* ---------------- 右：表单 ---------------- */

.login-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
}

.login-card {
  width: 100%;
  max-width: 360px;

  /* 进场比左栏稍晚一点，像纸页被放上来 */
  animation: card-in .6s cubic-bezier(.22, .61, .36, 1) .12s both;
}

@keyframes card-in {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
}

.login-head h1 {
  margin: 0;
  font-size: 25px;
  font-weight: 500;
  letter-spacing: -.01em;
}

.login-head p {
  margin: 6px 0 30px;
  color: var(--ink-45);
  font-size: 12.5px;
  line-height: 1.6;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 16px;
}

.field label {
  font-size: 12px;
  color: var(--ink-45);
}

.field input {
  width: 100%;
  height: 38px;
  padding: 0 12px;

  border: 1px solid var(--rule);
  border-radius: var(--r);
  background: var(--sheet);

  color: var(--ink);
  font: inherit;
  font-size: 13.5px;

  outline: none;
  transition: border-color .14s;
}

.field input:focus {
  border-color: var(--ink);
}


/* 验证码：输入框 + 可点击的图片 */
.captcha-row {
  display: grid;
  grid-template-columns: 1fr 132px;
  gap: 10px;
}

.captcha-image {
  height: 38px;
  padding: 0;
  overflow: hidden;

  border: 1px solid var(--rule);
  border-radius: var(--r);
  background: var(--sheet);

  cursor: pointer;
}

.captcha-image img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.captcha-placeholder {
  color: var(--ink-45);
  font-size: 12px;
}


.login-error {
  margin: 0 0 14px;
  padding: 9px 12px;

  border: 1px solid #e2cfca;
  border-radius: var(--r);
  background: var(--risk-wash);

  color: var(--risk);
  font-size: 12.5px;
  line-height: 1.5;
}


.login-submit {
  width: 100%;
  height: 38px;

  border-color: var(--ink);
  background: var(--ink);

  color: var(--sheet);
  font-size: 13.5px;
}

.login-submit:hover {
  background: #2e342f;
  border-color: #2e342f;
  color: var(--sheet);
}

.login-submit:disabled {
  opacity: .6;
  cursor: progress;
}


.login-foot {
  margin: 20px 0 0;
  padding-top: 16px;
  border-top: 1px solid var(--rule-soft);

  color: var(--ink-25);
  font-size: 12px;
  line-height: 1.9;
}

.login-foot b {
  color: var(--ink-45);
  font-weight: 500;
}

.login-foot .sep {
  margin: 0 6px;
}


@media (max-width: 900px) {

  .login {
    grid-template-columns: 1fr;
  }

  /* 窄屏上图案退成一条顶端横幅，别把表单挤下去 */
  .login-brand {
    min-height: 190px;
    padding: 30px 26px 26px;
    border-right: 0;
    border-bottom: 1px solid var(--rule);
  }

  .brand-mark {
    font-size: 19px;
  }

  .login-panel {
    padding: 30px 26px 48px;
  }

}

</style>
