<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>成绩排名</h2>
        <p>按分数从高到低排列，可以只看某个班级或某一科。</p>
      </div>

      <div class="filters">

        <div class="filter-item">
          <label for="rk-class">班级</label>

          <select
            id="rk-class"
            v-model="selectedClassId"
            @change="loadRanking"
          >

            <option :value="null">
              全部班级
            </option>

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
          <label for="rk-subject">科目</label>

          <select
            id="rk-subject"
            v-model="selectedSubjectId"
            @change="loadRanking"
          >

            <option :value="null">
              按总分
            </option>

            <option
              v-for="item in subjects"
              :key="item.id"
              :value="item.id"
            >
              {{ item.subject_name }}
            </option>

          </select>
        </div>


        <!-- 分数段筛选：总分榜筛总分，单科榜筛该科分数 -->
        <div class="filter-item">
          <label>
            {{ selectedSubjectId === null ? '总分区间' : '分数区间' }}
          </label>

          <div class="range-inputs">
            <input
              v-model="filters.min_score"
              type="number"
              min="0"
              placeholder="最低"
            />

            <span class="range-dash"></span>

            <input
              v-model="filters.max_score"
              type="number"
              min="0"
              placeholder="最高"
            />
          </div>
        </div>


        <button
          class="refresh-button"
          @click="loadRanking"
        >
          查询
        </button>


        <button
          class="export-button"
          :disabled="scores.length === 0"
          @click="exportRanking"
        >
          导出 CSV
        </button>

      </div>
    </div>


    <!-- 排名列表 -->
    <div class="ranking-card">

      <div class="list-header">
        <h3>排行</h3>

        <span>
          {{ mode === 'total' ? '总分榜' : '单科榜' }} ·
          共 {{ scores.length }} 条
        </span>
      </div>


      <div class="table-scroll">
        <table>

          <thead>

            <tr>
              <th class="col-rank">名次</th>
              <th>学号</th>
              <th>姓名</th>
              <th>班级</th>
              <th>科目</th>
              <th class="col-num">成绩</th>
              <th class="col-scale">分数位置</th>
            </tr>

          </thead>


          <tbody>

            <tr
              v-for="item in pagedScores"
              :key="item.student_id + '-' + (item.subject_id || 'total')"
              :class="{ 'is-top': item.rank <= 3 }"
            >

              <td class="col-rank">

                <span
                  v-if="item.rank === 1"
                  class="rank first num"
                >
                  1
                </span>

                <span
                  v-else-if="item.rank === 2"
                  class="rank second num"
                >
                  2
                </span>

                <span
                  v-else-if="item.rank === 3"
                  class="rank third num"
                >
                  3
                </span>

                <span
                  v-else
                  class="rank num"
                >
                  {{ item.rank }}
                </span>

              </td>


              <td class="num cell-muted">
                {{ item.student_no || '—' }}
              </td>


              <td class="cell-key">
                {{ item.student_name }}
              </td>


              <td>
                {{ getClassName(item.class_id) }}
              </td>


              <td>
                {{ item.subject_name }}
              </td>


              <td class="col-num">

                <span class="score num">
                  {{ item.score }}
                  <em
                    v-if="item.full_score"
                    class="score-full"
                  >/ {{ item.full_score }}</em>
                </span>

              </td>


              <td class="col-scale">
                <span class="gauge">
                  <!-- 满分随科目走（主三科 150、副科 100），所以按得分率画 -->
                  <i :style="{ width: rateWidth(item) }"></i>
                </span>
              </td>

            </tr>


            <tr v-if="scores.length === 0">

              <td
                colspan="7"
                class="empty"
              >
                没有符合条件的排名
                <span class="empty-note">换个班级/科目，或清空分数区间再查</span>
              </td>

            </tr>

          </tbody>

        </table>
      </div>


      <Pager
        v-model:page="page"
        :total="scores.length"
        :page-size="PAGE_SIZE"
      />

    </div>

  </div>
</template>


<script setup>

import {
  ref,
  computed,
  onMounted
} from 'vue'

import Pager from '../components/Pager.vue'


// 每页条数（全校总分榜有 1300+ 人）
const PAGE_SIZE = 50


const scores = ref([])

// 'total' = 总分榜，'subject' = 单科榜
const mode = ref('total')

const page = ref(1)

const classes = ref([])

const subjects = ref([])


// 分数段筛选：总分榜填总分范围，单科榜填该科分数范围
const filters = ref({

  min_score: null,

  max_score: null

})


const pagedScores = computed(() => {

  const start = (page.value - 1) * PAGE_SIZE

  return scores.value.slice(start, start + PAGE_SIZE)

})


// 导出当前榜单（不止当前页）
function exportRanking() {

  if (scores.value.length === 0) {
    return
  }

  const header = [
    '名次', '学号', '姓名', '班级',
    mode.value === 'total' ? '总分' : '科目',
    mode.value === 'total' ? '总分满分' : '成绩',
    '得分率'
  ]

  const escape = value => {

    const text = String(value ?? '')

    return /[",\n]/.test(text)
      ? `"${text.replace(/"/g, '""')}"`
      : text

  }

  const lines = scores.value.map(item => {

    const full = Number(item.full_score) || 100

    return [

      item.rank,
      item.student_no || '',
      item.student_name,
      getClassName(item.class_id),
      item.subject_name,
      item.score,
      full,
      `${((Number(item.score) / full) * 100).toFixed(1)}%`

    ]

  })

  const csv = [header, ...lines]
    .map(row => row.map(escape).join(','))
    .join('\r\n')


  const blob = new Blob(
    ['\ufeff' + csv],
    { type: 'text/csv;charset=utf-8' }
  )

  const url = URL.createObjectURL(blob)

  const link = document.createElement('a')

  link.href = url
  link.download =
    `${mode.value === 'total' ? '总分排名' : '单科排名'}_${new Date().toISOString().slice(0, 10)}.csv`

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)


  alert(`已导出 ${scores.value.length} 条排名到 CSV 文件。`)

}



