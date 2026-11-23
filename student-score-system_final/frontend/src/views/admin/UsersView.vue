<template>
  <div class="page">

    <div class="page-header">
      <div>
        <h2>账号管理</h2>
        <p>管理员和教师的登录账号。停用后不能登录，但历史日志会保留。</p>
      </div>

      <button class="add-button" @click="openCreate">新增账号</button>
    </div>


    <!-- 筛选 -->
    <div class="filter-card">
      <div class="filter-grid">

        <div class="form-item">
          <label for="user-keyword">关键字</label>
          <input
            id="user-keyword"
            v-model.trim="filters.keyword"
            type="text"
            placeholder="登录名 / 姓名 / 电话"
            @keyup.enter="search"
          />
        </div>

        <div class="form-item">
          <label for="user-role">角色</label>
          <select id="user-role" v-model="filters.role" @change="search">
            <option value="">全部</option>
            <option value="admin">管理员</option>
            <option value="teacher">教师</option>
          </select>
        </div>

        <div class="form-item">
          <label for="user-status">状态</label>
          <select id="user-status" v-model="filters.status" @change="search">
            <option value="">全部</option>
            <option value="active">正常</option>
            <option value="disabled">已停用</option>
          </select>
        </div>

      </div>

      <div class="form-buttons">
        <button class="save-button" @click="search">查询</button>
        <button @click="reset">重置</button>
      </div>
    </div>


    <!-- 列表 -->
    <div class="table-card">
      <div class="list-header">
        <h3>
          账号
          <span class="count num">{{ total }}</span>
        </h3>

        <span>第 {{ page }} / {{ pageCount }} 页</span>
      </div>

      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th>登录名</th>
              <th>姓名</th>
              <th>角色</th>
              <th>状态</th>
              <th>电话</th>
              <th>最后登录</th>
              <th class="col-act">操作</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="user in items" :key="user.id">
              <td class="cell-key">{{ user.username }}</td>
              <td>{{ user.real_name || '—' }}</td>

              <td>
                <span class="role-chip" :class="user.role">{{ user.role_label }}</span>
              </td>

              <td>
                <span class="tag" :class="user.status === 'active' ? 'normal' : 'not-recorded'">
                  {{ user.status_label }}
                </span>
              </td>

              <td class="cell-muted">{{ user.phone || '—' }}</td>
              <td class="cell-muted num">{{ formatTime(user.last_login_at) }}</td>

              <td class="actions col-act">
                <button @click="openEdit(user)">修改</button>
                <button @click="resetPassword(user)">重置密码</button>
                <button class="delete-button" @click="remove(user)">删除</button>
              </td>
            </tr>

            <tr v-if="!items.length">
              <td colspan="7" class="empty">
                没有符合条件的账号
                <span class="empty-note">换个关键字，或者新建一个</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <Pager
        :total="total"
        :page="page"
        :page-size="pageSize"
        @update:page="goPage"
      />
    </div>


    <!-- 新增 / 修改 -->
    <div v-if="showForm" class="modal-mask" @click.self="closeForm">
      <form class="modal" @submit.prevent="save">

        <h3>{{ editingId ? '修改账号' : '新增账号' }}</h3>
        <p class="modal-note">
          {{ editingId ? '留空密码表示不修改。' : '初始密码至少 6 位，登录后可以自己改。' }}
        </p>

        <div class="modal-grid">

          <div class="modal-field">
            <label for="f-username">登录名</label>
            <input
              id="f-username"
              v-model.trim="form.username"
              type="text"
              :disabled="Boolean(editingId)"
              placeholder="例如 teacher02"
            />
          </div>

          <div class="modal-field">
            <label for="f-realname">姓名</label>
            <input id="f-realname" v-model.trim="form.real_name" type="text" placeholder="例如 李老师" />
          </div>

          <div class="modal-field">
            <label for="f-role">角色</label>
            <select id="f-role" v-model="form.role" :disabled="isSelf">
              <option value="teacher">教师</option>
              <option value="admin">管理员</option>
            </select>
          </div>

          <div class="modal-field">
            <label for="f-status">状态</label>
            <select id="f-status" v-model="form.status" :disabled="isSelf">
              <option value="active">正常</option>
              <option value="disabled">已停用</option>
            </select>
          </div>

          <div class="modal-field">
            <label for="f-phone">电话</label>
            <input id="f-phone" v-model.trim="form.phone" type="text" />
          </div>

          <div class="modal-field">
            <label for="f-email">邮箱</label>
            <input id="f-email" v-model.trim="form.email" type="text" />
          </div>

          <div class="modal-field modal-wide">
            <label for="f-password">{{ editingId ? '新密码（可留空）' : '初始密码' }}</label>
            <input id="f-password" v-model="form.password" type="password" autocomplete="new-password" />
          </div>

          <div class="modal-field modal-wide">
            <label for="f-remark">备注</label>
            <input id="f-remark" v-model.trim="form.remark" type="text" />
          </div>

        </div>

        <p v-if="error" class="modal-error">{{ error }}</p>

        <div class="modal-actions">
          <button type="submit" class="save-button" :disabled="saving">
            {{ saving ? '正在保存…' : '保存' }}
          </button>
          <button type="button" @click="closeForm">取消</button>
        </div>

      </form>
    </div>

  </div>
