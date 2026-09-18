<template>
  <div class="page">
    <div class="page-header">
      <div>
        <h2>成绩预警</h2>
        <p>把低分和不及格的成绩集中列出来，方便逐条跟进。</p>
      </div>

      <button class="generate-btn" @click="generateWarnings">
        重新生成预警
      </button>
    </div>

    <!-- 班级 / 科目筛选 -->
    <div class="filter-card">
      <div class="filter-grid">

        <div class="filter-item">
          <label for="wn-class">班级</label>

          <select
            id="wn-class"
            v-model="selectedClassId"
            @change="loadWarnings"
          >
            <option :value="null">全部班级</option>

            <option
              v-for="item in classes"
              :key="item.id"
              :value="item.id"
            >
              {{ item.class_name }}
            </option>
          </select>
        </div>


        <div class="filter-item">
          <label for="wn-subject">科目</label>

          <select
            id="wn-subject"
            v-model="selectedSubjectId"
            @change="loadWarnings"
          >
            <option :value="null">全部科目</option>

            <option
              v-for="item in subjects"
              :key="item.id"
              :value="item.id"
            >
              {{ item.subject_name }}
            </option>
          </select>
        </div>

      </div>


      <div class="filter-actions">
        <button
          class="reset-button"
          @click="selectedClassId = null; selectedSubjectId = null; keyword = ''; loadWarnings()"
        >
          重置
        </button>
      </div>
    </div>

    <!-- 统计 -->
    <div class="summary">
      <div class="summary-card">
        <div class="summary-title">预警总数</div>
        <div class="summary-number num">{{ warnings.length }}</div>
      </div>

      <div class="summary-card danger">
        <div class="summary-title">低分预警</div>
        <div class="summary-number num">{{ lowScoreCount }}</div>
      </div>

      <div class="summary-card warning">
        <div class="summary-title">不及格预警</div>
        <div class="summary-number num">{{ failCount }}</div>
      </div>
    </div>

    <!-- 提示信息 -->
    <div v-if="message" class="message">
      {{ message }}
    </div>

    <!-- 预警列表 -->
    <div class="table-card">
      <div class="table-title">
        <h3>异常成绩</h3>

        <div class="table-tools">
          <input
            v-model="keyword"
            type="text"
            class="student-search"
            placeholder="搜姓名 / 学号"
          />

          <span>
            共 {{ visibleWarnings.length }} 条记录
            <template v-if="keyword.trim()">
              （全部 {{ warnings.length }} 条）
            </template>
          </span>
        </div>
      </div>

      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="col-index">序号</th>
              <th>学生</th>
              <th>学号</th>
              <th>班级</th>
              <th>科目</th>
              <th class="col-num">成绩</th>
              <th>预警类型</th>
              <th class="col-msg">说明</th>
              <th>时间</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="(item, index) in pagedWarnings" :key="item.id">
              <td class="col-index cell-muted num">{{ index + 1 }}</td>

              <td class="cell-key">{{ item.student_name }}</td>

              <td class="num cell-muted">{{ item.student_no }}</td>

              <td>{{ item.class_name }}</td>

              <td>{{ item.subject_name }}</td>

              <td class="col-num">
                <span
                  class="score num"
                  :class="{
                    'danger-score': item.warning_type === '低分预警',
                    'warning-score': item.warning_type === '不及格预警'
                  }"
                >
                  {{ item.score }}
                </span>
              </td>

              <td>
                <span
                  class="warning-tag"
                  :class="{
                    'danger-tag': item.warning_type === '低分预警',
                    'warning-tag-style': item.warning_type === '不及格预警'
                  }"
                >
                  {{ item.warning_type }}
                </span>
              </td>

              <td class="col-msg">{{ item.warning_message }}</td>

              <td class="cell-muted">{{ formatTime(item.created_at) }}</td>
            </tr>

            <tr v-if="visibleWarnings.length === 0">
              <td colspan="9" class="empty">
                <template v-if="keyword.trim()">
                  没有匹配「{{ keyword.trim() }}」的预警记录
                  <span class="empty-note">按姓名或学号搜索，例如「李思远」或「20260101」</span>
                </template>

                <template v-else>
                  目前没有需要预警的成绩
                  <span class="empty-note">录入新成绩后，点右上角重新生成</span>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <Pager
        v-model:page="page"
        :total="visibleWarnings.length"
        :page-size="PAGE_SIZE"
      />
    </div>
  </div>
</template>


<script setup>
import { ref, computed, watch, onMounted } from 'vue'

import Pager from '../components/Pager.vue'


// 每页条数（全校预警上千条）
const PAGE_SIZE = 50


const warnings = ref([])
const message = ref('')

const classes = ref([])
const subjects = ref([])

// 班级 / 科目筛选走后端（接口本来就支持这两个参数）
const selectedClassId = ref(null)
const selectedSubjectId = ref(null)

// 按姓名 / 学号搜索（本地过滤）
const keyword = ref('')

const page = ref(1)


const visibleWarnings = computed(() => {

  const key = keyword.value.trim().toLowerCase()

  if (!key) {
    return warnings.value
  }

  return warnings.value.filter(
    item =>

      String(item.student_name || '')
        .toLowerCase()
        .includes(key) ||

      String(item.student_no || '')
        .toLowerCase()
        .includes(key)
  )

})


