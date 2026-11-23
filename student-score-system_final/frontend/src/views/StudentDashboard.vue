<template>
  <div ref="reportRoot" class="dashboard">

    <!-- 页面标题 -->
    <div class="page-header">
      <div>
        <h2>个人成绩</h2>
        <p>一名学生的各科表现、班级位置与需要注意的科目。</p>
      </div>

      <div class="student-select" data-html2canvas-ignore>
        <input
          v-model="studentKeyword"
          type="text"
          class="student-search"
          placeholder="搜姓名 / 学号"
        />

        <label for="dash-student">学生</label>

        <select
          id="dash-student"
          v-model="selectedStudentId"
          @change="loadStudentStatistics"
        >
          <option
            v-for="student in filteredStudents"
            :key="student.id"
            :value="student.id"
          >
            {{ student.name }}（{{ student.student_no }}）
          </option>
        </select>

        <span
          v-if="studentKeyword.trim()"
          class="student-count"
        >
          {{ filteredStudents.length }} / {{ students.length }}
        </span>
      </div>


      <!-- 导出 PDF（第三次作业的成果）：不打印控件本身 -->
      <div class="header-actions" data-html2canvas-ignore>
        <button
          class="export-button"
          :disabled="isExporting"
          @click="exportReport"
        >
          {{ isExporting ? (stage || '正在导出…') : '导出 PDF' }}
        </button>
      </div>
    </div>


    <!-- 学生 + 核心数据 -->
    <section class="sheet profile" data-pdf-block>

      <div class="profile-id">
        <p class="stat-label">姓名</p>

        <p class="profile-name">
          {{ studentInfo ? studentInfo.name : '—' }}
        </p>

        <p class="profile-meta">
          <span class="num">{{ studentInfo ? studentInfo.student_no : '—' }}</span>
          <span class="profile-dot"></span>
          <span>{{ studentInfo ? getClassName(studentInfo.class_id) : '—' }}</span>
        </p>
      </div>

      <div class="profile-average">
        <p class="stat-label">平均得分率</p>

        <p class="display num">
          {{ statistics.average_rate }}<span class="display-unit">%</span>
        </p>

        <span class="gauge" :class="gaugeTone(statistics.average_rate)">
          <i :style="{ width: rateWidth(statistics.average_rate) }"></i>
        </span>
      </div>

      <dl class="profile-facts">
        <div>
          <dt>总分</dt>
          <dd class="stat-value">
            {{ statistics.total_score }}
            <span
              v-if="statistics.total_full_score"
              class="rank-total"
            >
              / {{ statistics.total_full_score }}
            </span>
          </dd>
        </div>

        <div>
          <dt>平均分</dt>
          <dd class="stat-value">{{ statistics.average_score }}</dd>
        </div>

        <div>
          <dt>最高分</dt>
          <dd class="stat-value">{{ statistics.highest_score }}</dd>
        </div>

        <div>
          <dt>最低分</dt>
          <dd class="stat-value">{{ statistics.lowest_score }}</dd>
        </div>

        <div>
          <dt>班级排名</dt>

          <dd class="stat-value">
            {{
              statistics.class_rank
                ? statistics.class_rank
                : '—'
            }}
            <span
              v-if="statistics.class_student_count"
              class="rank-total"
            >
              / {{ statistics.class_student_count }}
            </span>
          </dd>
        </div>
      </dl>

    </section>


    <!-- 没有成绩 -->
    <div
      v-if="statistics.subject_count === 0"
      class="empty-card"
    >
      <h3>还没有成绩</h3>

      <p>
        这名学生尚未录入任何科目的成绩，可以先到「批量录入」填写。
      </p>
    </div>


    <!-- 图表区域 -->
    <div
      v-else
      class="charts"
    >

      <!-- 柱状图 -->
      <section class="sheet" data-pdf-block>
        <div class="sheet-bar">
          <h3>各科成绩</h3>
          <span>语文/数学/外语满分 150，其余满分 100</span>
        </div>

        <div class="sheet-body">
          <div
            ref="barChartRef"
            class="chart"
          ></div>
        </div>
      </section>


      <!-- 雷达图 -->
      <section class="sheet" data-pdf-block>
        <div class="sheet-bar">
          <h3>选科均衡度</h3>

          <span class="radar-legend">
            <em><i class="k-self"></i>本人成绩</em>
            <em><i class="k-grade"></i>全校平均</em>
            <em><i class="k-class"></i>本班平均</em>
          </span>
        </div>

        <div class="sheet-body">
          <div
            ref="radarChartRef"
            class="chart chart-tall"
          ></div>
        </div>
      </section>

    </div>


    <!-- 成绩明细 -->
    <section
      v-if="pickedScores.length > 0"
      class="sheet score-card"
      data-pdf-block
    >

      <div class="card-title">
        <h3>成绩明细</h3>

        <span>
          共 {{ pickedScores.length }} 门选考科目
        </span>
      </div>


      <div class="table-scroll">
        <table>

          <thead>
            <tr>
              <th class="col-index">序号</th>
              <th>科目</th>
              <th class="col-num">成绩</th>
              <th class="col-scale">分数位置</th>
              <th>状态</th>
            </tr>
          </thead>


          <tbody>

            <tr
              v-for="(item, index) in pickedScores"
              :key="item.subject_id"
            >

              <td class="col-index cell-muted num">
                {{ index + 1 }}
              </td>


              <td class="cell-key">
                {{ item.subject_name }}
              </td>


              <td class="col-num score">
                <span>
                  {{ item.score }}
                  <em class="score-full">/ {{ item.full_score }}</em>
                </span>
              </td>


              <td class="col-scale">
                <span
                  class="gauge"
                  :class="gaugeTone(rate(item.score, item.full_score))"
                >
                  <i :style="{ width: rateWidth(rate(item.score, item.full_score)) }"></i>
                </span>
              </td>


              <td>

                <!-- 低分预警：低于满分的 50% -->
                <span
                  v-if="rate(item.score, item.full_score) < 50"
                  class="tag danger"
                >
                  低分预警
                </span>


                <!-- 不及格：低于满分的 60% -->
                <span
                  v-else-if="rate(item.score, item.full_score) < 60"
                  class="tag warning"
                >
                  不及格
                </span>


                <!-- 正常 -->
                <span
                  v-else
                  class="tag normal"
                >
                  正常
                </span>

              </td>

            </tr>

          </tbody>

        </table>
      </div>

    </section>

  </div>
