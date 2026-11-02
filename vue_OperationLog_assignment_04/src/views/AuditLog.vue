<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { RefreshLeft, Search, View } from '@element-plus/icons-vue'

import OperationTag from '@/components/OperationTag.vue'
import {
  AUDIT_PAGE_SIZES,
  AUDIT_SOURCES,
  OPERATION_ALL,
  OPERATION_META,
  OPERATION_OPTIONS,
  OPERATION_TYPES,
} from '@/constants/audit'
import { queryLogs } from '@/services/auditLogService'
import {
  formatDate,
  formatDateTime,
  formatRelativeTime,
  formatTime,
} from '@/utils/date'

const createInitialFilters = () => ({
  operator: '',
  type: OPERATION_ALL,
  timeRange: [],
})

const dateShortcuts = [
  {
    text: '今天',
    value: () => {
      const now = new Date()
      const start = new Date(now.getFullYear(), now.getMonth(), now.getDate())
      return [start, start]
    },
  },
  {
    text: '近 7 天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setDate(start.getDate() - 6)
      return [start, end]
    },
  },
  {
    text: '近 30 天',
    value: () => {
      const end = new Date()
      const start = new Date()
      start.setDate(start.getDate() - 29)
      return [start, end]
    },
  },
]

const filters = reactive(createInitialFilters())
const appliedFilters = reactive(createInitialFilters())

const loading = ref(false)
const logs = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(10)
const detailVisible = ref(false)
const detailLog = ref(null)

const overview = reactive({
  total: 0,
  today: 0,
  lastLogAt: null,
  byType: {
    LOGIN: 0,
    CREATE: 0,
    UPDATE: 0,
    DELETE: 0,
  },
})

const statCards = computed(() =>
  Object.values(OPERATION_TYPES).map((type, index) => ({
    type,
    index: String(index + 1).padStart(2, '0'),
    count: overview.byType[type] ?? 0,
    ...OPERATION_META[type],
  })),
)

const lastWriteText = computed(() =>
  overview.lastLogAt ? formatRelativeTime(overview.lastLogAt) : '暂无记录',
)

function normalizeTimeRange(range) {
  return Array.isArray(range) ? [...range] : []
}

