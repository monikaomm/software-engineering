<template>
  <div class="page">

    <div class="page-title">

      <div>
        <h2>批量录入</h2>
        <p>一屏填完一个班级的所有科目成绩，留空的格子不会提交。</p>
      </div>

      <div class="select-card">
        <label for="batch-class">班级</label>

        <select
          id="batch-class"
          v-model="selectedClassId"
          @change="loadStudents"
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


    <!-- 成绩录入表 -->
    <div class="score-card">

      <div class="score-header">

        <div class="head-left">

          <h3>成绩录入表</h3>

          <span class="head-class">
            {{ getClassName() }}
          </span>

        </div>

        <span>
          共 {{ students.length }} 名学生 · {{ subjects.length }} 门科目
        </span>

      </div>


      <!-- 导入 / 导出 -->
      <div class="import-bar">

        <span class="import-hint">
          可以用 CSV 批量导入：先「下载导入模板」，填好后「导入 CSV」，
          数据会填进下面的表格，核对无误再点「保存全部成绩」。
        </span>

        <div class="import-tools">

          <button
            class="ghost-button"
            :disabled="students.length === 0"
            @click="downloadTemplate"
          >
            下载导入模板
          </button>

          <button
            class="ghost-button"
            :disabled="students.length === 0"
            @click="triggerImport"
          >
            导入 CSV
          </button>

          <input
            ref="fileInputRef"
            type="file"
            accept=".csv,text/csv"
            class="file-input"
            @change="importCsv"
          />

        </div>

      </div>


      <div class="table-scroll" ref="tableWrapRef" :style="stickyStyle">
        <table>

          <thead>

            <tr>

              <th class="c1">序号</th>

              <th class="c2">学号</th>

              <th class="c3">姓名</th>

              <th
                v-for="subject in subjects"
                :key="subject.id"
                class="col-subject"
              >
                {{ subject.subject_name }}
                <em>满分 {{ subject.full_score }}</em>
              </th>

            </tr>

          </thead>


          <tbody>

            <tr
              v-for="(student, index) in students"
              :key="student.id"
            >

              <td class="c1 cell-muted num">
                {{ index + 1 }}
              </td>

              <td class="c2 num">
                {{ student.student_no }}
              </td>

              <td class="c3 cell-key">
                {{ student.name }}
              </td>


              <td
                v-for="subject in subjects"
                :key="subject.id"
                :class="{
                  'col-off': isNotSelected(student.id, subject.id),
                  'col-full': isFullLocked(student.id, subject.id)
                }"
              >

                <!-- 没选这一科：直接说明，不给输入框，避免误录 -->
                <span
                  v-if="isNotSelected(student.id, subject.id)"
                  class="not-selected"
                >
                  未选此科
                </span>

                <!-- 已经填满 6 科：剩下的格子锁住，不能再填出第 7 科 -->
                <span
                  v-else-if="isFullLocked(student.id, subject.id)"
                  class="not-selected is-full"
                >
                  已满 6 科
                </span>

                <input
                  v-else
                  :value="scoreForm[student.id]?.[subject.id] ?? ''"
                  type="number"
                  min="0"
                  :max="subject.full_score"
                  :class="{
                    'is-warn': cellTone(student.id, subject) === 'warning',
                    'is-danger': cellTone(student.id, subject) === 'danger'
                  }"
                  :placeholder="`0-${subject.full_score}`"
                  @input="
                    setScore(
                      student.id,
                      subject.id,
                      $event.target.value
                    )
                  "
                />

              </td>

            </tr>


            <tr v-if="students.length === 0">

              <td
                :colspan="3 + subjects.length"
                class="empty"
              >
                这个班级还没有学生
                <span class="empty-note">先到「学生管理」添加学生</span>
              </td>

            </tr>

          </tbody>

        </table>
      </div>


      <!-- 操作按钮 -->
      <div class="actions">

        <button
          class="save-button"
          @click="saveScores"
        >
          保存全部成绩
        </button>


        <button
          class="clear-button"
          @click="clearScores"
        >
          恢复原数据
        </button>

      </div>

    </div>


    <!-- 操作说明 -->
    <div class="tip-card">

      <h3>怎么用</h3>

      <p>
        选择班级后，表格会列出该班全部学生和所有科目。
      </p>

      <p>
        直接在格子里填分数，可以用 Tab 键在格子之间移动。
      </p>

      <p>
        留空表示这一科暂不录入，保存时会跳过。
      </p>

      <p>
        学生没有选的科目会显示「未选此科」，并且不提供输入框。
      </p>

      <p>
        每个学生固定 6 科：语文、数学、外语 3 门必选，
        物理和历史 2 选 1，化学、生物、政治、地理、技术等再选科目 n 选 2。
        同一个班必须用同一套组合，不能只有个别学生多一科或少一科；
        要开新的选科组合，请到「班级管理」新建一个班级。
      </p>

      <p>
        「恢复原数据」会丢弃这次的改动，回到保存前的分数。
      </p>

    </div>

  </div>
