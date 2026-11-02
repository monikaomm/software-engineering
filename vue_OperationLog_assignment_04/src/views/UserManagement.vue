<script setup>
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, EditPen, Plus, Refresh, Search } from '@element-plus/icons-vue'

import StatusTag from '@/components/StatusTag.vue'
import { useAuditTrail } from '@/composables/useAuditTrail'
import { OPERATION_TYPES } from '@/constants/audit'
import { createUser, deleteUser, listUsers, updateUser } from '@/services/userService'
import { useAuthStore } from '@/stores/auth'
import { formatDate, formatTime } from '@/utils/date'

const authStore = useAuthStore()
const { recordLog } = useAuditTrail()

const departmentOptions = [
  '平台运营部',
  '内容运营部',
  '风险控制部',
  '产品与研发部',
  '数据策略部',
  '客户成功部',
]

const roleOptions = [
  '系统管理员',
  '运营管理员',
  '审计员',
  '产品经理',
  '数据分析师',
  '运营专员',
  '客服主管',
  '访客',
]

function createEmptyForm() {
  return {
    name: '',
    account: '',
    phone: '',
    email: '',
    department: '平台运营部',
    role: '运营专员',
    status: 'active',
  }
}

const users = ref([])
const loading = ref(false)
const keyword = ref('')
const currentPage = ref(1)
const pageSize = 8

const dialogVisible = ref(false)
const dialogMode = ref('create')
const editingId = ref(null)
const submitting = ref(false)
const deletingId = ref(null)
const formRef = ref(null)
const form = reactive(createEmptyForm())

const rules = {
  name: [{ required: true, message: '请输入成员姓名', trigger: 'blur' }],
  account: [
    { required: true, message: '请输入登录账号', trigger: 'blur' },
    {
      pattern: /^[a-z][a-z0-9._-]{2,19}$/i,
      message: '3–20 位字母、数字、点、下划线或短横线，需以字母开头',
      trigger: 'blur',
    },
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的 11 位手机号', trigger: 'blur' },
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' },
  ],
  department: [{ required: true, message: '请选择所属部门', trigger: 'change' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
}

const filteredUsers = computed(() => {
  const needle = keyword.value.trim().toLowerCase()
  if (!needle) return users.value

  return users.value.filter((user) =>
    [user.name, user.account, user.phone, user.email].some((value) =>
      String(value ?? '')
        .toLowerCase()
        .includes(needle),
    ),
  )
})

const pagedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  return filteredUsers.value.slice(start, start + pageSize)
})

const stats = computed(() => [
  { label: '成员总数', en: 'TOTAL', value: users.value.length },
  {
    label: '启用账号',
    en: 'ACTIVE',
    value: users.value.filter((user) => user.status === 'active').length,
  },
  {
    label: '停用账号',
    en: 'DISABLED',
    value: users.value.filter((user) => user.status === 'disabled').length,
  },
  {
    label: '管理角色',
    en: 'ADMINS',
    value: users.value.filter((user) => user.role.includes('管理员')).length,
  },
])

const dialogTitle = computed(() =>
  dialogMode.value === 'create' ? '新增成员' : '编辑成员档案',
)

const accountDisabled = computed(() => dialogMode.value === 'edit')

watch(keyword, () => {
  currentPage.value = 1
})

watch(
  () => filteredUsers.value.length,
  (length) => {
    const maxPage = Math.max(1, Math.ceil(length / pageSize))
    if (currentPage.value > maxPage) currentPage.value = maxPage
  },
)