</template>


<script setup>
import {
  ref,
  reactive,
  computed,
  watch,
  onMounted,
  onBeforeUnmount,
  nextTick
} from 'vue'

import * as echarts from 'echarts'

import { usePdfExport } from '../composables/usePdfExport.js'


// ========================
// 导出 PDF
// ========================

const reportRoot = ref(null)

const { isExporting, stage, exportPdf } = usePdfExport()

async function exportReport() {

  if (!reportRoot.value) {
    return
  }

  if (!studentInfo.value) {
    window.alert('请先选择一个学生。')
    return
  }

  try {

    const name = `成绩单-${studentInfo.value.name}-${studentInfo.value.student_no}.pdf`

    await exportPdf(reportRoot.value, name)

  } catch (error) {

    window.alert(error.message || '导出失败，请重试。')

  }

}


// ========================
// 数据
// ========================

const students = ref([])

const selectedStudentId = ref(null)

// 按姓名 / 学号筛选下拉框里的学生（全校一千多人，直接翻列表很难找）
const studentKeyword = ref('')


const filteredStudents = computed(() => {

  const key = studentKeyword.value.trim().toLowerCase()

  if (!key) {
    return students.value
  }

  return students.value.filter(
    student =>

      String(student.name || '')
        .toLowerCase()
        .includes(key) ||

      String(student.student_no || '')
        .toLowerCase()
        .includes(key)
  )

})

const studentInfo = ref(null)