</template>


<script setup>

import {
  ref,
  reactive,
  computed,
  onMounted,
  onBeforeUnmount,
  nextTick
} from 'vue'

const selectedClassId = ref(null)

const classes = ref([])

const students = ref([])

const subjects = ref([])

// ========================
// 冻结列偏移
// ------------------------------------------------------------
// 横向滚动时「序号 / 学号 / 姓名」三列冻结。
// 这三列的宽度由浏览器按内容分配，所以在样式里把 left 偏移
// 写死会和对不上的实际宽度错开，后面的列就会被压住（穿模）。
// 这里量出真实宽度，用 CSS 变量交给样式。
// ========================

const tableWrapRef = ref(null)

// 页面是否还在：等接口/等 nextTick 的过程中可能已经被切走
let alive = false

const sticky = reactive({
  c2: 0,
  c3: 0
})

const stickyStyle = computed(() => ({
  '--stick-2': `${sticky.c2}px`,
  '--stick-3': `${sticky.c3}px`
}))

let wrapObserver = null

function measureSticky() {

  const wrap = tableWrapRef.value

  if (!wrap) {
    return
  }

  const cells =
    wrap.querySelectorAll('thead th')

  if (cells.length < 3) {
    return
  }

  // 用宽度累加，而不是取位置：
  // 列一旦处于冻结状态，它的位置就已经被 left 改过了。
  const first =
    cells[0].getBoundingClientRect().width

  const second =
    cells[1].getBoundingClientRect().width

  sticky.c2 = Math.round(first)

  sticky.c3 = Math.round(first + second)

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

    alert('获取班级数据失败')

  }

}

const scoreForm = reactive({})

// 保存每个成绩对应的数据库 ID
// 结构：
// scoreIds[学生ID][科目ID] = 成绩ID

const scoreIds = reactive({})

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

    // 科目列变多/变少都会改变列宽，重新量一次冻结列偏移
    await nextTick()

    measureSticky()

  } catch (error) {

    console.error(error)

    alert('获取科目数据失败')

  }

}

// ========================
// 获取学生
// ========================

async function loadStudents() {

  // 班级还没取到（或一个班级都没有）时不要发请求：
  // class_id=null 会被后端判成 422，返回的不是数组，
  // 后面的 createScoreForm 会直接崩掉。
  if (selectedClassId.value === null) {

    students.value = []

    createScoreForm()

    return

  }

  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/students?class_id=${selectedClassId.value}`
      )

    students.value =
      await response.json()

    // 学生到位的这一刻就把表格骨架建好。
    // 否则 Vue 会先用「有学生、但 scoreForm 里还没有对应行」的状态渲染一次，
    // 模板读到 scoreForm[student.id][subject.id] 就会抛
    // TypeError: Cannot read properties of undefined。
    createScoreForm()

    await nextTick()

    measureSticky()

    await loadExistingScores()

  } catch (error) {

    console.error(error)

    alert(
      '无法获取学生数据，请确认后端正在运行。'
    )

  }

}

// ========================
// 获取已经存在的成绩
// ========================

async function loadExistingScores() {

  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/scores?class_id=${selectedClassId.value}`
      )

    const scores =
      await response.json()

    // 先创建空表格

    createScoreForm()

    // 把数据库中的成绩填进去

    scores.forEach(item => {

      if (!scoreForm[item.student_id]) {
        scoreForm[item.student_id] = {}
      }

      if (!scoreIds[item.student_id]) {
        scoreIds[item.student_id] = {}
      }

      // 统一走 setScore：科目这一层缺行也能自己补上，
      // 不再直接下标赋值导致 undefined 报错。
      setScore(
        item.student_id,
        item.subject_id,
        item.score
      )

      scoreIds[item.student_id][item.subject_id] =
        item.id

    })

  } catch (error) {

    console.error(error)

    alert('获取已有成绩失败')

  }

}

