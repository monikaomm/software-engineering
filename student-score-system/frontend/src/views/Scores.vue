<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>成绩管理</h2>
        <p>按班级、科目和分数区间查找成绩，并做单条或批量维护。</p>
      </div>

      <button
        class="add-button"
        @click="showAddForm"
      >
        添加成绩
      </button>
    </div>


    <!-- 筛选区域 -->
    <div class="filter-card">

      <div class="filter-grid">

        <div class="filter-item">
          <label for="f-class">班级</label>

          <select
            id="f-class"
            v-model="filters.class_id"
            @change="loadScores"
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
          <label for="f-subject">科目</label>

          <select
            id="f-subject"
            v-model="filters.subject_id"
            @change="loadScores"
          >
            <option :value="null">全部科目</option>

            <option value="total">按总分</option>

            <option
              v-for="subject in subjects"
              :key="subject.id"
              :value="subject.id"
            >
              {{ subject.subject_name }}
            </option>

          </select>
        </div>


        <div class="filter-item filter-range">
          <label>{{ isTotalMode ? '总分区间' : '分数区间' }}</label>

          <div class="range-inputs">
            <input
              v-model="filters.min_score"
              type="number"
              placeholder="最低"
            />

            <span class="range-dash"></span>

            <input
              v-model="filters.max_score"
              type="number"
              placeholder="最高"
            />
          </div>
        </div>

      </div>


      <div class="filter-actions">
        <button
          class="reset-button"
          @click="resetFilters"
        >
          重置
        </button>

        <button
          class="query-button"
          @click="loadScores"
        >
          查询
        </button>
      </div>

    </div>


    <!-- 添加 / 修改成绩 -->
    <div
      v-if="showForm"
      class="form-card"
    >

      <div class="sheet-bar">
        <h3>
          {{ editingScoreId ? '修改成绩' : '添加成绩' }}
        </h3>

        <span>同一学生的同一科目只保留一条成绩</span>
      </div>


      <div class="form-grid">

        <div class="form-item">
          <label>学生</label>

          <select v-model="form.student_id">

            <option
              v-for="student in students"
              :key="student.id"
              :value="student.id"
            >
              {{ student.name }}
              （{{ student.student_no }}）
            </option>

          </select>
        </div>


        <div class="form-item">
          <label>科目</label>

          <select v-model="form.subject_id">

            <option
              v-for="subject in subjects"
              :key="subject.id"
              :value="subject.id"
            >
              {{ subject.subject_name }}{{ !canAddSubject && !hasSubject(subject.id) ? '（已满 6 科，不可加）' : '' }}
            </option>

          </select>
        </div>


        <div class="form-item">
          <label>成绩</label>

          <input
            v-model="form.score"
            type="number"
            min="0"
            :max="formFullScore"
            :placeholder="`0 — ${formFullScore}`"
          />
        </div>

      </div>


      <!-- 该生已选科目 + 选科规则说明 -->
      <p
        v-if="studentSubjects.length > 0"
        class="selection-hint"
      >
        该生已选 {{ studentSubjects.length }} 科：{{ studentSubjectNames }}
        <template v-if="!canAddSubject">
          · <b>已满 6 科，不能再增加科目</b>
        </template>
        · 每个学生固定 6 科；同一个班必须用同一套组合，
        要开新的选科组合请到「班级管理」新建班级
      </p>


      <div class="form-buttons">

        <button
          class="save-button"
          @click="saveScore"
        >
          {{ editingScoreId ? '保存修改' : '保存' }}
        </button>


        <button
          class="cancel-button"
          @click="cancelForm"
        >
          取消
        </button>

      </div>

    </div>


    <!-- 成绩列表 -->
    <div class="score-card">

      <div class="score-header">

        <div class="list-title">

          <h3>成绩</h3>

          <span>
            共 {{ scores.length }} 条，已选 {{ selectedScoreIds.length }} 条
          </span>

        </div>


        <div class="batch">

          <button
            class="export-button"
            :disabled="scores.length === 0"
            @click="exportScores"
          >
            导出 CSV
          </button>


          <button
            class="batch-edit-button"
            @click="updateSelectedScores"
          >
            批量修改
          </button>


          <button
            class="batch-delete-button"
            @click="deleteSelectedScores"
          >
            批量删除
          </button>

        </div>

      </div>


      <!-- 总分视图的说明：总分是算出来的，不能直接改 -->
      <p
        v-if="isTotalMode"
        class="total-hint"
      >
        当前按<b>总分</b>查看：总分是该生各科成绩之和，由系统自动汇总。
        要改分数请把「科目」切到具体某一科，改完总分会自动重算。
      </p>


      <div class="table-scroll">
        <table>

          <thead>

            <tr>

              <th class="col-check">
                <input
                  type="checkbox"
                  :checked="allPageSelected"
                  :disabled="isTotalMode"
                  @change="toggleAllScores($event.target.checked)"
                />
              </th>

              <th class="col-rank">排名</th>
              <th>学号</th>
              <th>姓名</th>
              <th>班级</th>
              <th>科目</th>
              <th class="col-num">成绩</th>
              <th>状态</th>
              <th class="col-act">操作</th>

            </tr>

          </thead>


          <tbody>

            <tr
              v-for="score in pagedScores"
              :key="score.id"
            >

              <td class="col-check">

                <input
                  type="checkbox"
                  :value="score.id"
                  :disabled="isTotalMode"
                  v-model="selectedScoreIds"
                />

              </td>


              <td class="col-rank cell-muted num">
                {{ score.rank }}
              </td>


              <td class="num">
                {{ score.student_no || getStudentNo(score.student_id) }}
              </td>


              <td class="cell-key">
                {{ score.student_name }}
              </td>


              <td>
                {{ score.class_name || getClassName(score.student_id) }}
              </td>


              <td>
                {{ score.subject_name }}
              </td>


              <td class="col-num score-value">
                {{ score.score }}
                <em class="score-full">/ {{ score.full_score }}</em>
              </td>


              <!-- 异常分数标记：低于满分 50% 低分预警，低于 60% 不及格 -->
              <td>
                <span
                  v-if="scoreRate(score) < 50"
                  class="tag danger"
                >
                  低分预警
                </span>

                <span
                  v-else-if="scoreRate(score) < 60"
                  class="tag warning"
                >
                  不及格
                </span>

                <span
                  v-else
                  class="tag normal"
                >
                  正常
                </span>
              </td>


              <td class="actions col-act">

                <button
                  class="edit-button"
                  @click="editScore(score)"
                >
                  修改
                </button>


                <button
                  class="delete-button"
                  @click="deleteScore(score.id)"
                >
                  删除
                </button>

              </td>

            </tr>


            <tr v-if="scores.length === 0">

              <td
                colspan="9"
                class="empty"
              >
                没有符合条件的成绩
                <span class="empty-note">调整筛选条件，或用「重置」回到全部成绩</span>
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

