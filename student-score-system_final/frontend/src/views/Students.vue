<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>学生管理</h2>
        <p>维护学生名册，按班级查看、新增、修改或删除。</p>
      </div>

      <button
        class="add-button"
        @click="showAddForm"
      >
        添加学生
      </button>
    </div>


    <!-- 添加 / 修改学生 -->
    <div
      v-if="showForm"
      class="form-card"
    >

      <div class="sheet-bar">
        <h3>
          {{ editingStudentId ? '修改学生' : '添加学生' }}
        </h3>

        <span>学号与姓名为必填</span>
      </div>


      <div class="form-grid">

        <div class="form-item">
          <label>学号</label>

          <input
            v-model="form.student_no"
            placeholder="例如 2024010101"
          />
        </div>


        <div class="form-item">
          <label>姓名</label>

          <input
            v-model="form.name"
            placeholder="例如 李思远"
          />
        </div>


        <div class="form-item">
          <label>性别</label>

          <select v-model="form.gender">

            <option value="">
              未填写
            </option>

            <option value="男">
              男
            </option>

            <option value="女">
              女
            </option>

          </select>
        </div>


        <div class="form-item">
          <label>班级</label>

          <select v-model="form.class_id">

            <option
              v-for="item in classes"
              :key="item.id"
              :value="item.id"
            >
              {{ item.class_name }}
            </option>

          </select>
        </div>


        <div class="form-item">
          <label>电话</label>

          <input
            v-model="form.phone"
            placeholder="选填"
          />
        </div>

      </div>


      <div class="form-buttons">

        <button
          class="save-button"
          @click="saveStudent"
        >
          {{ editingStudentId ? '保存修改' : '保存' }}
        </button>

        <button
          class="cancel-button"
          @click="cancelForm"
        >
          取消
        </button>

      </div>

    </div>


    <!-- 学生列表 -->
    <div class="student-card">

      <div class="list-header">

        <h3>
          学生名册
          <span class="count num">{{ visibleStudents.length }}</span>
          <span
            v-if="keyword.trim()"
            class="count-note"
          >
            / 共 {{ students.length }} 人
          </span>
        </h3>

        <div class="list-tools">

          <input
            v-model="keyword"
            type="text"
            class="student-search"
            placeholder="搜姓名 / 学号"
          />

          <label for="stu-class">班级</label>

          <select
            id="stu-class"
            v-model="selectedClassId"
            @change="loadStudents"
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

          <button @click="loadStudents">
            刷新
          </button>
        </div>

      </div>


      <div class="table-scroll">
        <table>

          <thead>

            <tr>
              <th class="col-id">编号</th>
              <th>学号</th>
              <th>姓名</th>
              <th>性别</th>
              <th>班级</th>
              <th>电话</th>
              <th class="col-act">操作</th>
            </tr>

          </thead>


          <tbody>

            <tr
              v-for="(student, index) in pagedStudents"
              :key="student.id"
            >

              <td class="col-id cell-muted num">
                {{ (page - 1) * PAGE_SIZE + index + 1 }}
              </td>

              <td class="num">
                {{ student.student_no }}
              </td>

              <td class="cell-key">
                {{ student.name }}
              </td>

              <td>
                {{ student.gender || '—' }}
              </td>

              <td>
                {{ getClassName(student.class_id) }}
              </td>

              <td class="num">
                {{ student.phone || '—' }}
              </td>

              <td class="actions col-act">

                <button
                  class="edit-button"
                  @click="editStudent(student)"
                >
                  修改
                </button>

                <button
                  class="delete-button"
                  @click="deleteStudent(student.id)"
                >
                  删除
                </button>

              </td>

            </tr>


            <tr v-if="visibleStudents.length === 0">

              <td
                colspan="7"
                class="empty"
              >
                <template v-if="keyword.trim()">
                  没有匹配「{{ keyword.trim() }}」的学生
                  <span class="empty-note">按姓名或学号搜索，例如「李思远」或「20260101」</span>
                </template>

                <template v-else>
                  这个班级还没有学生
                  <span class="empty-note">用右上角的「添加学生」开始建立名册</span>
                </template>
              </td>

            </tr>

          </tbody>

        </table>
      </div>


      <Pager
        v-model:page="page"
        :total="visibleStudents.length"
        :page-size="PAGE_SIZE"
      />

    </div>

  </div>
</template>


<script setup>

import { ref, computed, watch, onMounted } from 'vue'