const statistics = reactive({
  scores: [],

  average_score: 0,

  // 平均得分率（0—100）。
  // 主三科 150 分、副科 100 分，原始分不能横向比，
  // 页面上的比例条和预警判断统一走得分率。
  average_rate: 0,

  // 总分 = 各科成绩之和，total_full_score = 这几科的满分合计
  total_score: 0,

  total_full_score: 0,

  highest_score: 0,

  lowest_score: 0,

  subject_count: 0,

  class_rank: null,

  class_student_count: 0
})


// ========================
// 班级
// ========================

const classes = ref([])


// ========================
// 图表 DOM
// ========================

const barChartRef = ref(null)

const radarChartRef = ref(null)


let barChart = null

let radarChart = null


// ========================
// 生命周期与并发控制
// ========================
//
// 原来的写法在 onMounted 里创建 ECharts，却没有在组件卸载时
// dispose()，每进入一次这个页面就会永久留下两个 ECharts 实例
// （各自带着 zrender 的动画循环和 DOM 监听）。来回切几次页面
// 之后，浏览器就会被这些实例拖到无响应。
//
// alive 用来拦住「请求回来时页面已经切走」的情况，
// onBeforeUnmount 负责真正把图表销毁。

let alive = true


// ========================
// 图表统一样式
// ========================

const INK = '#1b1f1c'

const INK_45 = '#7d847d'

const RULE = '#e6e8e1'

// 雷达图里的两条平均线：浅红＝全校平均，浅蓝＝本班平均
const GRADE_LINE = '#cf8f8f'

const CLASS_LINE = '#8aa9c9'


// ========================
// 这名学生选考的科目
// ------------------------------------------------------------
// 后端会把全部科目都返回，没选的那些 score 为 null。
// 成绩明细表只列他真正选考的科目，不选的不出现
// （和「批量录入」的未选科目、数据分析页的各科平均分口径一致）。
// ========================

const pickedScores = computed(() =>

  statistics.scores.filter(
    item =>
      item.score !== null &&
      item.score !== undefined
  )

)


// ========================
// 得分率
// ------------------------------------------------------------
// 语文/数学/外语满分 150，其余副科满分 100。
// 原始分放在一起没法比（150 分制的 90 分其实只有 60%），
// 所以凡是跨科目比较的地方都先折算成「得分率」。
// ========================

function rate(score, fullScore) {

  if (
    score === null ||
    score === undefined
  ) {
    return null
  }

  const full =
    Number(fullScore) > 0
      ? Number(fullScore)
      : 100

  return Math.max(
    0,
    Math.min(100, (Number(score) / full) * 100)
  )

}


// 比例条宽度（入参是 0—100 的得分率）
function rateWidth(value) {

  if (
    value === null ||
    value === undefined
  ) {
    return '0%'
  }

  return `${Math.max(0, Math.min(100, Number(value)))}%`

}


// 颜色档位：按「占满分百分比」判断，50% / 60% 对应原来的 50 分 / 60 分
function gaugeTone(value) {

  if (
    value === null ||
    value === undefined
  ) {
    return ''
  }

  if (value < 50) {
    return 'is-risk'
  }

  if (value < 60) {
    return 'is-watch'
  }

  return 'is-pass'

}


// ========================
// 复用已有的 ECharts 实例
// ========================

function useChart(instance, el) {

  if (instance && !instance.isDisposed()) {
    return instance
  }

  const exist = echarts.getInstanceByDom(el)

  if (exist) {
    return exist
  }

  return echarts.init(el)

}


// ========================
// 获取学生
// ========================

async function loadStudents() {

  try {

    const response = await fetch(
      'http://127.0.0.1:8000/api/students'
    )

    const data =
      await response.json()


    if (!alive) {
      return
    }


    students.value = data


    if (
      students.value.length > 0 &&
      !selectedStudentId.value
    ) {

      selectedStudentId.value =
        students.value[0].id

      await loadStudentStatistics()

    }

  } catch (error) {

    console.error(error)

    if (alive) {
      alert('获取学生数据失败')
    }

  }

}