async function loadUsers() {
  loading.value = true
  try {
    users.value = await listUsers()
  } catch (error) {
    console.error('[users] 加载成员失败', error)
    ElMessage.error('成员目录加载失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

function resetForm() {
  Object.assign(form, createEmptyForm())
  editingId.value = null
}

function openCreateDialog() {
  dialogMode.value = 'create'
  resetForm()
  dialogVisible.value = true
  nextTick(() => formRef.value?.clearValidate())
}

function openEditDialog(user) {
  dialogMode.value = 'edit'
  editingId.value = user.id
  Object.assign(form, {
    name: user.name,
    account: user.account,
    phone: user.phone,
    email: user.email,
    department: user.department,
    role: user.role,
    status: user.status,
  })
  dialogVisible.value = true
  nextTick(() => formRef.value?.clearValidate())
}

function handleDialogClosed() {
  resetForm()
  formRef.value?.clearValidate()
}

function collectChanges(before, after) {
  const labels = {
    name: '姓名',
    phone: '手机号',
    email: '邮箱',
    department: '所属部门',
    role: '角色',
    status: '账号状态',
  }

  return Object.entries(labels)
    .filter(([field]) => String(before[field] ?? '') !== String(after[field] ?? ''))
    .map(([, label]) => label)
}

async function submitForm() {
  if (submitting.value) return

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true

  try {
    if (dialogMode.value === 'create') {
      const created = await createUser({ ...form })

      // 埋点 2/4：新增接口成功后才记录新增日志。
      await recordLog(OPERATION_TYPES.CREATE, {
        description: `新增用户「${created.name}」`,
        objectId: created.id,
        objectName: created.name,
        source: 'USER_MANAGEMENT',
      })

      ElMessage.success(`成员「${created.name}」已创建`)
    } else {
      const before = users.value.find((user) => user.id === editingId.value)
      const updated = await updateUser(editingId.value, { ...form })
      const changes = collectChanges(before ?? {}, updated)

      if (updated.id === authStore.currentUser?.id) {
        authStore.updateCurrentUser({
          name: updated.name,
          role: updated.role,
          department: updated.department,
        })
      }

      // 埋点 3/4：修改接口成功后才记录修改日志。
      await recordLog(OPERATION_TYPES.UPDATE, {
        description: changes.length
          ? `修改用户「${updated.name}」的${changes.join('、')}`
          : `修改用户「${updated.name}」`,
        objectId: updated.id,
        objectName: updated.name,
        source: 'USER_MANAGEMENT',
      })

      ElMessage.success(`成员「${updated.name}」的档案已保存`)
    }

    dialogVisible.value = false
    await loadUsers()
  } catch (error) {
    console.error('[users] 保存失败', error)
    ElMessage.error(error?.message || '保存失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

async function handleDelete(user) {
  if (user.id === authStore.currentUser?.id) {
    ElMessage.warning('不能删除当前登录账号')
    return
  }

  try {
    await ElMessageBox.confirm(
      `将删除成员「${user.name}」（${user.account}）。该操作不可撤销，删除成功后会写入一条审计日志。`,
      '删除成员',
      {
        confirmButtonText: '确认删除',
        cancelButtonText: '取消',
        type: 'warning',
        distinguishCancelAndClose: true,
      },
    )
  } catch {
    return
  }

  deletingId.value = user.id

  try {
    const removed = await deleteUser(user.id)

    // 埋点 4/4：删除接口成功后才记录删除日志。
    await recordLog(OPERATION_TYPES.DELETE, {
      description: `删除用户「${removed.name}」`,
      objectId: removed.id,
      objectName: removed.name,
      source: 'USER_MANAGEMENT',
    })

    ElMessage.success(`成员「${removed.name}」已删除`)
    await loadUsers()
  } catch (error) {
    console.error('[users] 删除失败', error)
    ElMessage.error(error?.message || '删除失败，请稍后重试')
  } finally {
    deletingId.value = null
  }
}

function rowClassName({ row }) {
  return row.id === authStore.currentUser?.id ? 'is-current-member' : ''
}

function handleUserPageChange(nextPage) {
  currentPage.value = nextPage
}

onMounted(loadUsers)
</script>

<template>
  <div class="users-page">
    <section class="page-heading">
      <div class="heading-copy">
        <p class="eyebrow"><span></span>SUBJECT DIRECTORY / 成员主体</p>
        <h1>用户管理</h1>
        <p class="page-lead">
          维护可进入系统的成员与角色。每一次新增、修改、删除成功后，都会自动写入操作日志。
        </p>
      </div>

      <button class="add-button" type="button" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        <span>新增成员</span>
        <small>NEW</small>
      </button>
    </section>

    <div class="stat-strip">
      <div v-for="(item, index) in stats" :key="item.en" class="stat-cell">
        <span class="stat-index">0{{ index + 1 }}</span>
        <div>
          <span class="stat-label">{{ item.label }}<small>{{ item.en }}</small></span>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
    </div>

    <section class="directory-panel">
      <header class="directory-toolbar">
        <div class="directory-title">
          <span class="section-index">01</span>
          <h2>成员目录</h2>
          <span class="title-en">MEMBER DIRECTORY</span>
        </div>

        <div class="toolbar-actions">
          <el-input
            v-model="keyword"
            class="member-search"
            placeholder="按姓名 / 账号 / 手机号检索"
            :prefix-icon="Search"
            clearable
          />
          <el-button class="refresh-button" :loading="loading" @click="loadUsers">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </header>

      <div class="table-wrap">
        <el-table
          v-loading="loading"
          :data="pagedUsers"
          :row-class-name="rowClassName"
          row-key="id"
          element-loading-text="正在读取成员目录..."
          element-loading-background="rgba(248, 244, 234, 0.82)"
        >
          <el-table-column label="成员" min-width="220">
            <template #default="{ row }">
              <div class="member-cell">
                <span class="member-avatar">{{ row.name.slice(0, 1) }}</span>
                <div class="member-copy">
                  <span class="member-name">
                    {{ row.name }}
                    <em v-if="row.id === authStore.currentUser?.id">当前账号</em>
                  </span>
                  <span class="member-account">{{ row.account }}</span>
                </div>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="部门 / 角色" min-width="170">
            <template #default="{ row }">
              <div class="two-line-cell">
                <strong>{{ row.department }}</strong>
                <span>{{ row.role }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="联系方式" min-width="190">
            <template #default="{ row }">
              <div class="two-line-cell contact-cell">
                <span>{{ row.phone }}</span>
                <span>{{ row.email }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="状态" width="92">
            <template #default="{ row }">
              <StatusTag :status="row.status" />
            </template>
          </el-table-column>

          <el-table-column label="最近登录" width="148">
            <template #default="{ row }">
              <div v-if="row.lastLoginAt" class="time-cell">
                <span>{{ formatDate(row.lastLoginAt) }}</span>
                <small>{{ formatTime(row.lastLoginAt) }}</small>
              </div>
              <span v-else class="empty-value">从未登录</span>
            </template>
          </el-table-column>

          <el-table-column label="操作" width="122" align="right">
            <template #default="{ row }">
              <div class="row-actions">
                <el-button class="text-action" text @click="openEditDialog(row)">
                  <el-icon><EditPen /></el-icon>
                  编辑
                </el-button>
                <el-button
                  class="text-action text-action--danger"
                  text
                  :loading="deletingId === row.id"
                  :disabled="row.id === authStore.currentUser?.id"
                  @click="handleDelete(row)"
                >
                  <el-icon v-if="deletingId !== row.id"><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>

          <template #empty>
            <div class="directory-empty">
              <span class="empty-mark">∅</span>
              <h3>没有匹配的成员</h3>
              <p>换一个姓名、账号或手机号试试。</p>
              <el-button text @click="keyword = ''">清除检索条件</el-button>
            </div>
          </template>
        </el-table>
      </div>

      <footer class="directory-footer">
        <span>显示 {{ pagedUsers.length }} / {{ filteredUsers.length }} 位成员</span>
        <el-pagination
          :current-page="currentPage"
          :page-size="pageSize"
          :total="filteredUsers.length"
          layout="total, prev, pager, next"
          @current-change="handleUserPageChange"
        />
      </footer>
    </section>

    <el-dialog
      v-model="dialogVisible"
      width="600px"
      :close-on-click-modal="false"
      :show-close="false"
      class="member-dialog"
      @closed="handleDialogClosed"
    >
      <template #header>
        <div class="dialog-head">
          <div>
            <span>USER RECORD / 成员档案</span>
            <h2>{{ dialogTitle }}</h2>
          </div>
          <button class="dialog-close" type="button" aria-label="关闭" @click="dialogVisible = false">
            ×
          </button>
        </div>
      </template>

      <div class="dialog-body">
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
          <div class="form-grid">
            <el-form-item label="姓名" prop="name">
              <el-input v-model="form.name" placeholder="成员姓名" maxlength="20" />
            </el-form-item>

            <el-form-item label="登录账号" prop="account">
              <el-input
                v-model="form.account"
                placeholder="例如 lin.yan"
                maxlength="20"
                :disabled="accountDisabled"
              />
            </el-form-item>

            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" placeholder="11 位手机号" maxlength="11" />
            </el-form-item>

            <el-form-item label="邮箱" prop="email">
              <el-input v-model="form.email" placeholder="name@ops.local" maxlength="60" />
            </el-form-item>

            <el-form-item label="所属部门" prop="department">
              <el-select v-model="form.department" style="width: 100%">
                <el-option
                  v-for="department in departmentOptions"
                  :key="department"
                  :label="department"
                  :value="department"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="角色" prop="role">
              <el-select v-model="form.role" style="width: 100%">
                <el-option v-for="role in roleOptions" :key="role" :label="role" :value="role" />
              </el-select>
            </el-form-item>

            <el-form-item label="账号状态" prop="status" class="status-form-item">
              <el-radio-group v-model="form.status">
                <el-radio value="active">启用</el-radio>
                <el-radio value="disabled">停用</el-radio>
              </el-radio-group>
            </el-form-item>
          </div>
        </el-form>

        <p class="dialog-note">
          <span>!</span>
          保存成功后会生成一条操作日志。登录账号创建后不可修改，避免与当前登录态产生歧义。
        </p>
      </div>

      <template #footer>
        <div class="dialog-actions">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitting" @click="submitForm">
            {{ dialogMode === 'create' ? '创建成员' : '保存修改' }}
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.users-page {
  width: 100%;
}

.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  margin-bottom: 25px;
}

.eyebrow {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 9px;
  color: #9a6c58;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.13em;
}

.eyebrow span {
  width: 20px;
  height: 1px;
  background: var(--accent);
}

.page-heading h1 {
  margin: 0;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 43px;
  font-weight: 700;
  line-height: 1.15;
  letter-spacing: -0.055em;
}

.page-lead {
  max-width: 650px;
  margin: 9px 0 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.8;
}

.add-button {
  display: flex;
  height: 42px;
  flex: 0 0 auto;
  align-items: center;
  gap: 8px;
  padding: 0 15px;
  color: #f5efe2;
  background: var(--ink-800);
  cursor: pointer;
  transition: background-color 0.18s ease;
}

.add-button:hover {
  background: var(--ink-700);
}

.add-button span {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.add-button small {
  margin-left: 5px;
  color: #a8b4a8;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.08em;
}

.stat-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  margin-bottom: 17px;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.stat-cell {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 14px 19px;
  border-left: 1px solid var(--line);
}

.stat-cell:first-child {
  border-left: 0;
}

.stat-index {
  color: #a4a69b;
  font-family: var(--mono);
  font-size: 7px;
}

.stat-cell > div {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  width: 100%;
  gap: 10px;
}

.stat-label {
  color: var(--muted);
  font-size: 9px;
  line-height: 1.5;
}

.stat-label small {
  display: block;
  color: #a6a89d;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.07em;
}

.stat-cell strong {
  color: var(--ink-800);
  font-family: var(--serif);
  font-size: 26px;
  font-weight: 700;
  line-height: 1;
}

.directory-panel {
  border: 1px solid var(--line);
  background: var(--surface);
}

.directory-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 15px 18px;
  border-bottom: 1px solid var(--line);
}

.directory-title {
  display: flex;
  align-items: baseline;
  gap: 9px;
}

.section-index {
  color: var(--accent);
  font-family: var(--mono);
  font-size: 7px;
}

.directory-title h2 {
  margin: 0;
  color: var(--ink-800);
  font-family: var(--serif);
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.title-en {
  color: #9fa297;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.member-search {
  width: 265px;
}

.refresh-button {
  height: 32px;
  color: var(--muted-dark);
  font-size: 9px;
}

.table-wrap {
  width: 100%;
  overflow-x: auto;
}

.table-wrap :deep(.el-table) {
  min-width: 960px;
}

.member-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.member-avatar {
  display: grid;
  width: 33px;
  height: 33px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--ink-800);
  background: #ebe4d5;
  font-family: var(--serif);
  font-size: 14px;
  font-weight: 700;
}

.member-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 1px;
}

.member-name {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--ink-800);
  font-size: 11px;
  font-weight: 700;
}

.member-name em {
  padding: 1px 4px;
  color: var(--accent);
  border: 1px solid #dfb7a6;
  font-size: 6px;
  font-style: normal;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.member-account {
  color: #8d9489;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.02em;
}

.two-line-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.two-line-cell strong {
  color: var(--ink-700);
  font-size: 10px;
  font-weight: 600;
}

.two-line-cell span {
  color: #8e958a;
  font-size: 8px;
}

.contact-cell span:first-child {
  color: var(--ink-700);
  font-family: var(--mono);
  font-size: 8px;
}

.time-cell {
  display: flex;
  flex-direction: column;
  gap: 1px;
  font-variant-numeric: tabular-nums;
}

.time-cell span {
  color: var(--ink-700);
  font-family: var(--mono);
  font-size: 8px;
}

.time-cell small {
  color: #969d92;
  font-family: var(--mono);
  font-size: 7px;
}

.empty-value {
  color: #a6aa9f;
  font-size: 8px;
}

.row-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 2px;
}

.text-action {
  height: 26px;
  padding: 0 5px;
  color: var(--muted-dark);
  font-size: 9px;
}

.text-action:hover {
  color: var(--ink-900);
}

.text-action--danger:hover {
  color: var(--red);
}

.row-actions :deep(.el-button.is-disabled) {
  color: #c2c4ba;
}

.table-wrap :deep(.is-current-member) {
  background: #faf7ef;
}

.directory-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 18px;
  border-top: 1px solid var(--line);
}

.directory-footer > span {
  color: #969c91;
  font-family: var(--mono);
  font-size: 7px;
}

.directory-empty {
  display: flex;
  min-height: 230px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.empty-mark {
  color: #c9c4b8;
  font-family: var(--serif);
  font-size: 28px;
}

.directory-empty h3 {
  margin: 0;
  color: var(--ink-700);
  font-family: var(--serif);
  font-size: 16px;
}

.directory-empty p {
  margin: 0;
  color: var(--muted);
  font-size: 9px;
}

.directory-empty :deep(.el-button) {
  margin-top: 5px;
  color: var(--accent);
  font-size: 9px;
}

/* ---------- 对话框 ---------- */
.dialog-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  padding: 20px 22px 16px;
  border-bottom: 1px solid var(--line);
}

.dialog-head span {
  color: #9a725e;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.dialog-head h2 {
  margin: 5px 0 0;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.025em;
}

.dialog-close {
  display: grid;
  width: 27px;
  height: 27px;
  place-items: center;
  color: var(--muted);
  background: transparent;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
}

.dialog-close:hover {
  color: var(--ink-900);
  background: #f0ebe0;
}

.dialog-body {
  padding: 19px 22px 16px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 16px;
}

.status-form-item {
  grid-column: 1 / -1;
}

.dialog-body :deep(.el-form-item) {
  margin-bottom: 14px;
}

.dialog-body :deep(.el-form-item__label) {
  padding-bottom: 4px;
  font-size: 9px;
}

.dialog-body :deep(.el-input__wrapper),
.dialog-body :deep(.el-select__wrapper) {
  min-height: 36px;
}

.dialog-note {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin: 4px 0 0;
  padding: 10px 11px;
  color: #8b8f84;
  background: #f2ede2;
  font-size: 8px;
  line-height: 1.65;
}

.dialog-note span {
  display: grid;
  width: 14px;
  height: 14px;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid #c9a28f;
  border-radius: 50%;
  color: var(--accent);
  font-family: var(--mono);
  font-size: 7px;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding: 13px 22px 17px;
  border-top: 1px solid var(--line);
}

.dialog-actions :deep(.el-button) {
  min-width: 90px;
  height: 36px;
  font-size: 10px;
}

@media (max-width: 1100px) {
  .page-heading h1 {
    font-size: 38px;
  }

  .stat-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .stat-cell:nth-child(3) {
    border-left: 0;
  }

  .stat-cell:nth-child(n + 3) {
    border-top: 1px solid var(--line);
  }
}

@media (max-width: 760px) {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 15px;
  }

  .page-heading h1 {
    font-size: 34px;
  }

  .directory-toolbar {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .toolbar-actions {
    width: 100%;
  }

  .member-search {
    flex: 1;
    width: auto;
  }

  .directory-footer {
    align-items: flex-start;
    flex-direction: column;
    gap: 7px;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .status-form-item {
    grid-column: auto;
  }
}
</style>
