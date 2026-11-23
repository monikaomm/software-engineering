<template>
  <div ref="root" class="user-menu">

    <button type="button" class="user-chip" @click="toggle">
      <span class="avatar">{{ initial }}</span>

      <span class="chip-text">
        <b>{{ auth.displayName }}</b>
        <em>{{ auth.roleLabel }}</em>
      </span>

      <svg class="chevron" viewBox="0 0 20 20" aria-hidden="true">
        <path d="M6 8.5l4 4 4-4" />
      </svg>
    </button>


    <div v-if="open" class="user-pop">
      <div class="pop-head">
        <p class="pop-name">{{ auth.displayName }}</p>
        <p class="pop-meta">{{ auth.user?.username }} · {{ auth.roleLabel }}</p>
      </div>

      <button type="button" class="pop-item" @click="openPassword">
        修改密码
      </button>

      <button type="button" class="pop-item danger" @click="logout">
        退出登录
      </button>
    </div>


    <!-- 修改密码 -->
    <div v-if="showPassword" class="modal-mask" @click.self="showPassword = false">
      <form class="modal" @submit.prevent="changePassword">
        <h3>修改密码</h3>
        <p class="modal-note">改完需要用新密码重新登录。</p>

        <div class="modal-field">
          <label for="old-password">原密码</label>
          <input id="old-password" v-model="passwordForm.old_password" type="password" />
        </div>

        <div class="modal-field">
          <label for="new-password">新密码</label>
          <input id="new-password" v-model="passwordForm.new_password" type="password" />
        </div>

        <div class="modal-field">
          <label for="repeat-password">再输一次</label>
          <input id="repeat-password" v-model="passwordForm.repeat" type="password" />
        </div>

        <p v-if="passwordError" class="modal-error">{{ passwordError }}</p>

        <div class="modal-actions">
          <button type="submit" class="save-button" :disabled="saving">
            {{ saving ? '正在保存…' : '保存' }}
          </button>
          <button type="button" @click="showPassword = false">取消</button>
        </div>
      </form>
    </div>

  </div>
</template>


<script setup>

import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { api } from '../api.js'
import { useAuthStore } from '../stores/auth.js'

const auth = useAuthStore()
const router = useRouter()

const root = ref(null)
const open = ref(false)
const showPassword = ref(false)
const saving = ref(false)
const passwordError = ref('')

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  repeat: ''
})

const initial = computed(() => {
  const name = auth.displayName || ''
  return name ? name.slice(0, 1) : '·'
})


function toggle() {
  open.value = !open.value
}

function openPassword() {
  open.value = false
  passwordError.value = ''
  passwordForm.old_password = ''
  passwordForm.new_password = ''
  passwordForm.repeat = ''
  showPassword.value = true
}


async function changePassword() {

  passwordError.value = ''

  if (!passwordForm.old_password || !passwordForm.new_password) {
    passwordError.value = '请填写原密码和新密码。'
    return
  }

  if (passwordForm.new_password.length < 6) {
    passwordError.value = '新密码至少 6 位。'
    return
  }

  if (passwordForm.new_password !== passwordForm.repeat) {
    passwordError.value = '两次输入的新密码不一致。'
    return
  }

  saving.value = true

  try {

    const data = await api.post('/api/auth/password', {
      old_password: passwordForm.old_password,
      new_password: passwordForm.new_password
    })

    if (!data?.success) {
      passwordError.value = data?.message || '修改失败。'
      return
    }

    showPassword.value = false

    auth.clear()

    window.alert('密码已修改，请用新密码重新登录。')

    router.replace('/login')

  } catch (error) {

    passwordError.value = error.message || '修改失败。'

  } finally {

    saving.value = false

  }

}


async function logout() {

  open.value = false

  try {
    // 日志里记一条「退出登录」；令牌失效也不影响本地退出
    await api.post('/api/auth/logout', {}, { silent: true })
  } catch (error) {
    // 忽略：本地状态照常清
  }

  auth.clear()

  router.replace('/login')

}


// 点空白处收起下拉
function onDocumentClick(event) {

  if (open.value && root.value && !root.value.contains(event.target)) {
    open.value = false
  }

}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
})

onBeforeUnmount(() => {
  document.removeEventListener('click', onDocumentClick)
})

</script>


<style scoped>

.user-menu {
  position: relative;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 9px;

  height: 36px;
  padding: 0 10px 0 6px;

  border: 1px solid transparent;
  border-radius: 999px;
  background: transparent;
}

.user-chip:hover {
  border-color: var(--rule);
  background: var(--sheet);
}

.avatar {
  display: grid;
  place-items: center;
  flex: none;

  width: 26px;
  height: 26px;

  border-radius: 50%;
  background: var(--ink);
  color: var(--sheet);

  font-size: 12px;
  font-weight: 500;
}

.chip-text {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  line-height: 1.2;
}

.chip-text b {
  font-size: 12.5px;
  font-weight: 500;
}

.chip-text em {
  color: var(--ink-25);
  font-size: 11px;
  font-style: normal;
}

.chevron {
  width: 14px;
  height: 14px;
  fill: none;
  stroke: var(--ink-45);
  stroke-width: 1.6;
  stroke-linecap: round;
}


.user-pop {
  position: absolute;
  top: calc(100% + 6px);
  right: 0;
  z-index: 60;

  width: 186px;
  padding: 6px;

  background: var(--sheet);
  border: 1px solid var(--rule);
  border-radius: var(--r-lg);
  box-shadow: 0 8px 24px rgba(27, 31, 28, .08);
}

.pop-head {
  padding: 8px 10px 10px;
  border-bottom: 1px solid var(--rule-soft);
  margin-bottom: 4px;
}

.pop-name {
  margin: 0;
  font-size: 13px;
  font-weight: 500;
}

.pop-meta {
  margin: 2px 0 0;
  color: var(--ink-25);
  font-size: 11.5px;
}

.pop-item {
  display: block;
  width: 100%;
  height: 32px;
  padding: 0 10px;

  border: 0;
  border-radius: var(--r);
  background: transparent;

  text-align: left;
  font-size: 12.5px;
  color: var(--ink-70);
}

.pop-item:hover {
  background: var(--sheet-2);
  color: var(--ink);
}

.pop-item.danger {
  color: var(--risk);
}

.pop-item.danger:hover {
  background: var(--risk-wash);
}


/* ---------------- 弹窗 ---------------- */

.modal-mask {
  position: fixed;
  inset: 0;
  z-index: 90;

  display: grid;
  place-items: center;

  padding: 24px;
  background: rgba(27, 31, 28, .28);
}

.modal {
  width: 100%;
  max-width: 360px;

  padding: 22px;

  background: var(--sheet);
  border: 1px solid var(--rule);
  border-radius: var(--r-lg);
}

.modal h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
}

.modal-note {
  margin: 5px 0 16px;
  color: var(--ink-45);
  font-size: 12px;
}

.modal-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-bottom: 12px;
}

.modal-field label {
  font-size: 12px;
  color: var(--ink-45);
}

.modal-field input {
  width: 100%;
}

.modal-error {
  margin: 0 0 12px;
  color: var(--risk);
  font-size: 12.5px;
}

.modal-actions {
  display: flex;
  gap: 8px;
  margin-top: 18px;
}

</style>
