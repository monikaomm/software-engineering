<template>
  <div class="page">

    <div class="page-header">
      <div>
        <h2>操作日志</h2>
        <p>谁、在哪个模块、做了什么、成没成功 —— 后端自动记录，不用手写埋点。</p>
      </div>

      <div class="header-actions">
        <button @click="exportCsv" :disabled="exporting">
          {{ exporting ? '正在导出…' : '导出 CSV' }}
        </button>
        <button class="delete-button" @click="clearAll">清空日志</button>
      </div>
    </div>


    <!-- 筛选 -->
    <div class="filter-card">
      <div class="filter-grid">

        <div class="form-item">
          <label for="log-keyword">关键字</label>
          <input
            id="log-keyword"
            v-model.trim="filters.keyword"
            type="text"
            placeholder="操作人 / 详情 / 对象"
            @keyup.enter="search"
          />
        </div>

        <div class="form-item">
          <label for="log-module">模块</label>
          <select id="log-module" v-model="filters.module" @change="search">
            <option value="">全部</option>
            <option v-for="name in options.modules" :key="name" :value="name">
              {{ name }}
            </option>
          </select>
        </div>

        <div class="form-item">
          <label for="log-action">动作</label>
          <select id="log-action" v-model="filters.action" @change="search">
            <option value="">全部</option>
            <option v-for="name in options.actions" :key="name" :value="name">
              {{ name }}
            </option>
          </select>
        </div>

        <div class="form-item">
          <label for="log-status">结果</label>
          <select id="log-status" v-model="filters.status" @change="search">
            <option value="">全部</option>
            <option value="success">成功</option>
            <option value="failed">失败</option>
          </select>
        </div>

        <div class="form-item">
          <label for="log-start">起始日期</label>
          <input id="log-start" v-model="filters.start" type="date" @change="search" />
        </div>

        <div class="form-item">
          <label for="log-end">结束日期</label>
          <input id="log-end" v-model="filters.end" type="date" @change="search" />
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
          日志
          <span class="count num">{{ total }}</span>
        </h3>

        <span>第 {{ page }} / {{ pageCount }} 页 · 点行展开详情</span>
      </div>

      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="col-time">时间</th>
              <th>操作人</th>
              <th>模块</th>
              <th>动作</th>
              <th>对象</th>
              <th>来源</th>
              <th class="col-ms">耗时</th>
              <th>结果</th>
            </tr>
          </thead>

          <tbody>
            <template v-for="row in items" :key="row.id">
              <tr class="log-row" @click="toggle(row.id)">
                <td class="cell-muted num">{{ formatTime(row.created_at) }}</td>

                <td class="cell-key">
                  {{ row.real_name || row.username || '—' }}
                  <span class="cell-muted">{{ row.username && row.real_name ? row.username : '' }}</span>
                </td>

                <td>{{ row.module }}</td>

                <td>
                  <span class="action-chip" :class="actionClass(row.action)">{{ row.action }}</span>
                </td>

                <td class="cell-muted">{{ row.target || '—' }}</td>
                <td class="cell-muted num">{{ row.ip || '—' }}</td>
                <td class="cell-muted num">{{ row.duration_ms }} ms</td>

                <td>
                  <span class="tag" :class="row.status === 'success' ? 'normal' : 'danger'">
                    {{ row.status === 'success' ? '成功' : '失败' }}
                  </span>
                </td>
              </tr>

              <tr v-if="expanded === row.id" class="detail-row">
                <td colspan="8">
                  <div class="detail">
                    <p><b>详情</b><span>{{ row.detail || '—' }}</span></p>
                    <p><b>角色</b><span>{{ row.role === 'admin' ? '管理员' : row.role || '—' }}</span></p>
                    <p><b>记录 ID</b><span class="num">{{ row.id }}</span></p>
                  </div>
                </td>
              </tr>
            </template>

            <tr v-if="!items.length">
              <td colspan="8" class="empty">
                还没有符合条件的日志
                <span class="empty-note">去新增一条成绩，回来刷新就能看到</span>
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

  </div>
</template>


<script setup>

import { computed, onMounted, reactive, ref } from 'vue'

import { api } from '../../api.js'
import Pager from '../../components/Pager.vue'

const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 15

const expanded = ref(null)
const exporting = ref(false)

const options = reactive({
  modules: [],
  actions: []
})

const filters = reactive({
  keyword: '',
  module: '',
  action: '',
  status: '',
  start: '',
  end: ''
})

const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))


function formatTime(value) {

  if (!value) return '—'

  return value.replace('T', ' ').slice(0, 19)

}


function actionClass(action) {

  if (action === '删除') return 'danger'
  if (action === '新增') return 'create'
  if (action === '修改') return 'update'
  if (action === '登录失败') return 'danger'

  return ''

}