async function fetchLogs() {
  loading.value = true
  try {
    const result = await queryLogs({
      operator: appliedFilters.operator,
      type: appliedFilters.type,
      startDate: appliedFilters.timeRange[0] ?? null,
      endDate: appliedFilters.timeRange[1] ?? null,
      page: page.value,
      pageSize: pageSize.value,
    })

    logs.value = result.list
    total.value = result.total
    Object.assign(overview, result.overview)
    Object.assign(overview.byType, result.overview.byType)
  } catch (error) {
    console.error('[audit] 日志查询失败', error)
    ElMessage.error('日志加载失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

async function applyFilters() {
  appliedFilters.operator = filters.operator.trim()
  appliedFilters.type = filters.type
  appliedFilters.timeRange = normalizeTimeRange(filters.timeRange)
  page.value = 1
  await fetchLogs()
}

async function resetFilters() {
  Object.assign(filters, createInitialFilters())
  Object.assign(appliedFilters, createInitialFilters())
  page.value = 1
  await fetchLogs()
}

async function handlePageChange(nextPage) {
  page.value = nextPage
  await fetchLogs()
}

async function handleSizeChange(nextSize) {
  pageSize.value = nextSize
  page.value = 1
  await fetchLogs()
}

function openDetail(log) {
  detailLog.value = { ...log }
  detailVisible.value = true
}

function rowNumber(index) {
  return String((page.value - 1) * pageSize.value + index + 1).padStart(2, '0')
}

function sourceLabel(source) {
  return AUDIT_SOURCES[source] || '系统写入'
}

function operatorInitial(log) {
  return log.operatorName?.slice(0, 1) || log.operatorAccount?.slice(0, 1) || '·'
}

onMounted(fetchLogs)
</script>

<template>
  <div class="audit-page">
    <section class="page-heading">
      <div class="heading-copy">
        <p class="eyebrow"><span></span>AUDIT TRAIL / 只读台账</p>
        <div class="title-line">
          <h1>操作日志</h1>
          <span class="readonly-stamp"><i></i>READ ONLY</span>
        </div>
        <p class="page-lead">
          登录与成员变更的每一次成功操作，都在这里留下不可编辑的记录。 先筛选，再查阅，追溯发生在什么时间、由谁完成。
        </p>
      </div>

      <div class="header-totals">
        <div class="header-total">
          <span>累计记录 <small>TOTAL ENTRIES</small></span>
          <strong>{{ overview.total }}</strong>
        </div>
        <div class="header-total header-total--today">
          <span>今日写入 <small>LAST WRITE · {{ lastWriteText }}</small></span>
          <strong>{{ overview.today }}</strong>
        </div>
      </div>
    </section>

    <section class="type-summary" aria-label="操作类型统计">
      <article
        v-for="card in statCards"
        :key="card.type"
        class="type-card"
        :class="`type-card--${card.tone}`"
      >
        <span class="type-index">{{ card.index }}</span>
        <div class="type-main">
          <span>{{ card.label }}</span>
          <strong>{{ card.count }}</strong>
        </div>
        <small>{{ card.hint }}</small>
      </article>
    </section>

    <section class="filter-panel" aria-labelledby="filter-title">
      <header class="section-heading">
        <div class="section-title">
          <span class="section-index">01</span>
          <h2 id="filter-title">筛选查询</h2>
        </div>
        <span class="section-en">FILTER / QUERY</span>
      </header>

      <div class="filter-grid">
        <div class="filter-field">
          <label for="log-operator">操作人 <span>OPERATOR</span></label>
          <el-input
            id="log-operator"
            v-model="filters.operator"
            placeholder="按登录账号模糊筛选"
            :prefix-icon="Search"
            clearable
            @keyup.enter="applyFilters"
          />
        </div>

        <div class="filter-field">
          <label for="log-type">操作类型 <span>TYPE</span></label>
          <el-select id="log-type" v-model="filters.type" style="width: 100%">
            <el-option
              v-for="option in OPERATION_OPTIONS"
              :key="option.value"
              :label="option.label"
              :value="option.value"
            />
          </el-select>
        </div>

        <div class="filter-field filter-field--date">
          <label for="log-range">
            时间范围
            <span>TIME RANGE</span>
          </label>
          <el-date-picker
            id="log-range"
            v-model="filters.timeRange"
            type="daterange"
            value-format="YYYY-MM-DD"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            unlink-panels
            :shortcuts="dateShortcuts"
            style="width: 100%"
          />
          <small class="filter-hint">起止日期均包含当天</small>
        </div>

        <div class="filter-actions">
          <el-button class="query-button" type="primary" :loading="loading" @click="applyFilters">
            <el-icon v-if="!loading"><Search /></el-icon>
            查询
          </el-button>
          <el-button class="reset-button" :disabled="loading" @click="resetFilters">
            <el-icon><RefreshLeft /></el-icon>
            重置
          </el-button>
        </div>
      </div>
    </section>

    <section class="ledger-panel" aria-labelledby="ledger-title">
      <header class="ledger-heading">
        <div class="section-title">
          <span class="section-index">02</span>
          <h2 id="ledger-title">日志台账</h2>
          <span class="ledger-count">共 {{ total }} 条</span>
        </div>

        <div class="ledger-meta">
          <span class="readonly-inline"><i></i>仅查看</span>
          <span>按操作时间倒序</span>
          <span class="table-scroll-hint">左右滑动查看全部列 →</span>
        </div>
      </header>

      <div class="table-wrap">
        <el-table
          v-loading="loading"
          :data="logs"
          row-key="id"
          element-loading-text="正在调阅日志台账..."
          element-loading-background="rgba(248, 244, 234, 0.84)"
        >
          <el-table-column type="index" label="#" width="54" :index="rowNumber" />

          <el-table-column label="操作人" min-width="160">
            <template #default="{ row }">
              <div class="operator-cell">
                <span class="operator-avatar">{{ operatorInitial(row) }}</span>
                <div class="operator-copy">
                  <strong>{{ row.operatorName || '未知用户' }}</strong>
                  <span>{{ row.operatorAccount }}</span>
                </div>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="操作类型" width="100">
            <template #default="{ row }">
              <OperationTag :type="row.type" />
            </template>
          </el-table-column>

          <el-table-column label="操作描述" min-width="250">
            <template #default="{ row }">
              <span class="log-description">{{ row.description }}</span>
            </template>
          </el-table-column>

          <el-table-column label="操作对象" min-width="160">
            <template #default="{ row }">
              <div class="object-cell">
                <strong>{{ row.objectName }}</strong>
                <span>{{ row.objectId }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="操作时间" width="150">
            <template #default="{ row }">
              <div class="time-cell">
                <span>{{ formatDate(row.timestamp) }}</span>
                <small>{{ formatTime(row.timestamp) }}</small>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="IP 地址" width="118">
            <template #default="{ row }">
              <span class="ip-cell"><i></i>{{ row.clientIp }}</span>
            </template>
          </el-table-column>

          <el-table-column label="详情" width="72" align="right">
            <template #default="{ row }">
              <el-button class="detail-button" text @click="openDetail(row)">
                详情
                <el-icon><View /></el-icon>
              </el-button>
            </template>
          </el-table-column>

          <template #empty>
            <div class="empty-ledger">
              <span class="empty-index">00</span>
              <h3>没有匹配的操作记录</h3>
              <p>调整操作人、操作类型或时间范围后再查询。</p>
              <button type="button" class="empty-reset" @click="resetFilters">
                恢复初始筛选
              </button>
            </div>
          </template>
        </el-table>
      </div>

      <footer class="ledger-footer">
        <span class="ledger-summary">
          显示 {{ logs.length }} / {{ total }} 条
          <i></i>
          日志不可编辑、不可删除
        </span>

        <el-pagination
          :current-page="page"
          :page-size="pageSize"
          :page-sizes="AUDIT_PAGE_SIZES"
          :total="total"
          layout="sizes, prev, pager, next"
          @current-change="handlePageChange"
          @size-change="handleSizeChange"
        />
      </footer>
    </section>

    <el-dialog
      v-model="detailVisible"
      width="620px"
      class="audit-detail-dialog"
      append-to-body
      :show-close="false"
    >
      <template #header>
        <div class="detail-header">
          <div>
            <span>LOG ENTRY / 审计条目</span>
            <p>{{ detailLog?.id }}</p>
          </div>
          <button class="detail-close" type="button" aria-label="关闭详情" @click="detailVisible = false">
            ×
          </button>
        </div>
      </template>

      <div v-if="detailLog" class="detail-body">
        <div class="detail-status-row">
          <OperationTag :type="detailLog.type" />
          <span>{{ formatDateTime(detailLog.timestamp) }}</span>
        </div>

        <h2>{{ detailLog.description }}</h2>

        <dl class="detail-grid">
          <div>
            <dt>操作人账号</dt>
            <dd>{{ detailLog.operatorAccount }}</dd>
          </div>
          <div>
            <dt>操作人姓名</dt>
            <dd>{{ detailLog.operatorName }}</dd>
          </div>
          <div>
            <dt>操作类型</dt>
            <dd>{{ OPERATION_META[detailLog.type]?.label }}</dd>
          </div>
          <div>
            <dt>操作来源</dt>
            <dd>{{ sourceLabel(detailLog.source) }}</dd>
          </div>
          <div>
            <dt>操作对象</dt>
            <dd>
              {{ detailLog.objectName }}
              <small>{{ detailLog.objectId }}</small>
            </dd>
          </div>
          <div>
            <dt>客户端 IP</dt>
            <dd class="mono">{{ detailLog.clientIp }}</dd>
          </div>
          <div class="detail-grid-wide">
            <dt>操作时间</dt>
            <dd>{{ formatDateTime(detailLog.timestamp) }}</dd>
          </div>
          <div class="detail-grid-wide">
            <dt>记录编号</dt>
            <dd class="mono">{{ detailLog.id }}</dd>
          </div>
        </dl>

        <div class="detail-readonly">
          <span>READ ONLY</span>
          该记录为审计日志，仅支持查看，不允许编辑或删除。
        </div>
      </div>

      <template #footer>
        <div class="detail-actions">
          <span>审计记录 · 不可篡改</span>
          <el-button type="primary" @click="detailVisible = false">关闭</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.audit-page {
  width: 100%;
}

.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  margin-bottom: 23px;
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

.title-line {
  display: flex;
  align-items: center;
  gap: 14px;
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

.readonly-stamp {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 20px;
  padding: 0 7px;
  color: #9a5942;
  border: 1px solid #d7a791;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.08em;
}

.readonly-stamp i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--accent);
}

.page-lead {
  max-width: 690px;
  margin: 9px 0 0;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.8;
}

.header-totals {
  display: flex;
  flex: 0 0 auto;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.header-total {
  min-width: 112px;
  padding: 9px 15px;
  border-left: 1px solid var(--line);
}

.header-total:first-child {
  border-left: 0;
}

.header-total span {
  display: flex;
  flex-direction: column;
  gap: 1px;
  color: var(--muted);
  font-size: 8px;
  line-height: 1.5;
}

.header-total small {
  color: #a2a69b;
  font-family: var(--mono);
  font-size: 5.5px;
  letter-spacing: 0.06em;
  white-space: nowrap;
}

.header-total strong {
  display: block;
  margin-top: 3px;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 30px;
  font-weight: 700;
  line-height: 0.95;
}

.header-total--today strong {
  color: var(--accent);
}

.type-summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 9px;
  margin-bottom: 18px;
}

.type-card {
  position: relative;
  display: flex;
  min-height: 76px;
  align-items: center;
  gap: 11px;
  padding: 12px 15px;
  border: 1px solid var(--line);
  border-top: 2px solid var(--line-strong);
  background: var(--surface);
}

.type-card--login {
  border-top-color: var(--blue);
}

.type-card--create {
  border-top-color: var(--green);
}

.type-card--update {
  border-top-color: var(--orange);
}

.type-card--delete {
  border-top-color: var(--red);
}

.type-index {
  align-self: flex-start;
  color: #a4a79b;
  font-family: var(--mono);
  font-size: 7px;
}

.type-main {
  display: flex;
  flex: 1;
  align-items: flex-end;
  justify-content: space-between;
  gap: 8px;
}

.type-main > span {
  color: var(--muted-dark);
  font-size: 10px;
  font-weight: 600;
}

.type-main strong {
  color: var(--ink-800);
  font-family: var(--serif);
  font-size: 27px;
  font-weight: 700;
  line-height: 1;
}

.type-card > small {
  position: absolute;
  right: 15px;
  bottom: 9px;
  color: #a4a79b;
  font-size: 6.5px;
}

.filter-panel,
.ledger-panel {
  border: 1px solid var(--line);
  background: var(--surface);
}

.filter-panel {
  margin-bottom: 18px;
}

.section-heading,
.ledger-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--line);
}

.section-title {
  display: flex;
  align-items: center;
  gap: 9px;
}

.section-index {
  color: var(--accent);
  font-family: var(--mono);
  font-size: 7px;
}

.section-title h2 {
  margin: 0;
  color: var(--ink-800);
  font-family: var(--serif);
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.section-en,
.ledger-meta {
  color: #9ca095;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.09em;
}

.filter-grid {
  display: grid;
  grid-template-columns: minmax(180px, 1.1fr) minmax(150px, 0.72fr) minmax(260px, 1.32fr) auto;
  gap: 17px;
  align-items: end;
  padding: 16px 18px 17px;
}

.filter-field {
  min-width: 0;
}

.filter-field label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
  color: var(--ink-700);
  font-size: 9px;
  font-weight: 700;
}

.filter-field label span {
  color: #a3a59a;
  font-family: var(--mono);
  font-size: 5.5px;
  font-weight: 400;
  letter-spacing: 0.07em;
}

.filter-field--date {
  position: relative;
}

.filter-hint {
  display: block;
  margin-top: 4px;
  color: #a0a397;
  font-size: 7px;
}

.filter-actions {
  display: flex;
  gap: 7px;
  padding-bottom: 17px;
}

.query-button,
.reset-button {
  height: 34px;
  padding: 0 14px;
  font-size: 9px;
}

.query-button :deep(.el-icon) {
  margin-right: 3px;
}

.reset-button {
  color: var(--muted-dark);
}

.ledger-heading {
  align-items: baseline;
}

.ledger-heading .section-title {
  gap: 9px;
}

.ledger-count {
  margin-left: 5px;
  color: #9da095;
  font-family: var(--mono);
  font-size: 7px;
}

.ledger-meta {
  display: flex;
  align-items: center;
  gap: 13px;
}

.readonly-inline {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #7a8478;
}

.readonly-inline i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--green);
}

