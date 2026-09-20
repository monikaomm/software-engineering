<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>数据分析</h2>
        <p>一个班级的整体水平、各科强弱与分数分布。</p>
      </div>

      <div class="class-select">
        <label for="home-class">班级</label>

        <select
          id="home-class"
          v-model="selectedClassId"
          @change="loadCharts"
        >
          <option
            v-for="item in classes"
            :key="item.id"
            :value="item.id"
          >
            {{ item.class_name }}
          </option>
        </select>
      </div>
    </div>


    <!-- =========================
         班级平均成绩
         ========================= -->

    <section class="sheet overview">

      <div class="overview-lead">
        <p class="stat-label">班级平均总分</p>

        <p class="display num">
          {{ classTotalScore === null ? '—' : classTotalScore }}<span class="display-unit">分</span>
        </p>

        <p class="overview-meta">
          {{ getClassName() }} · 班级人数 {{ classStudentCount }}
          <template v-if="classTotalScore !== null">
            · 满分 {{ classFullTotal }}
          </template>
        </p>
      </div>

      <div class="overview-chart">
        <div
          ref="classAverageChartRef"
          class="chart chart-lead"
        ></div>
      </div>

      <dl class="overview-facts">
        <div>
          <dt>参与统计科目</dt>
          <dd class="num">{{ scoredSubjects.length || '—' }}</dd>
        </div>

        <div>
          <dt>最强科目</dt>
          <dd>{{ strongestSubject }}</dd>
        </div>

        <div>
          <dt>最弱科目</dt>
          <dd>{{ weakestSubject }}</dd>
        </div>
      </dl>

    </section>


    <!-- =========================
         各科平均成绩
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>各科平均分</h3>
        <span>柱高为该科得分率（平均分 ÷ 满分），悬停看原始分</span>
      </div>

      <div class="sheet-body">
        <div
          ref="subjectAverageChartRef"
          class="chart"
        ></div>
      </div>
    </section>


    <!-- =========================
         成绩分布（按学科分列成 6 张雷达图）
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>成绩分布</h3>
        <span>按学科分列，每图为该科各分数段人数</span>
      </div>

      <div class="distribution-grid">

        <div
          v-for="item in distributions"
          :key="item.subject_id"
          class="distribution-item"
        >

          <h4>
            {{ item.subject_name }}
            <em>满分 {{ item.full_score }} · {{ item.count }} 人</em>
          </h4>

          <div
            :ref="el => setDistributionRef(item.subject_id, el)"
            class="chart chart-radar"
          ></div>

        </div>


        <p
          v-if="distributions.length === 0"
          class="distribution-empty"
        >
          暂无分布数据
        </p>

      </div>
    </section>

  </div>
</template>


<script setup>

import {
  ref,
  computed,
  nextTick,
  onMounted,
  onBeforeUnmount
} from 'vue'

import * as echarts from 'echarts'


// =========================
// 当前选择的班级
// =========================

const selectedClassId = ref(null)

const classes = ref([])


// =========================
// 图表 DOM
// =========================

const classAverageChartRef =
  ref(null)

const subjectAverageChartRef =
  ref(null)

// 6 张按学科分的分布雷达图，DOM 用 subject_id 登记
const distributionRefs =
  new Map()


function setDistributionRef(subjectId, el) {

  if (el) {
    distributionRefs.set(subjectId, el)
  } else {
    distributionRefs.delete(subjectId)
  }

}


// =========================
// ECharts 实例
// =========================

let classAverageChart = null

let subjectAverageChart = null

// subject_id -> ECharts 实例
const distributionCharts =
  new Map()


// =========================
// 生命周期与并发控制
// =========================
//
// alive：组件是否仍然挂载。
//   请求是异步的，如果在 await 期间用户已经切走页面，
//   再去 echarts.init() 会在已卸载的 DOM 上创建实例，
//   这个实例永远不会被销毁 —— 反复切换页面就会越堆越多，
//   最后浏览器卡死。所以每个 await 之后都要检查。
//
// loading：防止快速切换班级时重复发请求。