// ========================
// 获取班级
// ========================

async function loadClasses() {

  try {

    const response = await fetch(
      'http://127.0.0.1:8000/api/classes'
    )

    const data =
      await response.json()


    if (!alive) {
      return
    }


    classes.value = data

  } catch (error) {

    console.error(error)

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


  return '未知班级'

}


// ========================
// 获取个人成绩
// ========================

async function loadStudentStatistics() {

  // 记住这次请求是给谁取的。
  // 搜索框会自动切换学生，可能连着发几次请求，
  // 回来晚的那次不能覆盖后选中的学生。
  const requestStudentId =
    Number(selectedStudentId.value)

  if (!requestStudentId) {

    return

  }


  try {

    const response = await fetch(
      `http://127.0.0.1:8000/api/statistics/student/${requestStudentId}`
    )


    const data =
      await response.json()


    if (!alive) {
      return
    }


    if (requestStudentId !== Number(selectedStudentId.value)) {

      // 期间又换了学生，这次结果已经过期
      return

    }


    if (!data.success) {

      alert(
        data.message ||
        '获取成绩失败'
      )

      return

    }


    // 学生信息
    studentInfo.value =
      data.student


    // 成绩
    statistics.scores =
      data.scores


    // 统计数据
    statistics.average_score =
      data.average_score


    statistics.average_rate =
      data.average_rate


    statistics.total_score =
      data.total_score


    statistics.total_full_score =
      data.total_full_score


    statistics.highest_score =
      data.highest_score


    statistics.lowest_score =
      data.lowest_score


    statistics.subject_count =
      data.subject_count


    statistics.class_rank =
      data.class_rank


    statistics.class_student_count =
      data.class_student_count


    // 等页面更新后绘制图表
    await nextTick()


    if (!alive) {
      return
    }


    if (
      statistics.scores.length > 0
    ) {

      drawBarChart()

      drawRadarChart()

    }

  } catch (error) {

    console.error(error)

    if (alive) {

      alert(
        '获取个人成绩数据失败'
      )

    }

  }

}


// ========================
// 搜索框：筛到谁就自动切到谁
// ------------------------------------------------------------
// 每敲一个字就切一次会连发请求，所以等 300ms 不输入了再动；
// 只有当前显示的学生被筛掉时才自动切换，不打断手动选择。
// ========================

let searchTimer = null


watch(studentKeyword, () => {

  if (searchTimer) {
    clearTimeout(searchTimer)
  }

  searchTimer = setTimeout(() => {

    searchTimer = null

    const list = filteredStudents.value

    if (list.length === 0) {
      return
    }

    const stillVisible =
      list.some(
        student =>
          student.id === Number(selectedStudentId.value)
      )

    if (stillVisible) {
      return
    }

    selectedStudentId.value = list[0].id

    loadStudentStatistics()

  }, 300)

})


// ========================
// 柱状图
// ========================

function drawBarChart() {

  if (!barChartRef.value) {

    return

  }


  barChart = useChart(
    barChart,
    barChartRef.value
  )


  // 只画这名学生真正选了的科目：未选科目在成绩表里没有行，
  // 后端返回的 score 为 null，这里直接过滤掉。
  const selected =
    statistics.scores.filter(
      item =>
        item.score !== null &&
        item.score !== undefined
    )


  const subjects =
    selected.map(
      item => item.subject_name
    )


  const scores =
    selected.map(
      item => item.score
    )


  // 纵轴上限取这些科目里最大的满分（主三科 150、副科 100）。
  // 写死 100 会把 150 分制的成绩截掉一半。
  const axisMax = Math.max(
    100,
    ...selected.map(
      item => Number(item.full_score) || 100
    )
  )


  const option = {

    grid: {
      left: 4,
      right: 8,
      top: 18,
      bottom: 4,
      containLabel: true
    },

    tooltip: {

      trigger: 'axis',

      axisPointer: {
        type: 'line',
        lineStyle: { color: RULE }
      },

      formatter: function (params) {

        if (
          !params ||
          params.length === 0
        ) {

          return ''

        }


        const index =
          params[0].dataIndex


        const item =
          selected[index]


        if (!item) {

          return ''

        }


        return `
          ${item.subject_name}
          <br>
          成绩：${item.score} 分
          <br>
          满分：${item.full_score} 分
        `

      }

    },


    xAxis: {
      type: 'category',
      data: subjects,
      axisLine: { lineStyle: { color: RULE } },
      axisTick: { show: false },
      axisLabel: { color: INK_45, fontSize: 12 }
    },


    yAxis: {
      type: 'value',
      min: 0,
      max: axisMax,
      splitLine: { lineStyle: { color: RULE } },
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: INK_45, fontSize: 12 }
    },


    series: [

      {

        name: '成绩',

        type: 'bar',

        data: scores,

        barWidth: '45%',

        itemStyle: {
          color: INK,
          borderRadius: [2, 2, 0, 0]
        }

      }

    ]

  }


  barChart.setOption(option, true)

}