.table-scroll-hint {
  display: none;
  color: #a07761;
}

.table-wrap {
  width: 100%;
  overflow-x: auto;
}

.table-wrap :deep(.el-table) {
  min-width: 1060px;
}

.table-wrap :deep(.el-table__body tr:last-child td.el-table__cell) {
  border-bottom: 0;
}

.operator-cell {
  display: flex;
  align-items: center;
  gap: 9px;
}

.operator-avatar {
  display: grid;
  width: 28px;
  height: 28px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--ink-800);
  background: #eee7d8;
  font-family: var(--serif);
  font-size: 12px;
  font-weight: 700;
}

.operator-copy,
.object-cell,
.time-cell {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 1px;
}

.operator-copy strong,
.object-cell strong {
  overflow: hidden;
  color: var(--ink-700);
  font-size: 11.5px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.operator-copy span,
.object-cell span {
  overflow: hidden;
  color: #969c91;
  font-family: var(--mono);
  font-size: 7.5px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.log-description {
  display: block;
  color: var(--ink-700);
  font-size: 11px;
  line-height: 1.6;
}

.time-cell {
  font-variant-numeric: tabular-nums;
}

.time-cell span {
  color: var(--ink-700);
  font-family: var(--mono);
  font-size: 8.5px;
}

.time-cell small {
  color: #969c91;
  font-family: var(--mono);
  font-size: 7.5px;
}

.ip-cell {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #778377;
  font-family: var(--mono);
  font-size: 8.5px;
}

.ip-cell i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #9eaa9b;
}

.detail-button {
  height: 25px;
  padding: 0 4px;
  color: var(--muted-dark);
  font-size: 9px;
}

.detail-button:hover {
  color: var(--accent);
}

.detail-button :deep(.el-icon) {
  margin-left: 2px;
  font-size: 11px;
}

.ledger-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 18px;
  border-top: 1px solid var(--line);
}

