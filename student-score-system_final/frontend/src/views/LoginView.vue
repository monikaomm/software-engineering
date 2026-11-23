<template>
  <div class="login">

    <!-- 整页铺开的墨色数据波纹：只在电脑端渲染，手机端不上这块 -->
    <InkField v-if="showArt" class="login-art" />

    <header class="brand">
      <div class="brand-mark">成绩册</div>
      <p class="brand-sub">学生成绩多维分析系统</p>
      <span class="brand-rule"></span>
    </header>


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

import { onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { api } from '../api.js'
import InkField from '../components/InkField.vue'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

// 只有真正的电脑屏才画整页的墨色波纹。
// 1023px 以下（手机、平板、窄窗口）连组件都不挂载：
// 小屏就是干净的白纸 + 表单，也省掉一块一直在跑的 canvas。
const ART_QUERY = '(min-width: 1024px)'
const showArt = ref(false)

let artQuery = null

function syncArt() {
  showArt.value = window.matchMedia(ART_QUERY).matches
}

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

  syncArt()

  artQuery = window.matchMedia(ART_QUERY)
  artQuery.addEventListener('change', syncArt)

  loadCaptcha()

})

onBeforeUnmount(() => {

  artQuery?.removeEventListener('change', syncArt)

})

</script>


<style scoped>

.login {
  position: relative;
  overflow: hidden;

  display: flex;
  align-items: center;
  justify-content: flex-end;

  min-height: 100vh;
  padding: 0 clamp(40px, 7vw, 110px);

  background: var(--sheet);
}


/* ---------------- 图案：铺满整页 ---------------- */

.login-art {
  position: absolute;
  inset: 0;
  z-index: 0;
}


/* ---------------- 左上角：品牌 ---------------- */

.brand {
  position: absolute;
  top: clamp(34px, 7vh, 72px);
  left: clamp(40px, 7vw, 110px);
  z-index: 2;

  animation: brand-in .7s cubic-bezier(.22, .61, .36, 1) both;
}

.brand-mark {
  font-size: 24px;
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
  width: 64px;
  height: 1px;
  margin-top: 22px;

  background: var(--ink);
  transform-origin: left;

  animation: rule-in .9s cubic-bezier(.22, .61, .36, 1) .3s both;
}

@keyframes brand-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}

@keyframes rule-in {
  from {
    transform: scaleX(0);
  }
}


/* ---------------- 右侧：表单 ---------------- */

.login-panel {
  position: relative;
  z-index: 2;

  width: min(420px, 100%);

  animation: card-in .6s cubic-bezier(.22, .61, .36, 1) .12s both;
}

.login-card {
  padding: 34px 32px 26px;

  /* 半透明的纸页：背后的波纹被虚化一点，
     既压得住字，又不会把整页图案切成两半 */
  background: rgba(253, 253, 252, .74);
  border: 1px solid rgba(215, 218, 210, .95);
  border-radius: var(--r-lg);

  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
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

@media (prefers-reduced-motion: reduce) {
  .brand,
  .brand-rule,
  .login-panel {
    animation: none;
  }
}

@media (max-width: 1023px) {

  /* 小屏：一张白纸，上品牌下表单，没有图案、没有卡片框 */
  .login {
    display: block;
    min-height: 100vh;
    padding: 22px 20px 40px;
    background: var(--sheet);
  }

  /* 双保险：即使脚本没跟上，图案也不显示 */
  .login-art {
    display: none;
  }

  .brand {
    position: static;
  }

  .brand-mark {
    font-size: 19px;
  }

  .brand-rule {
    margin-top: 16px;
  }

  .login-panel {
    width: 100%;
    max-width: 400px;
    /* 和左上角的品牌同一条左边界，不做居中，读起来是一个整体 */
    margin: 26px 0 0;
  }

  .login-card {
    padding: 0;
    border: 0;
    border-radius: 0;
    background: transparent;
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
  }

  .login-head h1 {
    font-size: 22px;
  }

  .login-head p {
    margin-bottom: 22px;
  }

}

</style>