// ========================
// 雷达图
// ========================

function drawRadarChart() {

  if (!radarChartRef.value) {

    return

  }


  radarChart = useChart(
    radarChart,
    radarChartRef.value
  )


  // ========================
  // 科目轴：只取这名学生选了的 6 门
  // ------------------------------------------------------------
  // 没选的科目在成绩表里没有行（score 为 null），不进雷达图。
  //
  // 轴位排布：主三科占上三点（正上、右上、左上），
  //           副三科占下三点（右下、正下、左下）。
  // ECharts 雷达从正上方开始顺时针排，所以顺序取
  //     [主1, 主2, 副1, 副2, 副3, 主3]
  // 下标 0/1/5 落在上半圈，2/3/4 落在下半圈。
  // ========================

  const selected =
    statistics.scores.filter(
      item =>
        item.score !== null &&
        item.score !== undefined
    )


  // 如果没有任何成绩
  if (selected.length === 0) {

    radarChart.setOption({

      title: {

        text: '暂无可分析的成绩',

        left: 'center',

        top: 'center',

        textStyle: {

          color: INK_45,

          fontSize: 14,

          fontWeight: 'normal'

        }

      }

    }, true)

    return

  }


  const MAIN_SUBJECTS = ['语文', '数学', '外语']

  const mainPicked =
    MAIN_SUBJECTS
      .map(
        name =>
          selected.find(
            item => item.subject_name === name
          )
      )
      .filter(Boolean)

  const minorPicked =
    selected.filter(
      item =>
        !MAIN_SUBJECTS.includes(item.subject_name)
    )


  // 正常情况就是 3 主 + 3 副；万一数据不齐，退化成原顺序，避免轴位出现空洞
  const ordered =
    mainPicked.length === 3 &&
    minorPicked.length === 3
      ? [
          mainPicked[0],
          mainPicked[1],
          minorPicked[0],
          minorPicked[1],
          minorPicked[2],
          mainPicked[2]
        ]
      : selected


  // 每个轴用自己的满分：主三科 150、副科 100。
  // 这样图上比的是「得分率」，不会被满分差异拉偏。
  const indicators =
    ordered.map(
      item => ({

        name: item.subject_name,

        max: Number(item.full_score) || 100

      })
    )


  const pickNumber = source =>
    source.map(
      item =>
        item === null ||
        item === undefined
          ? 0
          : item
    )


  // 本人成绩
  const selfValues =
    ordered.map(item => item.score)


  // 全校平均：语数外按全体学生算，副科按选了这门课的学生算
  // （没选的人没有成绩行，后端求平均时天然不进分母）
  const gradeValues =
    pickNumber(
      ordered.map(item => item.grade_average)
    )


  // 本班平均
  const classValues =
    pickNumber(
      ordered.map(item => item.class_average)
    )


  const option = {

    tooltip: {

      trigger: 'item',

      formatter: function () {

        const fx = value =>
          value === null || value === undefined
            ? '—'
            : `${value} 分`


        let result = ''


        ordered.forEach(
          item => {

            result +=
              `<b>${item.subject_name}</b>（满分 ${item.full_score}）<br>` +
              `<span style="color:${INK}">■ 本人 ${fx(item.score)}</span><br>` +
              `<span style="color:${GRADE_LINE}">■ 全校平均 ${fx(item.grade_average)}</span><br>` +
              `<span style="color:${CLASS_LINE}">■ 本班平均 ${fx(item.class_average)}</span><br><br>`

          }
        )


        return result

      }

    },


    radar: {

      indicator: indicators,

      radius: '62%',

      center: ['50%', '52%'],

      axisName: {
        color: INK_45,
        fontSize: 12
      },

      axisLine: { lineStyle: { color: RULE } },

      splitLine: { lineStyle: { color: RULE } },

      splitArea: { show: false },

      splitNumber: 4

    },


    series: [

      {

        type: 'radar',

        symbolSize: 4,

        data: [

          // 本人成绩：黑线 + 淡填充
          {

            value: selfValues,

            name: '本人成绩',

            areaStyle: {
              color: 'rgba(27, 31, 28, .07)'
            },

            itemStyle: { color: INK },

            lineStyle: {
              color: INK,
              width: 1.6
            },

            symbol: 'circle',

            z: 3

          },

          // 全校平均：浅红
          {

            value: gradeValues,

            name: '全校平均',

            itemStyle: { color: GRADE_LINE },

            lineStyle: {
              color: GRADE_LINE,
              width: 1.2,
              type: 'dashed'
            },

            symbol: 'none',

            z: 2

          },

          // 本班平均：浅蓝
          {

            value: classValues,

            name: '本班平均',

            itemStyle: { color: CLASS_LINE },

            lineStyle: {
              color: CLASS_LINE,
              width: 1.2,
              type: 'dashed'
            },

            symbol: 'none',

            z: 1

          }

        ]

      }

    ]

  }


  radarChart.setOption(option, true)

}