import { ref, computed, watch, onMounted } from 'vue'

import Pager from '../components/Pager.vue'


// 每页条数：成绩动辄上万条，一次全渲染会把主线程卡住
const PAGE_SIZE = 50


// ========================
// 科目满分
// ------------------------------------------------------------
// 语文/数学/外语 150 分，其余副科 100 分。
// 校验、输入框上限都跟着科目走，不能再写死 100。
// ========================

function fullScoreOfSubject(subjectId) {

  const item =
    subjects.value.find(
      subject => subject.id === Number(subjectId)
    )

  const full = Number(item?.full_score)

  return full > 0 ? full : 100

}


// 表单里当前科目的满分
const formFullScore = computed(() =>
  fullScoreOfSubject(form.value.subject_id)
)


// ========================
// 表单里这名学生已经选了什么
// ------------------------------------------------------------
// 现实规则：每个学生固定 6 科（语数外 + 首选 1 + 再选 2），
// 同一个班必须是同一套组合；要开新组合就去新建班级。
//
// 库里没有选科表，「选了哪些科」就等于 score 表里有哪些科目行，
// 所以这里按学生查一次成绩。
// ========================

const studentSubjects = ref([])

const studentSubjectNames = computed(() =>
  studentSubjects.value
    .map(item => item.subject_name)
    .join('、')
)

// 是否还能再加科目（未满 6 科）
const canAddSubject = computed(() =>
  studentSubjects.value.length < 6
)

function subjectName(subjectId) {

  const item =
    subjects.value.find(
      subject => subject.id === Number(subjectId)
    )

  return item ? item.subject_name : '该科目'

}