.ledger-summary {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #969c91;
  font-family: var(--mono);
  font-size: 7px;
}

.ledger-summary i {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: #b7b9ae;
}

.empty-ledger {
  display: flex;
  min-height: 275px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
}

.empty-index {
  color: #c8c3b6;
  font-family: var(--mono);
  font-size: 9px;
  letter-spacing: 0.08em;
}

.empty-ledger h3 {
  margin: 0;
  color: var(--ink-700);
  font-family: var(--serif);
  font-size: 18px;
  font-weight: 700;
}

.empty-ledger p {
  margin: 0;
  color: var(--muted);
  font-size: 9px;
}

.empty-reset {
  margin-top: 6px;
  padding: 0;
  color: var(--accent);
  background: transparent;
  font-size: 9px;
  cursor: pointer;
}

.empty-reset:hover {
  text-decoration: underline;
  text-underline-offset: 3px;
}

/* ---------- 详情弹窗 ---------- */
.detail-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  padding: 20px 22px 15px;
  border-bottom: 1px solid var(--line);
}

.detail-header span {
  color: #9a725e;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.detail-header p {
  margin: 5px 0 0;
  color: #9ca095;
  font-family: var(--mono);
  font-size: 7px;
}

.detail-close {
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

.detail-close:hover {
  color: var(--ink-900);
  background: #f0ebe0;
}

.detail-body {
  padding: 18px 22px 17px;
}

.detail-status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.detail-status-row > span {
  color: #989d92;
  font-family: var(--mono);
  font-size: 7px;
}

.detail-body > h2 {
  margin: 14px 0 20px;
  color: var(--ink-900);
  font-family: var(--serif);
  font-size: 24px;
  font-weight: 700;
  line-height: 1.45;
  letter-spacing: -0.02em;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  margin: 0;
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}

.detail-grid > div {
  min-width: 0;
  padding: 10px 12px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.detail-grid-wide {
  grid-column: 1 / -1;
}

.detail-grid dt {
  color: #a0a398;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.06em;
}

.detail-grid dd {
  margin: 3px 0 0;
  color: var(--ink-700);
  font-size: 10px;
  line-height: 1.55;
  word-break: break-all;
}

.detail-grid dd small {
  display: block;
  margin-top: 1px;
  color: #989d92;
  font-family: var(--mono);
  font-size: 7px;
}

.detail-grid .mono {
  font-family: var(--mono);
  font-size: 8px;
}

.detail-readonly {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-top: 15px;
  padding: 10px 12px;
  color: #8c9086;
  background: #f2ede2;
  font-size: 8px;
  line-height: 1.6;
}

.detail-readonly span {
  flex: 0 0 auto;
  color: var(--accent);
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.07em;
}

.detail-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 22px 16px;
  border-top: 1px solid var(--line);
}

.detail-actions > span {
  color: #a0a398;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.06em;
}

.detail-actions :deep(.el-button) {
  min-width: 78px;
  height: 34px;
  font-size: 9px;
}

@media (max-width: 1150px) {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 16px;
  }

  .header-totals {
    width: 100%;
  }

  .header-total {
    flex: 1;
  }

  .filter-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .filter-actions {
    align-items: flex-end;
    padding-bottom: 17px;
  }

  .table-scroll-hint {
    display: inline;
  }
}

@media (max-width: 760px) {
  .page-heading h1 {
    font-size: 34px;
  }

  .title-line {
    align-items: flex-start;
    flex-direction: column;
    gap: 7px;
  }

  .type-summary {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .filter-grid {
    grid-template-columns: 1fr;
    gap: 13px;
  }

  .filter-actions {
    padding-bottom: 0;
  }

  .query-button,
  .reset-button {
    flex: 1;
  }

  .ledger-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 7px;
  }

  .ledger-footer {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .ledger-summary {
    flex-wrap: wrap;
  }

  .detail-grid {
    grid-template-columns: 1fr;
  }

  .detail-grid-wide {
    grid-column: auto;
  }

  .detail-actions {
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }
}
</style>