// ========================
// 窗口大小改变
// ========================

let resizeTimer = null


function handleResize() {

  if (resizeTimer) {
    clearTimeout(resizeTimer)
  }


  resizeTimer = setTimeout(() => {

    if (!alive) {
      return
    }

    ;[barChart, radarChart].forEach(chart => {

      if (chart && !chart.isDisposed()) {
        chart.resize()
      }

    })

  }, 120)

}


// ========================
// 页面初始化
// ========================

onMounted(async () => {

  alive = true

  window.addEventListener('resize', handleResize)

  await loadClasses()

  await loadStudents()

})


// ========================
// 页面离开：必须销毁图表
// ========================

onBeforeUnmount(() => {

  alive = false

  window.removeEventListener('resize', handleResize)


  if (resizeTimer) {
    clearTimeout(resizeTimer)
    resizeTimer = null
  }


  ;[barChart, radarChart].forEach(chart => {

    if (chart && !chart.isDisposed()) {
      chart.dispose()
    }

  })


  barChart = null

  radarChart = null

})
</script>


<style scoped>

/* ========================
   学生选择
   ======================== */

.student-select {
  display: flex;
  align-items: center;
  gap: 9px;
}

.student-select select {
  min-width: 190px;
}

/* 搜索框：全校一千多人，直接翻下拉框很难找 */
.student-search {
  width: 168px;
}

/* 命中数量提示：25 / 1332 */
.student-count {
  color: var(--ink-25);
  font-size: 12px;
  white-space: nowrap;
}


/* ========================
   学生 + 核心数据
   ======================== */

.profile {
  display: grid;
  grid-template-columns: minmax(200px, .75fr) minmax(240px, .9fr) 1.35fr;
}

.profile-id {
  padding: 26px 28px;
  border-right: 1px solid var(--rule-soft);
}