function hasSubject(subjectId) {

  return studentSubjects.value.some(
    item => item.subject_id === Number(subjectId)
  )

}

async function loadStudentSubjects() {

  const id =
    Number(form.value.student_id)

  if (!id) {
    studentSubjects.value = []
    return
  }

  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/scores?student_id=${id}`
      )

    const data =
      await response.json()

    // 按科目表顺序排，别按接口返回的分数降序（那样提示里的科目是乱的）
    studentSubjects.value =
      (Array.isArray(data) ? data : [])
        .map(
          item => ({
            subject_id: item.subject_id,
            subject_name: item.subject_name
          })
        )
        .sort(
          (a, b) => a.subject_id - b.subject_id
        )

  } catch (error) {

    console.error(error)

    studentSubjects.value = []

  }

}


// ========================
// 数据
// ========================

const scores = ref([])

const students = ref([])

const subjects = ref([])

// 班级列表来自接口，筛选下拉和班级名称都靠它
const classes = ref([])

const selectedScoreIds = ref([])


// ========================
// 筛选条件
// ========================

const filters = ref({

  class_id: null,

  subject_id: null,

  min_score: null,

  max_score: null

})


// 「按总分」是一个查询模式，不是某一科：
// 列表变成每名学生一行（总分 = 各科成绩之和，由系统算出来），
// 所以这个视图里的成绩不能直接改，改单科即可。
const isTotalMode = computed(
  () => filters.value.subject_id === 'total'
)


function explainTotal() {

  alert(
    '总分是各科成绩自动汇总出来的，不能直接修改或删除。\n\n' +
    '请把「科目」切到具体某一科，修改那一科的成绩，' +
    '总分会跟着自动重算。'
  )

}


// ========================
// 表单
// ========================

const showForm = ref(false)

const editingScoreId = ref(null)

const form = ref({

  student_id: null,

  subject_id: null,

  score: null

})


// 表单里换了学生就重新取一次他的选科
// （放在 form 声明之后：watch 创建时会立刻求值一次）
watch(
  () => form.value.student_id,
  () => {
    loadStudentSubjects()
  }
)


// ========================
// 学生
// ========================

async function loadStudents() {

  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/students'
      )

    students.value =
      await response.json()

  } catch (error) {

    console.error(error)

    alert('获取学生数据失败')

  }

}


// ========================
// 科目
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
// 成绩
// ========================

async function loadScores() {

  try {

    // ========================
    // 按总分：走排名接口，每名学生一条
    // ========================

    if (isTotalMode.value) {

      const totalParams = []

      if (filters.value.class_id !== null) {
        totalParams.push(`class_id=${filters.value.class_id}`)
      }

      if (
        filters.value.min_score !== null &&
        filters.value.min_score !== ''
      ) {
        totalParams.push(`min_score=${filters.value.min_score}`)
      }

      if (
        filters.value.max_score !== null &&
        filters.value.max_score !== ''
      ) {
        totalParams.push(`max_score=${filters.value.max_score}`)
      }

      const totalResponse = await fetch(
        'http://127.0.0.1:8000/api/statistics/ranking' +
        (totalParams.length > 0
          ? '?' + totalParams.join('&')
          : '')
      )

      const totalData = await totalResponse.json()

      scores.value = totalData.rows.map(row => ({

        // 总分不是一个可编辑的成绩行，所以没有 id
        id: null,

        rank: row.rank,

        student_id: row.student_id,

        student_no: row.student_no,

        student_name: row.student_name,

        class_id: row.class_id,

        class_name: row.class_name,

        subject_id: null,

        subject_name: '总分',

        score: row.total_score,

        full_score: row.total_full_score,

        subject_count: row.subject_count

      }))

      selectedScoreIds.value = []

      return

    }


    let url =
      'http://127.0.0.1:8000/api/scores'

    const params = []


    if (filters.value.class_id !== null) {

      params.push(
        `class_id=${filters.value.class_id}`
      )

    }


    if (filters.value.subject_id !== null) {

      params.push(
        `subject_id=${filters.value.subject_id}`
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


    if (params.length > 0) {

      url += '?' + params.join('&')

    }


    const response =
      await fetch(url)


    scores.value =
      await response.json()


    selectedScoreIds.value = []

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 重置
// ========================

function resetFilters() {

  filters.value = {

    class_id: null,

    subject_id: null,

    min_score: null,

    max_score: null

  }

  loadScores()

}


// ========================
// 学号
// ========================

function getStudentNo(studentId) {

  const student =
    students.value.find(
      item => item.id === studentId
    )

  return student
    ? student.student_no
    : '-'

}


// ========================
// 班级
// ========================

function getClassName(studentId) {

  const student =
    students.value.find(
      item => item.id === studentId
    )


  if (!student) {
    return '-'
  }


  const item =
    classes.value.find(
      item => item.id === student.class_id
    )


  return item ? item.class_name : '-'

}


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

  }

}


// ========================
// 添加
// ========================

function showAddForm() {

  editingScoreId.value = null


  form.value = {

    student_id:
      students.value.length > 0
        ? students.value[0].id
        : null,

    subject_id:
      subjects.value.length > 0
        ? subjects.value[0].id
        : null,

    score: null

  }


  showForm.value = true

}


// ========================
// 修改
// ========================

function editScore(score) {

  // 总分视图：总分不能直接改
  if (isTotalMode.value) {
    explainTotal()
    return
  }


  editingScoreId.value =
    score.id


  form.value = {

    student_id:
      score.student_id,

    subject_id:
      score.subject_id,

    score:
      score.score

  }


  showForm.value = true

}


// ========================
// 保存
// ========================

async function saveScore() {

  if (!form.value.student_id) {

    alert('请选择学生')

    return

  }


  if (!form.value.subject_id) {

    alert('请选择科目')

    return

  }


  if (
    form.value.score === null ||
    form.value.score === ''
  ) {

    alert('请输入成绩')

    return

  }


  const scoreNumber =
    Number(form.value.score)


  // 满分随科目走：语文/数学/外语 150，其余副科 100
  const fullScore =
    fullScoreOfSubject(form.value.subject_id)


  if (
    isNaN(scoreNumber) ||
    scoreNumber < 0 ||
    scoreNumber > fullScore
  ) {

    alert(
      `成绩必须在 0 到 ${fullScore} 之间`
    )

    return

  }


  // ========================
  // 选科规则：每生固定 6 科、同班同一组合
  // ------------------------------------------------------------
  // 后端也会拦（权威），这里先拦一次，是为了在点保存的当口
  // 就把原因讲清楚，而不是等一个「保存失败」。
  // ========================

  const subjectId =
    Number(form.value.subject_id)

  const alreadyHasThis =
    studentSubjects.value.some(
      item => item.subject_id === subjectId
    )

  if (
    !alreadyHasThis &&
    studentSubjects.value.length >= 6
  ) {

    alert(
      `不能给这名学生增加《${subjectName(subjectId)}》。\n\n` +
      `他/她已经录满 6 科：${studentSubjectNames.value}\n\n` +
      `每个学生的选科固定为 6 科 —— 语文、数学、外语 3 门必选，` +
      `物理/历史 2 选 1，其余再选科目（含新增课程）n 选 2。\n` +
      `同一个班必须用同一套组合；如果要开新的选科组合，` +
      `请到「班级管理」新建一个班级（选的人太少就不建议单独开班）。`
    )

    return

  }


  try {

    let response


    if (editingScoreId.value) {

      response =
        await fetch(
          `http://127.0.0.1:8000/api/scores/${editingScoreId.value}`,
          {
            method: 'PUT',

            headers: {
              'Content-Type':
                'application/json'
            },

            body:
              JSON.stringify({

                student_id:
                  Number(
                    form.value.student_id
                  ),

                subject_id:
                  Number(
                    form.value.subject_id
                  ),

                score:
                  scoreNumber

              })

          }
        )

    } else {

      response =
        await fetch(
          'http://127.0.0.1:8000/api/scores',
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json'
            },

            body:
              JSON.stringify({

                student_id:
                  Number(
                    form.value.student_id
                  ),

                subject_id:
                  Number(
                    form.value.subject_id
                  ),

                score:
                  scoreNumber

              })

          }
        )

    }


    const data =
      await response.json()


    if (!data.success) {

      alert(data.message)

      return

    }


    alert(
      editingScoreId.value
        ? '成绩修改成功'
        : '成绩添加成功'
    )


    showForm.value = false

    editingScoreId.value = null


    await loadScores()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 取消