// ========================
// 每人固定 6 科（语数外 3 门 + 首选 1 门 + 再选 2 门）
// ------------------------------------------------------------
// 新建的班还没有定型组合时，库里「这个学生一科都没有」，
// 界面上 10 个格子全都是可填的 —— 不拦的话就会填出第 7 科。
// ========================

const MAX_SUBJECTS = 6


function hasValue(studentId, subjectId) {

  const raw = scoreForm[studentId]?.[subjectId]

  return raw !== '' && raw !== null && raw !== undefined

}


// 这名学生已经填了分数的科目数（没选的科目不算）
function filledCount(studentId) {

  return subjects.value.filter(
    subject =>
      !isNotSelected(studentId, subject.id) &&
      hasValue(studentId, subject.id)
  ).length

}


// 已经填满 6 科：其余空格子锁住，不允许再填第 7 科
function isFullLocked(studentId, subjectId) {

  if (hasValue(studentId, subjectId)) {
    return false
  }

  return filledCount(studentId) >= MAX_SUBJECTS

}


// ========================
// 写入单元格
// ------------------------------------------------------------
// 表格用 :value + @input 手动绑定，不再用 v-model。
// v-model 在这种嵌套下标（scoreForm[studentId][subjectId]）
// 上只要中间一层不存在就会抛错，这里统一走这个函数，
// 缺哪一层就补哪一层。
//
// 返回 false 表示这一格被「每人 6 科」规则挡住了。
// ========================

function setScore(studentId, subjectId, value) {

  if (!scoreForm[studentId]) {
    scoreForm[studentId] = {}
  }

  const isEmpty =
    value === '' ||
    value === null ||
    value === undefined

  if (
    !isEmpty &&
    !hasValue(studentId, subjectId) &&
    isFullLocked(studentId, subjectId)
  ) {
    return false
  }

  scoreForm[studentId][subjectId] = value

  return true

}


// ========================
// 这个学生选了什么科目
// ------------------------------------------------------------
// 库里没有选科表，「选了哪些科」就等于 score 表里存在哪些科目行。
//
// 注意：createScoreForm 会给每个学生把全部科目的 key 都建出来，
// 值统一是 null，所以不能只看 key 存不存在，
// 必须挑出「有真实成绩行 id」的那些科目。
//
// 返回 null 表示这名学生一条成绩都没有（比如刚加进来的新学生），
// 这种情况不做限制，让老师能正常录入。
// ========================

function selectedIdsOf(studentId) {

  const ids = scoreIds[studentId]

  if (!ids) {
    return null
  }

  const keys =
    Object.keys(ids).filter(
      key =>
        ids[key] !== null &&
        ids[key] !== undefined
    )

  return keys.length === 0 ? null : keys

}


function isNotSelected(studentId, subjectId) {

  const ids = selectedIdsOf(studentId)

  if (!ids) {
    return false
  }

  return !ids.includes(String(subjectId))

}


// ========================
// 单元格高亮：异常分数标记
// ------------------------------------------------------------
// 低于满分 50% 标红、低于 60% 标黄，超出范围也标红。
// ========================

