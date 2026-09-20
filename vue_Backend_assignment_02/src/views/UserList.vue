<script setup>
import { computed, onMounted, ref } from 'vue'

import { deleteUser, fetchUserList } from '@/api/user'

// ========================
// 列表状态
// ========================

const list = ref([])          // 当前页数据
const total = ref(0)          // 符合筛选条件的总条数
const page = ref(1)           // 当前页码

const usernameInput = ref('') // 输入框里的内容
const appliedName = ref('')   // 真正生效的筛选词（点"查询"才生效）

const loading = ref(false)
const errorMsg = ref('')
const successMsg = ref('')

const PAGE_SIZE = 5

// 总页数：没有数据时也算 1 页，避免出现"第 1 / 0 页"
const totalPages = computed(() =>
  Math.max(1, Math.ceil(total.value / PAGE_SIZE))
)

// 上一页 / 下一页按钮是否可用
const canPrev = computed(() => page.value > 1 && !loading.value)
const canNext = computed(() => page.value < totalPages.value && !loading.value)

// ========================
// 拉数据
// ========================

async function loadUsers() {

  loading.value = true
  errorMsg.value = ''

  try {

    const result = await fetchUserList({
      username: appliedName.value,
      page: page.value,
      pageSize: PAGE_SIZE
    })

    if (result.code === 200) {
      list.value = result.data.list
      total.value = result.data.total
    } else {
      errorMsg.value = result.message || '查询失败'
      list.value = []
      total.value = 0
    }

  } catch (error) {

    errorMsg.value = error.message || '请求失败，请重试'
    list.value = []
    total.value = 0
  }

  loading.value = false

  // 页码越界：比如把最后一页的数据删空了，就退到有效页码重新取一次。
  // （不加这个判断，删完最后一条会停在空白页上）
  if (page.value > totalPages.value) {
    page.value = totalPages.value
    await loadUsers()
  }
}

// ========================
// 查询 / 重置
// ========================

function handleSearch() {
  appliedName.value = usernameInput.value.trim()
  page.value = 1          // 换了筛选条件必须回到第 1 页
  successMsg.value = ''
  loadUsers()
}

function handleReset() {
  usernameInput.value = ''
  appliedName.value = ''
  page.value = 1
  successMsg.value = ''
  errorMsg.value = ''
  loadUsers()
}

// ========================
// 分页
// ========================

function goPrev() {
  if (!canPrev.value) return
  page.value -= 1
  successMsg.value = ''
  loadUsers()
}

function goNext() {
  if (!canNext.value) return
  page.value += 1
  successMsg.value = ''
  loadUsers()
}

// ========================
// 删除
// ========================

async function handleDelete(user) {

  const confirmed = window.confirm(
    `确定要删除用户「${user.username}」吗？删除后不可恢复。`
  )

  if (!confirmed) {
    return
  }

  successMsg.value = ''
  errorMsg.value = ''

  try {

    const result = await deleteUser(user.id)

    if (result.code === 200) {
      successMsg.value = `已删除用户「${user.username}」`
      await loadUsers()
    } else {
      errorMsg.value = result.message || '删除失败'
    }

  } catch (error) {
    errorMsg.value = error.message || '删除失败，请重试'
  }
}

onMounted(loadUsers)
</script>

<template>
  <section class="user-page">

    <!-- ========================
         查询区
         ======================== -->
    <div class="toolbar">

      <div class="toolbar-left">
        <input
          v-model="usernameInput"
          class="search-input"
          type="text"
          placeholder="请输入用户名，如 zhangsan"
          @keyup.enter="handleSearch"
        >

        <button
          class="btn btn-primary"
          :disabled="loading"
          @click="handleSearch"
        >
          查询
        </button>

        <button
          class="btn btn-ghost"
          :disabled="loading"
          @click="handleReset"
        >
          重置
        </button>
      </div>

      <span class="toolbar-total">
        共 {{ total }} 条记录
        <template v-if="appliedName">
          （用户名包含「{{ appliedName }}」）
        </template>
      </span>
    </div>

    <!-- 操作结果提示 -->
    <p
      v-if="errorMsg"
      class="message is-error"
    >
      {{ errorMsg }}
    </p>

    <p
      v-if="successMsg"
      class="message is-success"
    >
      {{ successMsg }}
    </p>

    <!-- ========================
         表格
         ======================== -->
    <div class="table-wrap">
      <table class="user-table">

        <thead>
          <tr>
            <th class="col-index">序号</th>
            <th class="col-id">ID</th>
            <th>用户名</th>
            <th>手机号</th>
            <th>邮箱</th>
            <th class="col-status">账号状态</th>
            <th class="col-time">创建时间</th>
            <th class="col-action">操作</th>
          </tr>
        </thead>

        <tbody>

          <tr
            v-for="(user, index) in list"
            :key="user.id"
          >
            <!-- 序号要跨页连续：第 2 页从 6 开始，而不是从 1 开始 -->
            <td class="col-index num">
              {{ (page - 1) * PAGE_SIZE + index + 1 }}
            </td>

            <td class="col-id num">
              {{ user.id }}
            </td>

            <td class="cell-key">
              {{ user.username }}
            </td>

            <td class="num">
              {{ user.phone }}
            </td>

            <td class="cell-muted">
              {{ user.email }}
            </td>

            <td class="col-status">
              <span
                class="status"
                :class="user.status === 1 ? 'is-on' : 'is-off'"
              >
                {{ user.status === 1 ? '正常' : '禁用' }}
              </span>
            </td>

            <td class="col-time num">
              {{ user.createTime }}
            </td>

            <td class="col-action">
              <button
                class="btn btn-danger"
                @click="handleDelete(user)"
              >
                删除
              </button>
            </td>
          </tr>

          <!-- 空状态 -->
          <tr v-if="!loading && list.length === 0">
            <td
              colspan="8"
              class="empty"
            >
              没有符合条件的用户
            </td>
          </tr>

          <!-- 加载状态 -->
          <tr v-if="loading">
            <td
              colspan="8"
              class="empty"
            >
              加载中 ...
            </td>
          </tr>

        </tbody>
      </table>
    </div>

    <!-- ========================
         分页
         ======================== -->
    <div class="pager">

      <button
        class="btn btn-ghost"
        :disabled="!canPrev"
        @click="goPrev"
      >
        上一页
      </button>

      <span class="pager-info">
        第 {{ page }} / {{ totalPages }} 页
        <span class="pager-size">（每页 {{ PAGE_SIZE }} 条）</span>
      </span>

      <button
        class="btn btn-ghost"
        :disabled="!canNext"
        @click="goNext"
      >
        下一页
      </button>

    </div>

  </section>