let alive = true

let loading = false


// =========================
// 页面展示用的数据
// =========================

// 班级人数（后端按在册学生数返回）
const classStudentCount = ref('—')

const subjectStats = ref([])

// 每个学科一段分布：{ subject_id, subject_name, full_score, count, bands }
const distributions = ref([])


// 有成绩的科目：后端会把全部科目都返回，没成绩的平均分是 null。
// 「参与统计科目 / 最强科目 / 最弱科目」只应该看真正有成绩的科目。
const scoredSubjects = computed(() =>

  subjectStats.value.filter(
    item =>
      item.average_score !== null &&
      item.average_score !== undefined
  )

)


// 班级平均总分 = 本班各科平均分之和（也就是每名学生总分的平均）。
// 主三科 150、副科 100，所以满分合计通常是 750，随科目表自动算。
const classFullTotal = computed(() =>

  scoredSubjects.value.reduce(
    (sum, item) => sum + Number(item.full_score || 100),
    0
  )

)


const classTotalScore = computed(() => {

  if (scoredSubjects.value.length === 0) {
    return null
  }

  return Number(
    scoredSubjects.value
      .reduce(
        (sum, item) => sum + Number(item.average_score),
        0
      )
      .toFixed(1)
  )

})


// 得分率：平均分 ÷ 满分。
// 各科满分不同（150 / 100），比强弱、画柱高都必须先折算，
// 否则 150 分制的科目永远看着「最强」。
function subjectRate(item) {

  const full =
    Number(item.full_score) > 0
      ? Number(item.full_score)
      : 100

  return (Number(item.average_score) / full) * 100

}


const strongestSubject = computed(() => {

  if (scoredSubjects.value.length === 0) {
    return '—'
  }

  const item = scoredSubjects.value.reduce(
    (best, current) =>
      subjectRate(current) > subjectRate(best)
        ? current
        : best
  )

  return `${item.subject_name} ${item.average_score}（${subjectRate(item).toFixed(1)}%）`

})


const weakestSubject = computed(() => {

  if (scoredSubjects.value.length === 0) {
    return '—'
  }

  const item = scoredSubjects.value.reduce(
    (worst, current) =>
      subjectRate(current) < subjectRate(worst)
        ? current
        : worst
  )

  return `${item.subject_name} ${item.average_score}（${subjectRate(item).toFixed(1)}%）`

})


// =========================
// 图表统一样式
// =========================

const INK = '#1b1f1c'

const INK_45 = '#7d847d'

const RULE = '#e6e8e1'


const axisCommon = {
  axisLine: {
    lineStyle: { color: RULE }
  },
  axisTick: { show: false },
  axisLabel: {
    color: INK_45,
    fontSize: 12
  }
}


// =========================
// 获取班级
// =========================

async function loadClasses() {

  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/classes'
      )

    const data =
      await response.json()


    if (!alive) {
      return
    }


    classes.value = data


    // 还没选过班级就默认选第一个
    if (
      classes.value.length > 0 &&
      selectedClassId.value === null
    ) {

      selectedClassId.value =
        classes.value[0].id

    }

  } catch (error) {

    console.error(error)

  }

}


// =========================
// 获取班级名称
// =========================

function getClassName() {

  const item =
    classes.value.find(
      item => item.id === selectedClassId.value
    )

  return item ? item.class_name : '—'

}


// =========================
// 安全地拿到一个 ECharts 实例
// =========================
//
// 如果这个 DOM 上已经有实例（热更新、重复挂载），
// 先取回来复用，避免同一个容器上挂两个实例。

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


// =========================
// 加载所有图表数据
// =========================