function cellTone(studentId, subject) {

  const raw = scoreForm[studentId]?.[subject.id]

  if (raw === '' || raw === null || raw === undefined) {
    return ''
  }

  const value = Number(raw)

  const full = Number(subject.full_score) || 100

  if (isNaN(value) || value < 0 || value > full) {
    return 'danger'
  }

  const rate = (value / full) * 100

  if (rate < 50) {
    return 'danger'
  }

  if (rate < 60) {
    return 'warning'
  }

  return ''

}


// ========================
// 下载导入模板（就是当前这张表）
// ========================

const fileInputRef = ref(null)


function downloadTemplate() {

  const header = [
    '学号',
    '姓名',
    ...subjects.value.map(subject => subject.subject_name)
  ]

  const lines = students.value.map(student => [

    student.student_no,
    student.name,

    ...subjects.value.map(subject => {

      const raw = scoreForm[student.id]?.[subject.id]

      return raw === '' || raw === null || raw === undefined
        ? ''
        : raw

    })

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

  link.download =
    `成绩导入模板_${getClassName()}_${new Date().toISOString().slice(0, 10)}.csv`

  document.body.appendChild(link)

  link.click()

  document.body.removeChild(link)

  URL.revokeObjectURL(url)

}


// ========================
// 导入 CSV
// ------------------------------------------------------------
// 文件只负责「填表」，真正写库还是走「保存全部成绩」，
// 这样老师可以先核对再提交。
// ========================

function triggerImport() {
  fileInputRef.value?.click()
}


// 极简 CSV 解析：支持逗号、双引号包裹、CRLF、开头的 BOM
function parseCsv(text) {

  const clean = String(text).replace(/^\ufeff/, '')

  const rows = []

  let row = []
  let field = ''
  let inQuotes = false

  for (let i = 0; i < clean.length; i++) {

    const ch = clean[i]

    if (inQuotes) {

      if (ch === '"') {

        if (clean[i + 1] === '"') {
          field += '"'
          i++
        } else {
          inQuotes = false
        }

      } else {
        field += ch
      }

      continue

    }

    if (ch === '"') {
      inQuotes = true
    } else if (ch === ',') {
      row.push(field)
      field = ''
    } else if (ch === '\n') {
      row.push(field)
      rows.push(row)
      row = []
      field = ''
    } else if (ch !== '\r') {
      field += ch
    }

  }

  row.push(field)
  rows.push(row)

  return rows.filter(
    cells => cells.some(cell => String(cell).trim() !== '')
  )

}


function importCsv(event) {

  const file = event.target.files?.[0]

  // 清空以便连续导入同一个文件
  event.target.value = ''

  if (!file) {
    return
  }

  const reader = new FileReader()

  reader.onload = () => {

    try {
      applyImportedCsv(String(reader.result))
    } catch (error) {

      console.error(error)

      alert('导入失败：文件无法解析，请确认是 CSV 格式（可用「下载导入模板」作为样板）。')

    }

  }

  reader.readAsText(file, 'utf-8')

}


function applyImportedCsv(text) {

  const rows = parseCsv(text)

  if (rows.length < 2) {

    alert('文件里没有数据行。表头应为：学号,姓名,语文,数学,…')

    return

  }

  const header = rows[0].map(cell => String(cell).trim())

  const noIndex = header.indexOf('学号')

  const nameIndex = header.indexOf('姓名')

  if (noIndex === -1 && nameIndex === -1) {

    alert('表头里至少要有「学号」或「姓名」一列。')

    return

  }

  // 每个列对应哪个科目（按科目名匹配，认不出来的列忽略）
  const columnSubjects = header.map(name =>

    subjects.value.find(
      subject => subject.subject_name === name
    ) || null

  )

  let filled = 0

  const unknownStudents = []
  const badCells = []
  const skippedNotSelected = []
  const skippedOverLimit = []

  rows.slice(1).forEach((cells, rowIndex) => {

    const studentNo =
      noIndex >= 0 ? String(cells[noIndex] ?? '').trim() : ''

    const studentName =
      nameIndex >= 0 ? String(cells[nameIndex] ?? '').trim() : ''


    const student =
      studentNo
        ? students.value.find(
            item => String(item.student_no) === studentNo
          )
        : students.value.find(
            item => item.name === studentName
          )


    if (!student) {

      unknownStudents.push(
        studentNo || studentName || `第 ${rowIndex + 2} 行`
      )

      return

    }


    columnSubjects.forEach((subject, columnIndex) => {

      if (!subject) {
        return
      }

      const raw = String(cells[columnIndex] ?? '').trim()

      if (raw === '') {
        return
      }

      const value = Number(raw)

      if (isNaN(value)) {

        badCells.push(
          `${student.name} ${subject.subject_name}「${raw}」不是数字`
        )

        return

      }

      if (value < 0 || value > Number(subject.full_score)) {

        badCells.push(
          `${student.name} ${subject.subject_name} ${value} 超出 0-${subject.full_score}`
        )

        return

      }

      if (isNotSelected(student.id, subject.id)) {

        skippedNotSelected.push(
          `${student.name}-${subject.subject_name}`
        )

        return

      }

      // 每人 6 科：已经满 6 科的学生，后面的科目一律跳过
      if (setScore(student.id, subject.id, value) === false) {

        skippedOverLimit.push(
          `${student.name}-${subject.subject_name}`
        )

        return

      }

      filled++

    })

  })


  const lines = [`导入完成（还没写库）：共填入 ${filled} 格。`]

  if (skippedNotSelected.length > 0) {

    lines.push(
      `\n跳过 ${skippedNotSelected.length} 格（学生没选这一科）：` +
      skippedNotSelected.slice(0, 5).join('、') +
      (skippedNotSelected.length > 5 ? ' …' : '')
    )

  }

  if (skippedOverLimit.length > 0) {

    lines.push(
      `\n跳过 ${skippedOverLimit.length} 格（该生已经满 6 科）：` +
      skippedOverLimit.slice(0, 5).join('、') +
      (skippedOverLimit.length > 5 ? ' …' : '')
    )

  }

  if (unknownStudents.length > 0) {

    lines.push(
      `\n学号/姓名匹配不到 ${unknownStudents.length} 行：` +
      unknownStudents.slice(0, 5).join('、') +
      (unknownStudents.length > 5 ? ' …' : '')
    )

  }

  if (badCells.length > 0) {

    lines.push(
      `\n数据有问题 ${badCells.length} 格：` +
      badCells.slice(0, 5).join('；') +
      (badCells.length > 5 ? ' …' : '')
    )

  }

  lines.push('\n\n请核对表格后点「保存全部成绩」写库。')

  alert(lines.join(''))

}


// ========================
// 创建空表格
// ========================

function createScoreForm() {

  // 清空成绩

  Object.keys(scoreForm).forEach(
    key => {
      delete scoreForm[key]
    }
  )

  // 清空成绩 ID

  Object.keys(scoreIds).forEach(
    key => {
      delete scoreIds[key]
    }
  )

  students.value.forEach(student => {

    scoreForm[student.id] = {}

    scoreIds[student.id] = {}

    subjects.value.forEach(subject => {

      scoreForm[student.id][subject.id] = ''

      scoreIds[student.id][subject.id] = null

    })

  })

}

// ========================
// 班级名称
// ========================

function getClassName() {

  const item =
    classes.value.find(
      item => item.id === selectedClassId.value
    )

  return item ? item.class_name : '—'

}

// ========================
// 保存成绩
// ========================

async function saveScores() {

  // 提交前再数一遍：每人最多 6 科
  // （界面上的格子已经锁了，但 CSV 导入等路径也要兜住）
  const overLimit = students.value
    .map(student => ({
      name: student.name,
      count: filledCount(student.id)
    }))
    .filter(item => item.count > MAX_SUBJECTS)

  if (overLimit.length > 0) {

    alert(
      `每个学生固定 6 科，下面这些学生填多了：\n\n` +
      overLimit
        .map(item => `${item.name}：${item.count} 科`)
        .join('\n') +
      `\n\n请把多余的格子清空再保存。\n` +
      `选科规则：语文、数学、外语 3 门必选，` +
      `物理/历史 2 选 1，其余再选科目（含新增课程）n 选 2。`
    )

    return

  }


  const newScores = []

  const updateScores = []

  let hasInvalidScore = false

  students.value.forEach(student => {

    subjects.value.forEach(subject => {

      // 这个学生没选这一科：界面上就没有输入框，也不该提交
      if (isNotSelected(student.id, subject.id)) {
        return
      }

      const value =
        scoreForm[student.id]?.[subject.id]

      // 空白不处理

      if (
        value === '' ||
        value === null ||
        value === undefined
      ) {

        return

      }

      const score =
        Number(value)

      // 成绩合法性检查

      if (
        isNaN(score) ||
        score < 0 ||
        score > Number(subject.full_score)
      ) {

        alert(
          `${student.name} 的 ${subject.subject_name} 成绩不合法`
        )

        hasInvalidScore = true

        return

      }

      const existingScoreId =
        scoreIds[student.id]?.[subject.id]

      // 已存在 → 修改

      if (existingScoreId) {

        updateScores.push({

          id:
            existingScoreId,

          score:
            score

        })

      }

      // 不存在 → 新增

      else {

        newScores.push({

          student_id:
            student.id,

          subject_id:
            subject.id,

          score:
            score

        })

      }

    })

  })

  if (hasInvalidScore) {
    return
  }

  if (
    newScores.length === 0 &&
    updateScores.length === 0
  ) {

    alert('没有需要保存的成绩')

    return

  }

  try {

    let newSuccess = 0

    let newFail = 0

    let updateSuccess = 0

    let updateFail = 0

    // ========================
    // 新增成绩
    // ========================

    if (newScores.length > 0) {

      const response =
        await fetch(
          'http://127.0.0.1:8000/api/scores/batch',
          {

            method: 'POST',

            headers: {
              'Content-Type':
                'application/json'
            },

            body:
              JSON.stringify({
                scores:
                  newScores
              })

          }
        )

      const data =
        await response.json()

      newSuccess =
        data.success_count

      newFail =
        data.fail_count

    }

    // ========================
    // 修改成绩
    // ========================

    if (updateScores.length > 0) {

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
                  updateScores
              })

          }
        )

      const data =
        await response.json()

      updateSuccess =
        data.success_count

      updateFail =
        data.fail_count

    }

    alert(
      `保存完成！\n新增成功：${newSuccess} 条\n修改成功：${updateSuccess} 条\n失败：${newFail + updateFail} 条`
    )

    // 重新读取数据库

    await loadExistingScores()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}