// ========================

function cancelForm() {

  showForm.value = false

  editingScoreId.value = null

}


// ========================
// 单条删除
// ========================

async function deleteScore(scoreId) {

  // 总分视图：总分不能直接删
  if (isTotalMode.value) {
    explainTotal()
    return
  }


  const confirmed =
    confirm(
      '确定要删除这条成绩吗？'
    )


  if (!confirmed) {
    return
  }


  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/scores/${scoreId}`,
        {
          method: 'DELETE'
        }
      )


    const data =
      await response.json()


    if (!data.success) {

      alert(data.message)

      return

    }


    alert('成绩删除成功')


    await loadScores()

  } catch (error) {

    console.error(error)

    alert('删除成绩失败')

  }

}


// ========================
// 分页
// ========================

const page = ref(1)

const pagedScores = computed(() => {

  const start = (page.value - 1) * PAGE_SIZE

  return scores.value.slice(start, start + PAGE_SIZE)

})


// 筛选条件变了就回到第一页，否则可能停在一个空页上
watch(scores, () => {
  page.value = 1
})


// ========================
// 全选（只针对当前这一页）
// ========================

const allPageSelected = computed(() =>
  pagedScores.value.length > 0 &&
  pagedScores.value.every(
    score => selectedScoreIds.value.includes(score.id)
  )
)


function toggleAllScores(checked) {

  const ids =
    pagedScores.value.map(
      score => score.id
    )

  if (checked) {

    selectedScoreIds.value = [
      ...new Set([
        ...selectedScoreIds.value,
        ...ids
      ])
    ]

  } else {

    selectedScoreIds.value =
      selectedScoreIds.value.filter(
        id => !ids.includes(id)
      )

  }

}


// ========================
// 得分率 / 异常标记
// ========================

function scoreRate(score) {

  const full = Number(score.full_score) || 100

  return (Number(score.score) / full) * 100

}


// ========================
// 导出 CSV
// ------------------------------------------------------------
// 导出的是「当前筛选出来的全部成绩」（不只当前页）。
// 加 BOM 是为了 Excel 打开中文不乱码。
// ========================

function exportScores() {

  if (scores.value.length === 0) {
    return
  }

  const header = [
    '排名', '学号', '姓名', '班级', '科目',
    '成绩', '满分', '得分率', '状态'
  ]

  const statusOf = score => {

    const rate = scoreRate(score)

    if (rate < 50) return '低分预警'
    if (rate < 60) return '不及格'
    return '正常'

  }

  const lines = scores.value.map(score => [

    score.rank,
    score.student_no || getStudentNo(score.student_id),
    score.student_name,
    score.class_name || getClassName(score.student_id),
    score.subject_name,
    score.score,
    score.full_score,
    `${scoreRate(score).toFixed(1)}%`,
    statusOf(score)

  ])

  const escape = value => {

    const text = String(value ?? '')

    return /[",\n]/.test(text)
      ? `"${text.replace(/"/g, '""')}"`
      : text

  }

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
  link.download = `成绩导出_${new Date().toISOString().slice(0, 10)}.csv`

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)


  alert(`已导出 ${scores.value.length} 条成绩到 CSV 文件。`)

}