async function loadCharts() {

  // 班级还没取到（或一个班级都没有）时不发请求，
  // class_id=null 会被后端判成 422。
  if (selectedClassId.value === null) {
    return
  }

  if (loading) {
    return
  }

  loading = true


  try {

    // =========================
    // 1. 班级平均成绩
    // =========================

    const classResponse =
      await fetch(
        `http://127.0.0.1:8000/api/statistics/class-average?class_id=${selectedClassId.value}`
      )


    const classData =
      await classResponse.json()


    if (!alive) {
      return
    }


    // 班级人数跟着班级走，没有成绩时也要显示
    classStudentCount.value =
      classData.student_count ?? '—'


    if (!classData.success) {

      // 这个班级还没有任何成绩。先把上一个班级的数据清干净再提示，
      // 否则页面会挂着新班级的名字、显示着旧班级的数字。
      subjectStats.value = []

      distributions.value = []

      clearCharts()


      alert(classData.message)

      return

    }


    // =========================
    // 2. 各科平均成绩
    // =========================

    const subjectResponse =
      await fetch(
        `http://127.0.0.1:8000/api/statistics/subject-average?class_id=${selectedClassId.value}`
      )


    const subjectData =
      await subjectResponse.json()


    // =========================
    // 3. 成绩分布
    // =========================

    const distributionResponse =
      await fetch(
        `http://127.0.0.1:8000/api/statistics/score-distribution?class_id=${selectedClassId.value}`
      )


    const distributionData =
      await distributionResponse.json()


    // 页面已经切走就不要再碰 DOM 了
    if (!alive) {
      return
    }


    subjectStats.value =
      subjectData

    distributions.value =
      distributionData


    // 6 张分布图是 v-for 渲染出来的，ref 要等这一轮 DOM 更新后才拿得到
    await nextTick()


    if (!alive) {
      return
    }


    // ==================================================
    // 图表一：班级平均成绩
    // ==================================================

    if (classAverageChartRef.value) {

      classAverageChart = useChart(
        classAverageChart,
        classAverageChartRef.value
      )


      classAverageChart.setOption(
        {

          grid: {
            left: 0,
            right: 8,
            top: 6,
            bottom: 24,
            containLabel: true
          },

          tooltip: {
            trigger: 'axis',
            axisPointer: { type: 'none' },

            formatter: function () {

              return (
                `${getClassName()}<br>` +
                `平均总分：${classTotalScore.value === null ? '—' : classTotalScore.value} / ${classFullTotal.value}<br>` +
                `班级人数：${classStudentCount.value}` +
                (
                  classData.average_score === undefined ||
                  classData.average_score === null
                    ? ''
                    : `<br>单科均分：${classData.average_score}`
                )
              )

            }
          },

          xAxis: {
            type: 'value',
            min: 0,
            max: classFullTotal.value || 100,
            splitLine: {
              lineStyle: { color: RULE }
            },
            ...axisCommon
          },

          yAxis: {
            type: 'category',
            data: [getClassName()],
            axisLabel: { show: false },
            axisLine: { show: false },
            axisTick: { show: false }
          },

          series: [
            {
              name: '平均总分',
              type: 'bar',
              barWidth: 22,
              itemStyle: {
                color: INK,
                borderRadius: 2
              },
              showBackground: true,
              backgroundStyle: {
                color: RULE,
                borderRadius: 2
              },
              label: {
                show: true,
                position: 'right',
                formatter: '{c} 分',
                color: INK_45,
                fontSize: 12
              },
              // 画「各科班级平均分之和」（= 每名学生总分的平均），
              // 横轴上限用本班各科满分之和（主三科 150 + 副科 100 → 750）
              data: [classTotalScore.value]
            }
          ]

        },
        true
      )

    }


    // ==================================================
    // 图表二：各科平均成绩
    // ==================================================

    if (subjectAverageChartRef.value) {

      subjectAverageChart = useChart(
        subjectAverageChart,
        subjectAverageChartRef.value
      )


      // 只画这个班真正考的科目。
      // 后端按科目表返回全部科目，没选的班 average_score 为 null；
      // 以前是把所有科目都摆上去、没选的留空位，看着像缺数据，
      // 现在直接不出现。
      const pickedSubjects =
        subjectData.filter(
          item =>
            item.average_score !== null &&
            item.average_score !== undefined
        )


      subjectAverageChart.setOption(
        {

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

              const item =
                pickedSubjects[params[0].dataIndex]

              if (!item) {

                return ''

              }

              return (
                `${item.subject_name}<br>` +
                `平均分：${item.average_score} / ${item.full_score}<br>` +
                `得分率：${subjectRate(item).toFixed(1)}%`
              )

            }
          },

          xAxis: {
            type: 'category',
            data: pickedSubjects.map(
              item => item.subject_name
            ),
            ...axisCommon
          },

          yAxis: {
            type: 'value',
            min: 0,
            max: 100,
            axisLabel: {
              formatter: '{value}%'
            },
            splitLine: {
              lineStyle: { color: RULE }
            },
            ...axisCommon
          },

          series: [
            {
              name: '得分率',
              type: 'bar',
              barMaxWidth: 34,
              itemStyle: {
                color: INK,
                borderRadius: [2, 2, 0, 0]
              },
              // 柱高用得分率，主三科和副科才在同一把尺子上
              data: pickedSubjects.map(
                item => Number(subjectRate(item).toFixed(1))
              )
            }
          ]

        },
        true
      )

    }


    // ==================================================
    // 图表三：成绩分布雷达图（按学科分列成 6 张）
    // --------------------------------------------------
    // 每张图只画一个学科，沿用原来的分布画法：
    // 5 根轴 = 5 个分数段，黑线连人数，带淡填充。
    // 这里只呈现分布，不做任何科目之间的对比。
    // 分数段由后端按「占满分百分比」生成，
    // 所以 150 分制的语文段落是 90分以下/90-104/…，
    // 100 分制的物理仍是 60分以下/60-69/…。
    // ==================================================

    drawDistributionCharts(distributionData)

  } catch (error) {

    console.error(error)

    if (alive) {

      alert(
        '无法连接后端服务器，请确认 FastAPI 正在运行。'
      )

    }

  } finally {

    loading = false

  }

}