</template>

<style scoped>
.user-page {
  background: #ffffff;
  border: 1px solid #e6eaf2;
  border-radius: 10px;
  padding: 18px 20px 20px;
  box-shadow: 0 1px 3px rgba(16, 24, 40, 0.04);
}

/* =========================
   查询区
   ========================= */

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 9px;
}

.search-input {
  width: 230px;
  padding: 8px 11px;

  border: 1px solid #d7dde8;
  border-radius: 7px;

  font-size: 13.5px;
  color: #1f2937;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.search-input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.13);
}

.toolbar-total {
  font-size: 13px;
  color: #6b7280;
}

/* =========================
   按钮
   ========================= */

.btn {
  padding: 8px 15px;
  border-radius: 7px;
  border: 1px solid transparent;

  font-size: 13.5px;
  cursor: pointer;
  transition: background 0.2s, border-color 0.2s, color 0.2s;
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.btn-primary {
  background: #3b82f6;
  color: #ffffff;
}

.btn-primary:not(:disabled):hover {
  background: #2f73e0;
}

.btn-ghost {
  background: #ffffff;
  border-color: #d7dde8;
  color: #374151;
}

.btn-ghost:not(:disabled):hover {
  border-color: #9aa6b8;
  color: #111827;
}

.btn-danger {
  padding: 6px 12px;
  background: #ffffff;
  border-color: #f0b4b4;
  color: #d02b2b;
  font-size: 13px;
}

.btn-danger:hover {
  background: #fdf1f1;
  border-color: #e08585;
}

/* =========================
   提示信息
   ========================= */

.message {
  margin: 0 0 12px;
  padding: 9px 12px;
  border-radius: 7px;
  font-size: 13px;
}

.message.is-error {
  background: #fdf1f1;
  border: 1px solid #f3c9c9;
  color: #b91c1c;
}

.message.is-success {
  background: #eefaf1;
  border: 1px solid #c3e8cf;
  color: #15803d;
}

/* =========================
   表格
   ========================= */

.table-wrap {
  overflow-x: auto;
  border: 1px solid #e6eaf2;
  border-radius: 8px;
}

.user-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}

.user-table th {
  padding: 11px 12px;

  background: #f7f9fc;
  border-bottom: 1px solid #e6eaf2;

  text-align: left;
  font-weight: 600;
  color: #374151;
  white-space: nowrap;
}

.user-table td {
  padding: 11px 12px;
  border-bottom: 1px solid #eef1f6;
  color: #1f2937;
}

.user-table tbody tr:last-child td {
  border-bottom: none;
}

.user-table tbody tr:hover td {
  background: #fafbfe;
}

.cell-key {
  font-weight: 600;
}

.cell-muted {
  color: #6b7280;
}

.num {
  font-variant-numeric: tabular-nums;
}

.col-index {
  width: 62px;
}

.col-id {
  width: 62px;
}

.col-status {
  width: 96px;
}

.col-time {
  width: 118px;
}

.col-action {
  width: 88px;
}

.empty {
  padding: 26px 12px;
  text-align: center;
  color: #9aa3b2;
}

/* 状态标记 */
.status {
  display: inline-block;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 12.5px;
}

.status.is-on {
  background: #eefaf1;
  color: #15803d;
}

.status.is-off {
  background: #f4f5f7;
  color: #6b7280;
}

/* =========================
   分页
   ========================= */

.pager {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;

  margin-top: 16px;
}

.pager-info {
  font-size: 13.5px;
  color: #374151;
}

.pager-size {
  color: #9aa3b2;
  font-size: 12.5px;
}
</style>