// ========================
// 清空输入
// ========================

async function clearScores() {

  const confirmed =
    confirm(
      '确定要清空当前表格中的成绩吗？'
    )

  if (!confirmed) {
    return
  }

  await loadExistingScores()

}

// ========================
// 初始化
// ========================

onMounted(async () => {

  alive = true

  // 视口变化或左侧导航收起/展开都会改变表格可用宽度，
  // 列宽跟着变，冻结偏移要重新量。
  wrapObserver = new ResizeObserver(measureSticky)

  await nextTick()

  // 等这一帧的过程中页面可能已经被切走，此时不要再碰 DOM
  if (!alive) {
    return
  }

  if (tableWrapRef.value) {
    wrapObserver.observe(tableWrapRef.value)
  }

  await loadClasses()

  await loadSubjects()

  await loadStudents()

})


// ========================
// 离开页面
// ========================

onBeforeUnmount(() => {

  alive = false

  if (wrapObserver) {

    wrapObserver.disconnect()

    wrapObserver = null

  }

})

</script>

<style scoped>

/* =========================
   班级选择
   ========================= */

.select-card {
  display: flex;
  align-items: center;
  gap: 9px;

  padding: 0;
  margin: 0;
  border: 0;
  background: transparent;
}

.select-card select {
  min-width: 140px;
}