// =========================
// 画 6 张成绩分布雷达图
// ------------------------------------------------------------
// 每个学科一张，沿用原来的分布画法：
//   5 根轴 = 5 个分数段，黑线连人数，带淡填充。
// 只呈现分布，不做科目之间的对比。
// =========================

function drawDistributionCharts(items) {

  // 换班之后科目集合可能变化，先把不再需要的图销毁掉，
  // 否则会留下永远不销毁的实例（正是快速切页卡死的成因）。
  distributionCharts.forEach((chart, subjectId) => {

    const stillNeeded =
      items.some(item => item.subject_id === subjectId)

    if (!stillNeeded) {

      if (chart && !chart.isDisposed()) {
        chart.dispose()
      }

      distributionCharts.delete(subjectId)

    }

  })


  items.forEach(item => {

    const el =
      distributionRefs.get(item.subject_id)

    if (!el) {
      return
    }


    const chart = useChart(
      distributionCharts.get(item.subject_id),
      el
    )

    distributionCharts.set(item.subject_id, chart)


    // 这张图里人数最多的那一段，作为雷达的最大刻度
    const maxCount =
      Math.max(
        ...item.bands.map(band => band.count),
        1
      )


    chart.setOption(
      {

        tooltip: {
          trigger: 'item',

          formatter: () =>
            `<b>${item.subject_name}</b>（${item.count} 人）<br>` +
            item.bands
              .map(
                band =>
                  `${band.range}：${band.count} 人`
              )
              .join('<br>')
        },

        radar: {

          center: ['50%', '54%'],

          radius: '62%',

          splitNumber: 4,

          axisName: {
            color: INK_45,
            fontSize: 11
          },

          axisLine: {
            lineStyle: { color: RULE }
          },

          splitLine: {
            lineStyle: { color: RULE }
          },

          splitArea: { show: false },

          indicator: item.bands.map(
            band => ({
              name: band.range,
              max: maxCount
            })
          )

        },

        series: [
          {
            name: item.subject_name,
            type: 'radar',
            symbol: 'circle',
            symbolSize: 4,
            itemStyle: { color: INK },
            lineStyle: { color: INK, width: 1.4 },
            areaStyle: { color: 'rgba(27, 31, 28, .07)' },
            data: [
              {
                value: item.bands.map(band => band.count),
                name: '人数'
              }
            ]
          }
        ]

      },
      true
    )


    // v-for 出来的容器可能在 init 时还没有尺寸，补一次 resize
    chart.resize()

  })

}