// ========================
// 批量删除
// ========================

async function deleteSelectedScores() {

  // 总分视图：总分不能直接删
  if (isTotalMode.value) {
    explainTotal()
    return
  }


  if (
    selectedScoreIds.value.length === 0
  ) {

    alert('请先选择要删除的成绩')

    return

  }


  const confirmed =
    confirm(
      `确定要删除选中的 ${selectedScoreIds.value.length} 条成绩吗？`
    )


  if (!confirmed) {
    return
  }


  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/scores/batch',
        {

          method: 'DELETE',

          headers: {
            'Content-Type':
              'application/json'
          },

          body:
            JSON.stringify({
              ids:
                selectedScoreIds.value
            })

        }
      )


    const data =
      await response.json()


    if (!data.success) {

      alert(data.message)

      return

    }


    alert(
      `删除完成：成功 ${data.success_count} 条`
    )


    selectedScoreIds.value = []


    await loadScores()

  } catch (error) {

    console.error(error)

    alert('批量删除失败')

  }

}


// ========================
// 批量修改
// ========================

async function updateSelectedScores() {

  // 总分视图：总分不能直接改
  if (isTotalMode.value) {
    explainTotal()
    return
  }


  if (
    selectedScoreIds.value.length === 0
  ) {

    alert('请先选择要修改的成绩')

    return

  }


  const newScore =
    prompt('请输入新的成绩：')


  if (newScore === null) {
    return
  }


  const scoreNumber =
    Number(newScore)


  // 批量修改可能跨科目，上限取所选成绩里最大的满分
  const selectedRows =
    scores.value.filter(
      item => selectedScoreIds.value.includes(item.id)
    )

  const maxFull = Math.max(
    100,
    ...selectedRows.map(
      item => Number(item.full_score) || 100
    )
  )


  if (
    isNaN(scoreNumber) ||
    scoreNumber < 0 ||
    scoreNumber > maxFull
  ) {

    alert(
      `成绩必须是 0 到 ${maxFull} 之间的数字`
    )

    return

  }


  try {

    const response =
      await fetch(
        'http://127.0.0.1:8000/api/scores/batch',
        {

          method: 'PUT',

          headers: {
            'Content-Type':
              'application/json'
          },

          body:
            JSON.stringify({

              scores:
                selectedScoreIds.value.map(
                  id => ({

                    id: id,

                    score:
                      scoreNumber

                  })
                )

            })

        }
      )


    const data =
      await response.json()


    if (!data.success) {

      alert(data.message)

      return

    }


    alert(
      `修改完成：成功 ${data.success_count} 条`
    )


    selectedScoreIds.value = []


    await loadScores()

  } catch (error) {

    console.error(error)

    alert('批量修改失败')

  }

}