.profile-name {
  margin: 10px 0 0;
  font-size: 30px;
  font-weight: 500;
  letter-spacing: -.01em;
}

.profile-meta {
  display: flex;
  align-items: center;
  gap: 9px;
  margin: 10px 0 0;
  color: var(--ink-45);
  font-size: 12.5px;
}

.profile-dot {
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: var(--ink-25);
}

.profile-average {
  padding: 26px 28px;
  border-right: 1px solid var(--rule-soft);
}

.profile-average .display {
  margin: 10px 0 18px;
}

.profile-facts {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin: 0;
}

.profile-facts > div {
  padding: 26px 22px;
}

.profile-facts > div + div {
  border-left: 1px solid var(--rule-soft);
}

/* 3 列排下来，每行第一个不该有左边线（否则行首会出现一条孤立的竖线） */
.profile-facts > div:nth-child(3n + 1) {
  border-left: 0;
}

.profile-facts dt {
  color: var(--ink-45);
  font-size: 12px;
}

.profile-facts dd {
  margin: 10px 0 0;
}

.rank-total {
  font-size: 13px;
  color: var(--ink-25);
}


/* ========================
   空状态
   ======================== */

.empty-card {
  padding: 56px 28px;
  margin-bottom: 18px;
  text-align: center;
}

.empty-card h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
}

.empty-card p {
  margin: 8px 0 0;
  color: var(--ink-45);
  font-size: 13px;
}


/* ========================
   图表
   ======================== */

.charts {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
  margin-bottom: 18px;
}

.charts .sheet {
  margin-bottom: 0;
}

.chart {
  width: 100%;
  height: 300px;
}

/* 雷达图有 6 根轴 + 3 条线，给高一点 */
.chart-tall {
  height: 420px;
}

/* 图例：本人 / 全校平均 / 本班平均 */
.radar-legend {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
}

.radar-legend em {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-style: normal;
}

.radar-legend i {
  display: inline-block;
  width: 14px;
  height: 2px;
  border-radius: 1px;
}

.radar-legend i.k-self {
  background: #1b1f1c;
}

.radar-legend i.k-grade {
  background: #cf8f8f;
}

.radar-legend i.k-class {
  background: #8aa9c9;
}

/* 成绩明细里补上满分，150 分制的科目才不会看起来像低分 */
.score-full {
  margin-left: 3px;
  color: var(--ink-25);
  font-size: 11.5px;
  font-style: normal;
}

.missing-tip {
  color: var(--watch);
}


/* ========================
   成绩明细
   ======================== */

.col-index {
  width: 52px;
}

.col-num {
  width: 80px;
}

.col-scale {
  width: 34%;
  min-width: 140px;
}

.col-scale .gauge {
  display: block;
}

.score {
  font-size: 15px;
  color: var(--ink);
}

.score-empty {
  color: var(--ink-25);
  font-size: 12.5px;
  font-family: inherit;
}


/* ========================
   响应式
   ======================== */

@media (max-width: 1040px) {

  .profile {
    grid-template-columns: 1fr;
  }

  .profile-id,
  .profile-average {
    border-right: 0;
    border-bottom: 1px solid var(--rule-soft);
  }

  .charts {
    grid-template-columns: 1fr;
  }

}


@media (max-width: 640px) {

  .profile-facts {
    grid-template-columns: 1fr;
  }

  .profile-facts > div + div {
    border-left: 0;
    border-top: 1px solid var(--rule-soft);
  }

}

</style>

<style scoped>
/* 导出 PDF 按钮：放在页面右上，跟着标题走 */
.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.export-button {
  height: 34px;
  padding: 0 14px;

  border-color: var(--ink);
  background: var(--ink);
  color: var(--sheet);
  font-size: 13px;
  white-space: nowrap;
}

.export-button:hover {
  background: #2e342f;
  border-color: #2e342f;
  color: var(--sheet);
}

.export-button:disabled {
  opacity: .6;
  cursor: progress;
}
</style>
