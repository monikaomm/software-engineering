<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>班级管理</h2>
        <p>班级的名称、年级与班主任。</p>
      </div>

      <button
        class="add-button"
        @click="showAddForm"
      >
        添加班级
      </button>
    </div>


    <!-- 添加 / 修改表单 -->
    <div
      v-if="showForm"
      class="form-card"
    >

      <div class="sheet-bar">
        <h3>
          {{ editingClassId ? '修改班级' : '添加班级' }}
        </h3>

        <span>班级名称为必填</span>
      </div>


      <div class="form-grid">

        <div class="form-item">
          <label>班级名称</label>

          <input
            v-model="form.class_name"
            placeholder="例如 高一1班"
          />
        </div>


        <div class="form-item">
          <label>年级</label>

          <input
            v-model="form.grade"
            placeholder="例如 高一"
          />
        </div>


        <div class="form-item">
          <label>班主任</label>

          <input
            v-model="form.teacher"
            placeholder="例如 张老师"
          />
        </div>

      </div>


      <div class="form-buttons">

        <button
          class="save-button"
          @click="saveClass"
        >
          {{ editingClassId ? '保存修改' : '保存' }}
        </button>


        <button
          class="cancel-button"
          @click="cancelForm"
        >
          取消
        </button>

      </div>

    </div>


    <!-- 班级列表 -->
    <div class="class-card">

      <div class="list-header">

        <h3>
          班级
          <span class="count num">{{ classes.length }}</span>
        </h3>

        <span>共 {{ classes.length }} 个班级</span>

      </div>


      <div class="table-scroll">
        <table>

          <thead>

            <tr>
              <th class="col-id">编号</th>
              <th>班级名称</th>
              <th>年级</th>
              <th>班主任</th>
              <th class="col-act">操作</th>
            </tr>

          </thead>


          <tbody>

            <tr
              v-for="(classItem, index) in classes"
              :key="classItem.id"
            >

              <td class="col-id cell-muted num">
                {{ index + 1 }}
              </td>

              <td class="cell-key">
                {{ classItem.class_name }}
              </td>

              <td>
                {{ classItem.grade || '—' }}
              </td>

              <td>
                {{ classItem.teacher || '—' }}
              </td>

              <td class="actions col-act">

                <button
                  class="edit-button"
                  @click="editClass(classItem)"
                >
                  修改
                </button>


                <button
                  class="delete-button"
                  @click="deleteClass(classItem.id)"
                >
                  删除
                </button>

              </td>

            </tr>


            <tr v-if="classes.length === 0">

              <td
                colspan="5"
                class="empty"
              >
                还没有班级
                <span class="empty-note">先建立班级，再往里添加学生</span>
              </td>

            </tr>

          </tbody>

        </table>
      </div>

    </div>

  </div>
</template>


<script setup>

import {
  ref,
  onMounted
} from 'vue'


const classes = ref([])

const showForm = ref(false)

const editingClassId = ref(null)


const form = ref({

  class_name: '',

  grade: '',

  teacher: ''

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

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 添加班级
// ========================

function showAddForm() {

  editingClassId.value = null

  form.value = {

    class_name: '',

    grade: '',

    teacher: ''

  }

  showForm.value = true

}


// ========================
// 修改班级
// ========================

function editClass(classItem) {

  editingClassId.value =
    classItem.id

  form.value = {

    class_name:
      classItem.class_name,

    grade:
      classItem.grade || '',

    teacher:
      classItem.teacher || ''

  }

  showForm.value = true

}


// ========================
// 保存
// ========================

async function saveClass() {

  if (!form.value.class_name) {

    alert('请输入班级名称')

    return

  }


  try {

    let response


    // 修改
    if (editingClassId.value) {

      response =
        await fetch(
          `http://127.0.0.1:8000/api/classes/${editingClassId.value}`,
          {

            method: 'PUT',

            headers: {

              'Content-Type':
                'application/json'

            },

            body:
              JSON.stringify(form.value)

          }
        )

    }

    // 添加
    else {

      response =
        await fetch(
          'http://127.0.0.1:8000/api/classes',
          {

            method: 'POST',

            headers: {

              'Content-Type':
                'application/json'

            },

            body:
              JSON.stringify(form.value)

          }
        )

    }


    const data =
      await response.json()


    if (
      data.success === false
    ) {

      alert(data.message)

      return

    }


    alert(
      editingClassId.value
        ? '班级修改成功'
        : '班级添加成功'
    )


    showForm.value = false

    editingClassId.value = null


    await loadClasses()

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

  editingClassId.value = null

}


// ========================
// 删除
// ========================

async function deleteClass(classId) {

  const confirmed =
    confirm(
      '确定要删除这个班级吗？'
    )


  if (!confirmed) {
    return
  }


  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/classes/${classId}`,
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


    alert('班级删除成功')


    await loadClasses()

  } catch (error) {

    console.error(error)

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 页面加载
// ========================

onMounted(() => {

  loadClasses()

})

</script>

<style scoped>

.count {
  margin-left: 8px;
  color: var(--ink-25);
  font-size: 12.5px;
  font-weight: 400;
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

.class-card {
  margin-bottom: 0;
}

</style>