// =========================
// 清空图表
// =========================

function clearCharts() {

  ;[
    classAverageChart,
    subjectAverageChart
  ].forEach(chart => {

    if (chart && !chart.isDisposed()) {
      chart.clear()
    }

  })


  distributionCharts.forEach(chart => {

    if (chart && !chart.isDisposed()) {
      chart.clear()
    }

  })

}


// =========================
// 浏览器窗口大小改变
// =========================
//
// 用一个定时器做节流，拖动窗口时不必每一帧都重排三个图表。

let resizeTimer = null


function handleResize() {

  if (resizeTimer) {
    clearTimeout(resizeTimer)
  }


  resizeTimer = setTimeout(() => {

    if (!alive) {
      return
    }

    ;[
      classAverageChart,
      subjectAverageChart
    ].forEach(chart => {

      if (chart && !chart.isDisposed()) {
        chart.resize()
      }

    })


    distributionCharts.forEach(chart => {

      if (chart && !chart.isDisposed()) {
        chart.resize()
      }

    })

  }, 120)

}


// =========================
// 页面加载
// =========================

onMounted(async () => {

  alive = true

  // 监听要在 await 之前注册：
  // 如果在等待接口的过程中页面被切走，onBeforeUnmount 已经跑完了，
  // 之后再注册的这个监听就永远摘不掉（快速切页会越积越多）。
  window.addEventListener(
    'resize',
    handleResize
  )


  // 先拿到班级列表，选中第一个班级之后再画图
  await loadClasses()

  loadCharts()

})


// =========================
// 页面离开
// =========================

onBeforeUnmount(() => {

  alive = false


  window.removeEventListener(
    'resize',
    handleResize
  )


  if (resizeTimer) {
    clearTimeout(resizeTimer)
    resizeTimer = null
  }


  ;[
    classAverageChart,
    subjectAverageChart
  ].forEach(chart => {

    if (chart && !chart.isDisposed()) {
      chart.dispose()
    }

  })


  distributionCharts.forEach(chart => {

    if (chart && !chart.isDisposed()) {
      chart.dispose()
    }

  })


  distributionCharts.clear()

  distributionRefs.clear()


  classAverageChart = null

  subjectAverageChart = null

})

</script>


<style scoped>

/* =========================
   班级选择
   ========================= */

.class-select {
  display: flex;
  align-items: center;
  gap: 9px;
}

.class-select select {
  min-width: 132px;
}


/* =========================
   概览
   ========================= */

.overview {
  display: grid;
  grid-template-columns: minmax(230px, .8fr) 1.4fr;
  align-items: stretch;
}

.overview-lead {
  padding: 30px 28px 26px;
  border-right: 1px solid var(--rule-soft);
}

.overview-lead .display {
  margin: 12px 0 0;
  /* 总分是三位数（如 602.3），字号比全局 .display 收一点，
     否则「分」会被挤到下一行 */
  font-size: clamp(40px, 5vw, 58px);
}

.overview-meta {
  margin: 14px 0 0;
  color: var(--ink-45);
  font-size: 12.5px;
}

.overview-chart {
  padding: 30px 28px 18px;
  display: flex;
  align-items: center;
}