/* =========================
   录入表
   ========================= */

.score-card {
  margin-bottom: 18px;
}

.head-left {
  display: flex;
  align-items: baseline;
  gap: 11px;
}

.head-class {
  color: var(--ink-45);
  font-size: 12.5px;
}

/* =========================
   导入 / 导出
   ========================= */

.import-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;

  padding: 12px 22px;
  border-bottom: 1px solid var(--rule-soft);
  background: var(--sheet-2);
}

.import-hint {
  max-width: 62ch;
  color: var(--ink-45);
  font-size: 12.5px;
  line-height: 1.6;
}

.import-tools {
  display: flex;
  gap: 9px;
}

.ghost-button:disabled {
  color: var(--ink-25);
  cursor: not-allowed;
}

/* 隐藏原生文件选择框，点按钮触发 */
.file-input {
  display: none;
}

/* 异常分数：低于满分 60% 标黄，低于 50% 或超范围标红 */
td input.is-warn {
  border-color: var(--watch);
  background: var(--watch-wash);
}

td input.is-danger {
  border-color: var(--risk);
  background: var(--risk-wash);
}

/* 科目表头：名称 + 满分 */
.col-subject {
  min-width: 92px;
}

.col-subject em {
  display: block;
  margin-top: 1px;
  color: var(--ink-25);
  font-size: 11px;
  font-style: normal;
  font-weight: 400;
}