const pagedWarnings = computed(() => {

  const start = (page.value - 1) * PAGE_SIZE

  return visibleWarnings.value.slice(start, start + PAGE_SIZE)

})


// 搜索或筛选变化后回到第一页
watch(visibleWarnings, () => {
  page.value = 1
})

const lowScoreCount = computed(() => {
  return warnings.value.filter(
    item => item.warning_type === '低分预警'
  ).length
})

const failCount = computed(() => {
  return warnings.value.filter(
    item => item.warning_type === '不及格预警'
  ).length
})

// 获取班级 / 科目（筛选下拉用）
async function loadOptions() {
  try {
    const [classRes, subjectRes] = await Promise.all([
      fetch('http://127.0.0.1:8000/api/classes'),
      fetch('http://127.0.0.1:8000/api/subjects')
    ])

    classes.value = await classRes.json()
    subjects.value = await subjectRes.json()
  } catch (error) {
    console.error(error)
  }
}

// 获取预警列表
async function loadWarnings() {
  try {
    const params = []

    if (selectedClassId.value !== null) {
      params.push(`class_id=${selectedClassId.value}`)
    }

    if (selectedSubjectId.value !== null) {
      params.push(`subject_id=${selectedSubjectId.value}`)
    }

    const url =
      'http://127.0.0.1:8000/api/warnings' +
      (params.length > 0 ? '?' + params.join('&') : '')

    const response = await fetch(url)

    const data = await response.json()

    if (Array.isArray(data)) {
      warnings.value = data
    } else {
      warnings.value = []
    }

    page.value = 1
  } catch (error) {
    console.error(error)
    message.value = '获取成绩预警失败，请检查后端是否启动。'
  }
}

// 重新生成预警
async function generateWarnings() {
  try {
    message.value = '正在重新生成预警...'

    const response = await fetch(
      'http://127.0.0.1:8000/api/warnings/generate',
      {
        method: 'POST'
      }
    )

    const data = await response.json()

    if (data.success) {
      message.value =
        `预警生成完成，共发现 ${data.warning_count} 条预警。`

      await loadWarnings()
    } else {
      message.value = data.message || '预警生成失败'
    }
  } catch (error) {
    console.error(error)
    message.value = '生成预警失败，请检查后端是否启动。'
  }
}

// 格式化时间
function formatTime(time) {
  if (!time) {
    return '-'
  }

  return new Date(time).toLocaleString('zh-CN')
}

onMounted(async () => {
  await loadOptions()
  await loadWarnings()
})
</script>

<style scoped>

/* =========================
   班级 / 科目筛选
   ========================= */

.filter-card {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
  padding: 20px 22px;
}

.filter-grid {
  display: flex;
  align-items: flex-end;
  gap: 22px;
  flex-wrap: wrap;
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.filter-item label {
  font-size: 12px;
  color: var(--ink-45);
}

.filter-item select {
  min-width: 148px;
}

.filter-actions {
  display: flex;
  gap: 10px;
}


/* =========================
   搜索框（按姓名 / 学号）
   ========================= */

.table-tools {
  display: flex;
  align-items: center;
  gap: 12px;
}

.student-search {
  width: 168px;
}


/* =========================
   统计：一条横栏，不是三张彩色卡片
   ========================= */

.summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);

  background: var(--sheet);
  border: 1px solid var(--rule);
  border-radius: var(--r-lg);
  margin-bottom: 18px;
}

.summary-card {
  position: relative;
  padding: 20px 24px;
}

.summary-card + .summary-card {
  border-left: 1px solid var(--rule-soft);
}

.summary-title {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--ink-45);
  font-size: 12px;
}

.summary-title::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 1px;
  background: var(--ink-25);
}

.summary-card.danger .summary-title::before {
  background: var(--risk);
}

.summary-card.warning .summary-title::before {
  background: var(--watch);
}

.summary-number {
  margin-top: 8px;
  font-size: 34px;
  font-weight: 300;
  line-height: 1;
  letter-spacing: -.03em;
}


/* =========================
   提示
   ========================= */

.message {
  padding: 11px 16px;
  margin-bottom: 18px;

  background: var(--sheet);
  border: 1px solid var(--rule);
  border-left: 2px solid var(--ink);
  border-radius: var(--r);

  color: var(--ink-70);
  font-size: 13px;
}


/* =========================
   列表
   ========================= */

.table-card {
  margin-bottom: 0;
}

.col-index {
  width: 56px;
}

.col-num {
  width: 78px;
}

.col-msg {
  white-space: normal;
  min-width: 220px;
  color: var(--ink-45);
}

.score {
  font-size: 15px;
  color: var(--ink);
}

.danger-score {
  color: var(--risk);
}

.warning-score {
  color: var(--watch);
}

/* 预警类型：小方块 + 文字 */
.warning-tag {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--ink-70);
  font-size: 12.5px;
}

.warning-tag::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 1px;
  background: var(--ink-25);
}

.danger-tag {
  color: var(--risk);
}

.danger-tag::before {
  background: var(--risk);
}

.warning-tag-style {
  color: var(--watch);
}

.warning-tag-style::before {
  background: var(--watch);
}


@media (max-width: 820px) {

  .summary {
    grid-template-columns: 1fr;
  }

  .summary-card + .summary-card {
    border-left: 0;
    border-top: 1px solid var(--rule-soft);
  }

}

</style>