import Pager from '../components/Pager.vue'


// 每页条数（全校 1300+ 人，一次全渲染会白屏几秒）
const PAGE_SIZE = 50


const students = ref([])

// 班级列表来自接口，页面里不再写死班级
const classes = ref([])

const selectedClassId = ref(null)

// 按姓名 / 学号搜索（本地过滤，名册本来就已经全部取回来了）
const keyword = ref('')

const page = ref(1)


const visibleStudents = computed(() => {

  const key = keyword.value.trim().toLowerCase()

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


const pagedStudents = computed(() => {

  const start = (page.value - 1) * PAGE_SIZE

  return visibleStudents.value.slice(start, start + PAGE_SIZE)

})


// 关键字或班级变化后回到第一页
watch(visibleStudents, () => {
  page.value = 1
})

const showForm = ref(false)

const editingStudentId = ref(null)


const form = ref({

  student_no: '',

  name: '',

  gender: '',

  class_id: null,

  phone: ''

})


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

    // 新增学生时默认落在第一个班级
    if (
      classes.value.length > 0 &&
      form.value.class_id === null
    ) {

      form.value.class_id =
        classes.value[0].id

    }

  } catch (error) {

    console.error(error)

  }

}


function getClassName(classId) {

  const item =
    classes.value.find(
      item => item.id === classId
    )

  return item ? item.class_name : '未知班级'

}


async function loadStudents() {

  try {

    let url =
      'http://127.0.0.1:8000/api/students'


    if (selectedClassId.value !== null) {

      url +=
        `?class_id=${selectedClassId.value}`

    }


    const response =
      await fetch(url)


    students.value =
      await response.json()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


function showAddForm() {

  editingStudentId.value = null


  form.value = {

    student_no: '',

    name: '',

    gender: '',

    class_id:
      selectedClassId.value || 1,

    phone: ''

  }


  showForm.value = true

}


function editStudent(student) {

  editingStudentId.value =
    student.id


  form.value = {

    student_no:
      student.student_no,

    name:
      student.name,

    gender:
      student.gender || '',

    class_id:
      student.class_id,

    phone:
      student.phone || ''

  }


  showForm.value = true

}


async function saveStudent() {

  if (!form.value.student_no) {

    alert('请输入学号')

    return

  }


  if (!form.value.name) {

    alert('请输入姓名')

    return

  }


  try {

    let response


    if (editingStudentId.value) {

      response =
        await fetch(
          `http://127.0.0.1:8000/api/students/${editingStudentId.value}`,
          {
            method: 'PUT',

            headers: {
              'Content-Type':
                'application/json'
            },

            body:
              JSON.stringify({
                ...form.value,

                class_id:
                  Number(form.value.class_id)
              })
          }
        )

    } else {

      response =
        await fetch(
          'http://127.0.0.1:8000/api/students',
          {
            method: 'POST',

            headers: {
              'Content-Type':
                'application/json'
            },

            body:
              JSON.stringify({
                ...form.value,

                class_id:
                  Number(form.value.class_id)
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
      editingStudentId.value
        ? '学生修改成功'
        : '学生添加成功'
    )


    showForm.value = false

    editingStudentId.value = null


    await loadStudents()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


function cancelForm() {

  showForm.value = false

  editingStudentId.value = null

}


async function deleteStudent(studentId) {

  const confirmed =
    confirm(
      '确定要删除这个学生吗？'
    )


  if (!confirmed) {
    return
  }


  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/students/${studentId}`,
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


    alert('学生删除成功')


    await loadStudents()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


onMounted(async () => {

  // 先拿班级，班级名称、下拉选项、新增表单的默认班级都靠它
  await loadClasses()

  loadStudents()

})

</script>

<style scoped>

.count {
  margin-left: 8px;
  color: var(--ink-25);
  font-size: 12.5px;
  font-weight: 400;
}

/* 搜索命中后补一句「/ 共 N 人」 */
.count-note {
  margin-left: 2px;
  color: var(--ink-25);
  font-size: 12px;
  font-weight: 400;
}

.list-tools {
  display: flex;
  align-items: center;
  gap: 9px;
}

.list-tools select {
  min-width: 124px;
}

.student-search {
  width: 168px;
}

.col-id {
  width: 64px;
}

.col-act {
  width: 130px;
  text-align: right;
}

.actions button + button {
  margin-left: 4px;
}

.student-card {
  margin-bottom: 0;
}

</style>