// ========================
// 初始化
// ========================

onMounted(async () => {

  // 班级要在学生之前拿到：表格里的班级名称靠它翻译
  await loadClasses()

  await loadStudents()

  await loadSubjects()

  await loadScores()

})

</script>

<style scoped>

/* =========================
   选科规则提示（表单内）
   ========================= */

.selection-hint {
  margin: 0;
  padding: 12px 22px;
  border-top: 1px solid var(--rule-soft);
  background: var(--watch-wash);
  color: var(--ink-70);
  font-size: 12.5px;
  line-height: 1.7;
}

.selection-hint b {
  color: var(--watch);
  font-weight: 600;
}


/* =========================
   筛选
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

.range-inputs {
  display: flex;
  align-items: center;
  gap: 8px;
}

.range-inputs input {
  width: 92px;
}

.range-dash {
  width: 10px;
  height: 1px;
  background: var(--ink-25);
}

.filter-actions {
  display: flex;
  gap: 9px;
}

.query-button {
  border-color: var(--ink);
  background: var(--ink);
  color: var(--sheet);
}

.query-button:hover {
  background: #2e342f;
  border-color: #2e342f;
}


/* =========================
   列表
   ========================= */

.score-card {
  margin-bottom: 0;
}

.list-title {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.list-title h3 {
  margin: 0;
  font-size: 14.5px;
  font-weight: 600;
}

.list-title span {
  color: var(--ink-45);
  font-size: 12.5px;
}

.batch {
  display: flex;
  gap: 9px;
}

.col-check {
  width: 42px;
}

.col-rank {
  width: 62px;
}

.col-num {
  width: 82px;
}

.col-act {
  width: 130px;
  text-align: right;
}

.actions button + button {
  margin-left: 4px;
}

.score-value {
  font-size: 15px;
  color: var(--ink);
}

/* 成绩后面补上满分，150 分制的科目才不会看着像低分 */
.score-full {
  margin-left: 3px;
  color: var(--ink-25);
  font-size: 11.5px;
  font-style: normal;
  font-weight: 400;
}

/* 导出是次要操作，用细线按钮 */
.export-button:disabled {
  color: var(--ink-25);
  cursor: not-allowed;
}

/* 总分视图的说明条 */
.total-hint {
  margin: 0;
  padding: 12px 22px;
  border-bottom: 1px solid var(--rule-soft);
  background: var(--watch-wash);
  color: var(--ink-70);
  font-size: 12.5px;
  line-height: 1.7;
}

.total-hint b {
  color: var(--ink);
}


@media (max-width: 860px) {

  .filter-card {
    align-items: stretch;
  }

  .filter-actions {
    justify-content: flex-end;
  }

}

</style>