function toggle(id) {
  expanded.value = expanded.value === id ? null : id
}


async function load() {

  try {

    const data = await api.get('/api/admin/logs', {
      page: page.value,
      page_size: pageSize,
      ...filters
    })

    items.value = data.items || []
    total.value = data.total || 0

    if (page.value > pageCount.value) {
      page.value = pageCount.value
      await load()
    }

  } catch (error) {

    window.alert(error.message || '日志加载失败。')

  }

}


async function loadOptions() {

  try {
    Object.assign(options, await api.get('/api/admin/logs/options'))
  } catch (error) {
    // 下拉选项拿不到不影响主列表
  }

}


async function search() {
  page.value = 1
  await load()
}


async function reset() {

  Object.assign(filters, {
    keyword: '',
    module: '',
    action: '',
    status: '',
    start: '',
    end: ''
  })

  page.value = 1

  await load()

}


function goPage(target) {
  page.value = target
  load()
}


async function clearAll() {

  if (!window.confirm('确定清空全部操作日志吗？这个操作不能撤销。')) {
    return
  }

  try {

    const data = await api.delete('/api/admin/logs/clear')

    window.alert(data?.message || '已清理。')

    page.value = 1

    await Promise.all([load(), loadOptions()])

  } catch (error) {

    window.alert(error.message || '清理失败。')

  }

}


/**
 * 导出当前筛选条件下的全部日志。
 * 后端单页最多 200 条，这里翻页取完再拼 CSV。
 */
async function exportCsv() {

  exporting.value = true

  try {

    const rows = []
    const batch = 200

    for (let current = 1; current <= 50; current += 1) {

      const data = await api.get('/api/admin/logs', {
        page: current,
        page_size: batch,
        ...filters
      })

      const chunk = data.items || []

      rows.push(...chunk)

      if (chunk.length < batch || rows.length >= (data.total || 0)) {
        break
      }

    }

    if (!rows.length) {
      window.alert('当前筛选没有可导出的日志。')
      return
    }

    const header = ['时间', '操作人', '登录名', '角色', '模块', '动作', '对象', '来源IP', '耗时(ms)', '结果', '详情']

    const lines = rows.map(row => [
      formatTime(row.created_at),
      row.real_name || '',
      row.username || '',
      row.role === 'admin' ? '管理员' : (row.role || ''),
      row.module,
      row.action,
      row.target || '',
      row.ip || '',
      row.duration_ms,
      row.status === 'success' ? '成功' : '失败',
      row.detail || ''
    ].map(cell => `"${String(cell).replace(/"/g, '""')}"`).join(','))

    const csv = '\ufeff' + [header.join(','), ...lines].join('\r\n')

    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8' })

    const link = document.createElement('a')

    link.href = URL.createObjectURL(blob)
    link.download = `操作日志-${new Date().toISOString().slice(0, 10)}.csv`

    link.click()

    setTimeout(() => URL.revokeObjectURL(link.href), 1000)

  } catch (error) {

    window.alert(error.message || '导出失败。')

  } finally {

    exporting.value = false

  }

}


onMounted(() => {
  load()
  loadOptions()
})

</script>


<style scoped>

.header-actions {
  display: flex;
  gap: 8px;
}

.count {
  margin-left: 8px;
  color: var(--ink-25);
  font-size: 12.5px;
  font-weight: 400;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px 22px;
  padding: 20px 22px 4px;
}

.col-time {
  width: 160px;
}

.col-ms {
  width: 84px;
  text-align: right;
}

.log-row {
  cursor: pointer;
}

.detail-row td {
  height: auto;
  padding: 0 14px 14px;
  background: var(--sheet-2);
}

.detail {
  display: grid;
  gap: 3px;
  padding: 12px 14px;

  border-left: 2px solid var(--rule);
  background: var(--sheet);
}

.detail p {
  display: grid;
  grid-template-columns: 76px 1fr;
  gap: 8px;
  margin: 0;
  font-size: 12.5px;
  line-height: 1.7;
}

.detail b {
  color: var(--ink-45);
  font-weight: 500;
}

.detail span {
  color: var(--ink-70);
  word-break: break-all;
  white-space: normal;
}


.action-chip {
  display: inline-block;
  padding: 1px 7px;

  border: 1px solid var(--rule);
  border-radius: 2px;

  font-size: 11.5px;
  color: var(--ink-70);
}

.action-chip.create {
  border-color: #cfd8cf;
  background: var(--pass-wash);
  color: var(--pass);
}

.action-chip.update {
  border-color: #e0d8c2;
  background: var(--watch-wash);
  color: var(--watch);
}

.action-chip.danger {
  border-color: #e2cfca;
  background: var(--risk-wash);
  color: var(--risk);
}


@media (max-width: 760px) {

  .header-actions {
    flex-wrap: wrap;
  }

}

</style>