// 分数位置条：满分随科目走（语文/数学/外语 150，其余 100），
// 所以按「占满分百分比」画，不能拿原始分当百分比用。
function rateWidth(item) {

  const full =
    Number(item.full_score) > 0
      ? Number(item.full_score)
      : 100

  const value =
    Math.max(
      0,
      Math.min(100, (Number(item.score) / full) * 100)
    )

  return `${value}%`

}


const selectedClassId =
  ref(null)

const selectedSubjectId =
  ref(null)


// ========================
// 获取班级
// ========================

async function loadClasses() {

  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/classes'
      )

    classes.value =
      await response.json()

  } catch (error) {

    console.error(error)

    alert('获取班级数据失败')

  }

}


// ========================
// 获取科目
// ========================

async function loadSubjects() {

  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/subjects'
      )

    subjects.value =
      await response.json()

  } catch (error) {

    console.error(error)

    alert('获取科目数据失败')

  }

}


// ========================
// 获取排名
// ------------------------------------------------------------
// 科目选「按总分」时走总分榜（每名学生各科成绩之和），
// 选了具体科目就是单科榜。
// 最低/最高分是分数段筛选：总分榜筛总分，单科榜筛该科分数。
// ========================

async function loadRanking() {

  try {

    const params = []


    if (selectedClassId.value !== null) {

      params.push(
        `class_id=${selectedClassId.value}`
      )

    }


    if (selectedSubjectId.value !== null) {

      params.push(
        `subject_id=${selectedSubjectId.value}`
      )

    }


    if (
      filters.value.min_score !== null &&
      filters.value.min_score !== ''
    ) {

      params.push(
        `min_score=${filters.value.min_score}`
      )

    }


    if (
      filters.value.max_score !== null &&
      filters.value.max_score !== ''
    ) {

      params.push(
        `max_score=${filters.value.max_score}`
      )

    }


    const url =
      'http://127.0.0.1:8000/api/statistics/ranking' +
      (params.length > 0 ? '?' + params.join('&') : '')


    const response =
      await fetch(url)


    const data =
      await response.json()


    // 总分榜把「总分 / 满分合计」映射到成绩列上，
    // 这样两种榜单共用同一张表，分数位置条也直接按得分率画。
    scores.value =
      data.rows.map(
        row => ({

          ...row,

          subject_name:
            row.subject_name || '总分',

          score:
            row.score === null
              ? row.total_score
              : row.score,

          full_score:
            row.full_score === null
              ? row.total_full_score
              : row.full_score

        })
      )


    mode.value = data.mode
    page.value = 1

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 获取班级名称
// ========================

function getClassName(classId) {

  const item =
    classes.value.find(
      item => item.id === classId
    )


  if (item) {

    return item.class_name

  }


  return '-'

}


// ========================
// 页面加载
// ========================

onMounted(async () => {

  await loadClasses()

  await loadSubjects()

  await loadRanking()

})

</script>

<style scoped>

/* =========================
   筛选
   ========================= */

.filters {
  display: flex;
  align-items: flex-end;
  gap: 16px;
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
  min-width: 140px;
}

/* 分数段筛选 */
.range-inputs {
  display: flex;
  align-items: center;
  gap: 6px;
}

.range-inputs input {
  width: 92px;
}

.range-dash {
  width: 10px;
  height: 1px;
  background: var(--ink-25);
}

/* 导出是次要操作 */
.export-button:disabled {
  color: var(--ink-25);
  cursor: not-allowed;
}


/* =========================
   排行
   ========================= */

.ranking-card {
  margin-bottom: 0;
}

.col-rank {
  width: 76px;
}

.col-num {
  width: 82px;
}

.col-scale {
  width: 26%;
  min-width: 130px;
}

.col-scale .gauge {
  display: block;
}

/* 分数后面补上满分，150 分制的科目才不会看着像低分 */
.score-full {
  margin-left: 3px;
  color: var(--ink-25);
  font-size: 11.5px;
  font-style: normal;
  font-weight: 400;
}

/* 名次：靠字号和字重区分前三，而不是奖牌色块 */
.rank {
  display: inline-block;
  min-width: 26px;
  color: var(--ink-25);
  font-size: 14px;
}

.rank.first,
.rank.second,
.rank.third {
  color: var(--ink);
}

.rank.first {
  font-size: 22px;
  font-weight: 500;
  letter-spacing: -.02em;
}

.rank.second {
  font-size: 18px;
}

.rank.third {
  font-size: 16px;
}

/* 前三名整行压一条左边线 */
.is-top td:first-child {
  box-shadow: inset 2px 0 0 var(--ink);
}

.score {
  font-size: 15px;
  color: var(--ink);
}

</style>