</template>


<script setup>

import { computed, onMounted, reactive, ref } from 'vue'

import { api } from '../../api.js'
import { useAuthStore } from '../../stores/auth.js'
import Pager from '../../components/Pager.vue'

const auth = useAuthStore()

const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10

const filters = reactive({
  keyword: '',
  role: '',
  status: ''
})

const showForm = ref(false)
const editingId = ref(null)
const saving = ref(false)
const error = ref('')

const form = reactive({
  username: '',
  password: '',
  real_name: '',
  role: 'teacher',
  status: 'active',
  phone: '',
  email: '',
  remark: ''
})

const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

// 正在编辑自己时，不允许改角色/状态（后端也会拦，这里提前灰掉）
const isSelf = computed(
  () => Boolean(editingId.value) && editingId.value === auth.user?.id
)


function formatTime(value) {
  if (!value) return '—'
  return value.replace('T', ' ').slice(0, 16)
}


async function load() {

  try {

    const data = await api.get('/api/admin/users', {
      page: page.value,
      page_size: pageSize,
      keyword: filters.keyword,
      role: filters.role,
      status: filters.status
    })

    items.value = data.items || []
    total.value = data.total || 0

    // 删除最后一页的最后一条后，页码可能越界
    if (page.value > pageCount.value) {
      page.value = pageCount.value
      await load()
    }

  } catch (err) {

    window.alert(err.message || '账号列表加载失败。')

  }

}


function search() {
  page.value = 1
  load()
}


function reset() {
  filters.keyword = ''
  filters.role = ''
  filters.status = ''
  page.value = 1
  load()
}


function goPage(target) {
  page.value = target
  load()
}


function openCreate() {

  editingId.value = null
  error.value = ''

  Object.assign(form, {
    username: '',
    password: '',
    real_name: '',
    role: 'teacher',
    status: 'active',
    phone: '',
    email: '',
    remark: ''
  })

  showForm.value = true

}


function openEdit(user) {

  editingId.value = user.id
  error.value = ''

  Object.assign(form, {
    username: user.username,
    password: '',
    real_name: user.real_name,
    role: user.role,
    status: user.status,
    phone: user.phone,
    email: user.email,
    remark: user.remark
  })

  showForm.value = true

}


function closeForm() {
  showForm.value = false
  editingId.value = null
  error.value = ''
}


async function save() {

  error.value = ''

  if (!form.username) {
    error.value = '请填写登录名。'
    return
  }

  if (!editingId.value && (form.password || '').length < 6) {
    error.value = '初始密码至少 6 位。'
    return
  }

  saving.value = true

  try {

    const payload = { ...form }

    const data = editingId.value
      ? await api.put(`/api/admin/users/${editingId.value}`, payload)
      : await api.post('/api/admin/users', payload)

    if (!data?.success) {
      error.value = data?.message || '保存失败。'
      return
    }

    closeForm()
    await load()

  } catch (err) {

    error.value = err.message || '保存失败。'

  } finally {

    saving.value = false

  }

}


async function resetPassword(user) {

  if (!window.confirm(`把「${user.username}」的密码重置为 123456？`)) {
    return
  }

  try {

    const data = await api.post(`/api/admin/users/${user.id}/reset-password`)

    window.alert(data?.message || '密码已重置。')

  } catch (err) {

    window.alert(err.message || '重置失败。')

  }

}


async function remove(user) {

  if (!window.confirm(`确定删除账号「${user.username}」吗？这个操作不能撤销。`)) {
    return
  }

  try {

    const data = await api.delete(`/api/admin/users/${user.id}`)

    if (!data?.success) {
      window.alert(data?.message || '删除失败。')
      return
    }

    await load()

  } catch (err) {

    window.alert(err.message || '删除失败。')

  }

}


onMounted(load)

</script>


<style scoped>

.count {
  margin-left: 8px;
  color: var(--ink-25);
  font-size: 12.5px;
  font-weight: 400;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px 24px;
  padding: 20px 22px 4px;
}

.col-act {
  width: 210px;
  text-align: right;
}

.actions button + button {
  margin-left: 2px;
}

.role-chip {
  display: inline-block;
  padding: 1px 7px;

  border: 1px solid var(--rule);
  border-radius: 2px;

  font-size: 11.5px;
  color: var(--ink-70);
}

.role-chip.admin {
  border-color: #cfd8cf;
  background: var(--pass-wash);
  color: var(--pass);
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
  max-width: 560px;
  max-height: calc(100vh - 48px);
  overflow-y: auto;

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
  margin: 5px 0 18px;
  color: var(--ink-45);
  font-size: 12px;
}

.modal-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 18px;
}

.modal-wide {
  grid-column: 1 / -1;
}

.modal-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  min-width: 0;
}

.modal-field label {
  font-size: 12px;
  color: var(--ink-45);
}

.modal-field input,
.modal-field select {
  width: 100%;
}

.modal-error {
  margin: 14px 0 0;
  color: var(--risk);
  font-size: 12.5px;
}

.modal-actions {
  display: flex;
  gap: 8px;
  margin-top: 20px;
}


@media (max-width: 640px) {

  .modal-grid {
    grid-template-columns: 1fr;
  }

}

</style>