thead th.col-subject {
  height: 46px;
}

/* 没选的科目：整格压暗，只留一行说明，不给输入框 */
td.col-off {
  background: var(--sheet-2);
}

.not-selected {
  display: inline-block;
  padding: 0 2px;
  color: var(--ink-25);
  font-size: 11.5px;
  white-space: nowrap;
}

tbody tr:hover td.col-off {
  background: var(--sheet-2);
}

/* 已经填满 6 科的格子：锁住，不能再填第 7 科 */
td.col-full {
  background: var(--sheet-2);
}

.not-selected.is-full {
  color: var(--ink-45);
  background: var(--watch-wash);
  border-radius: 3px;
  padding: 1px 5px;
}

/* 前三列冻结，横向滚动时不丢失学生身份。
   偏移量由脚本量出来后经 CSS 变量传入，不能写成固定像素：
   列宽是浏览器按内容分配的，写死会和实际宽度错开，后一列就压住前一列。 */
.c1,
.c2,
.c3 {
  position: sticky;
  z-index: 1;
  background: var(--sheet);
}

.c1 {
  left: 0;
}

.c2 {
  left: var(--stick-2, 56px);
}

.c3 {
  left: var(--stick-3, 176px);
  /* 右侧投影：冻结列是浮在滚动内容之上的，被压住的那半截列
     用投影交代清楚，否则看着像画面错了 */
  box-shadow:
    inset -1px 0 0 var(--rule-soft),
    6px 0 8px -6px rgba(27, 31, 28, .3);
}

tbody tr:hover .c1,
tbody tr:hover .c2,
tbody tr:hover .c3 {
  background: var(--sheet-2);
}

/* 科目列收窄一点，六个科目尽量一屏放下，少滚动就少穿模 */
.score-card th.col-subject,
.score-card td.col-subject {
  padding: 0 8px;
}

.score-card table input {
  width: 74px;
  height: 30px;
  text-align: center;
}

.score-card table input:focus {
  background: var(--sheet-2);
}

/* 操作 */
.actions {
  display: flex;
  gap: 10px;
  padding: 16px 22px;
  border-top: 1px solid var(--rule-soft);
  background: var(--sheet-2);
  border-radius: 0 0 var(--r-lg) var(--r-lg);
}


/* =========================
   说明
   ========================= */

.tip-card {
  padding: 20px 24px;
  margin-bottom: 0;
  background: transparent;
  border-style: dashed;
}

.tip-card h3 {
  margin: 0 0 10px;
  font-size: 13.5px;
  font-weight: 600;
}

.tip-card p {
  margin: 0;
  padding: 5px 0;
  max-width: 62ch;
  color: var(--ink-45);
  font-size: 13px;
}

</style>