.chart-lead {
  width: 100%;
  height: 96px;
}

.overview-facts {
  grid-column: 1 / -1;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin: 0;
  border-top: 1px solid var(--rule-soft);
}

.overview-facts > div {
  padding: 16px 28px;
}

.overview-facts > div + div {
  border-left: 1px solid var(--rule-soft);
}

.overview-facts dt {
  color: var(--ink-45);
  font-size: 12px;
}

.overview-facts dd {
  margin: 5px 0 0;
  font-size: 16px;
  font-weight: 500;
}


/* =========================
   图表
   ========================= */

.chart {
  width: 100%;
  height: 300px;
}

.chart-radar {
  height: 340px;
}


/* =========================
   成绩分布（按学科分列）
   ========================= */

.distribution-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
}

.distribution-item {
  padding: 16px 12px 8px;
  border-right: 1px solid var(--rule-soft);
  border-bottom: 1px solid var(--rule-soft);
}

/* 每行最后一个不画右边线 */
.distribution-item:nth-child(3n) {
  border-right: 0;
}

/* 最后一行不画下边线 */
.distribution-item:nth-last-child(-n + 3) {
  border-bottom: 0;
}

.distribution-item h4 {
  margin: 0 0 2px;
  text-align: center;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink);
}

.distribution-item h4 em {
  display: block;
  margin-top: 2px;
  font-size: 11.5px;
  font-style: normal;
  font-weight: 400;
  color: var(--ink-25);
}

.distribution-empty {
  grid-column: 1 / -1;
  padding: 32px 0;
  text-align: center;
  color: var(--ink-25);
  font-size: 13px;
}

@media (max-width: 1100px) {
  .distribution-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .distribution-item:nth-child(3n) {
    border-right: 1px solid var(--rule-soft);
  }

  .distribution-item:nth-child(2n) {
    border-right: 0;
  }
}

@media (max-width: 700px) {
  .distribution-grid {
    grid-template-columns: 1fr;
  }

  .distribution-item {
    border-right: 0;
  }
}


/* =========================
   分数分布（旧版列表，已不再使用，保留样式备用）
   ========================= */

.distribution-body {
  display: grid;
  grid-template-columns: minmax(240px, .85fr) 1.15fr;
  gap: 0;
}

.band-list {
  margin: 0;
  padding: 22px;
  list-style: none;
  border-right: 1px solid var(--rule-soft);
}

.band-list li {
  display: grid;
  grid-template-columns: 66px 1fr 38px;
  align-items: center;
  gap: 12px;
  padding: 9px 0;
}

.band-list li + li {
  border-top: 1px solid var(--rule-soft);
}

.band-name {
  color: var(--ink-70);
  font-size: 13px;
}

.band-bar {
  display: block;
  height: 3px;
  background: var(--rule-soft);
  border-radius: 2px;
  overflow: hidden;
}

.band-bar i {
  display: block;
  height: 100%;
  background: var(--ink);
  border-radius: 2px;
  transition: width .5s cubic-bezier(.22, .8, .3, 1);
}

.band-count {
  text-align: right;
  font-size: 13px;
}

.band-empty {
  display: block;
  padding: 24px 0;
  color: var(--ink-25);
  font-size: 13px;
}

.distribution-body > .chart {
  padding: 12px;
}


/* =========================
   响应式
   ========================= */

@media (max-width: 900px) {

  .overview {
    grid-template-columns: 1fr;
  }

  .overview-lead {
    border-right: 0;
    border-bottom: 1px solid var(--rule-soft);
  }

  .overview-facts {
    grid-template-columns: 1fr;
  }

  .overview-facts > div + div {
    border-left: 0;
    border-top: 1px solid var(--rule-soft);
  }

  .distribution-body {
    grid-template-columns: 1fr;
  }

  .band-list {
    border-right: 0;
    border-bottom: 1px solid var(--rule-soft);
  }

}

</style>
