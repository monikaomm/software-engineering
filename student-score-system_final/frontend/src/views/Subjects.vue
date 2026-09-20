<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>科目管理</h2>
        <p>参与统计的科目及其满分。</p>
      </div>

      <button
        class="add-button"
        @click="showAddForm"
      >
        添加科目
      </button>
    </div>


    <!-- 添加 / 修改表单 -->
    <div
      v-if="showForm"
      class="form-card"
    >

      <div class="sheet-bar">
        <h3>
          {{ editingSubjectId ? '修改科目' : '添加科目' }}
        </h3>

        <span>满分会作为录入成绩的上限</span>
      </div>


      <div class="form-grid">

        <div class="form-item">
          <label>科目名称</label>

          <input
            v-model="form.subject_name"
            placeholder="例如 物理"
          />
        </div>


        <div class="form-item">
          <label>满分</label>

          <input
            v-model="form.full_score"
            type="number"
            min="1"
            placeholder="例如 100"
          />
        </div>

      </div>


      <div class="form-buttons">

        <button
          class="save-button"
          @click="saveSubject"
        >
          {{ editingSubjectId ? '保存修改' : '保存' }}
        </button>


        <button
          class="cancel-button"
          @click="cancelForm"
        >
          取消
        </button>

      </div>

    </div>


    <!-- 科目列表 -->
    <div class="subject-card">

      <div class="list-header">

        <h3>
          科目
          <span class="count num">{{ subjects.length }}</span>
        </h3>

        <span>满分列为该科目的总分</span>

      </div>


      <div class="table-scroll">
        <table>

          <thead>

            <tr>
              <th class="col-id">编号</th>
              <th>科目名称</th>
              <th class="col-num">满分</th>
              <th class="col-act">操作</th>
            </tr>

          </thead>


          <tbody>

            <tr
              v-for="(subject, index) in subjects"
              :key="subject.id"
            >

              <td class="col-id cell-muted num">
                {{ index + 1 }}
              </td>

              <td class="cell-key">
                {{ subject.subject_name }}
              </td>

              <td class="col-num">
                {{ subject.full_score }}
              </td>

              <td class="actions col-act">

                <button
                  class="edit-button"
                  @click="editSubject(subject)"
                >
                  修改
                </button>


                <button
                  class="delete-button"
                  @click="deleteSubject(subject.id)"
                >
                  删除
                </button>

              </td>

            </tr>


            <tr v-if="subjects.length === 0">

              <td
                colspan="4"
                class="empty"
              >
                还没有科目
                <span class="empty-note">添加科目后才能录入成绩</span>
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


const subjects = ref([])

const showForm = ref(false)

const editingSubjectId = ref(null)


const form = ref({

  subject_name: '',

  full_score: 100

})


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

    alert(
      '无法连接后端服务器，请确认 FastAPI 正在运行。'
    )

  }

}


// ========================
// 添加科目
// ========================

function showAddForm() {

  editingSubjectId.value = null

  form.value = {

    subject_name: '',

    full_score: 100

  }

  showForm.value = true

}


// ========================
// 修改科目
// ========================

function editSubject(subject) {

  editingSubjectId.value =
    subject.id

  form.value = {

    subject_name:
      subject.subject_name,

    full_score:
      Number(subject.full_score)

  }

  showForm.value = true

}


// ========================
// 保存科目
// ========================

async function saveSubject() {

  if (!form.value.subject_name) {

    alert('请输入科目名称')

    return

  }


  if (
    !form.value.full_score ||
    Number(form.value.full_score) <= 0
  ) {

    alert('请输入正确的满分')

    return

  }


  try {

    let response


    // 修改
    if (editingSubjectId.value) {

      response =
        await fetch(
          `http://127.0.0.1:8000/api/subjects/${editingSubjectId.value}`,
          {

            method: 'PUT',

            headers: {

              'Content-Type':
                'application/json'

            },

            body:
              JSON.stringify({

                subject_name:
                  form.value.subject_name,

                full_score:
                  Number(form.value.full_score)

              })

          }
        )

    }

    // 添加
    else {

      response =
        await fetch(
          'http://127.0.0.1:8000/api/subjects',
          {

            method: 'POST',

            headers: {

              'Content-Type':
                'application/json'

            },

            body:
              JSON.stringify({

                subject_name:
                  form.value.subject_name,

                full_score:
                  Number(form.value.full_score)

              })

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
      editingSubjectId.value
        ? '科目修改成功'
        : '科目添加成功'
    )


    showForm.value = false

    editingSubjectId.value = null


    await loadSubjects()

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

  editingSubjectId.value = null

}


// ========================
// 删除科目
// ========================

async function deleteSubject(subjectId) {

  const confirmed =
    confirm(
      '确定要删除这个科目吗？'
    )


  if (!confirmed) {

    return

  }


  try {

    const response =
      await fetch(
        `http://127.0.0.1:8000/api/subjects/${subjectId}`,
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


    alert('科目删除成功')


    await loadSubjects()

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

  loadSubjects()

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

.col-num {
  width: 96px;
}

.col-act {
  width: 130px;
  text-align: right;
}

.actions button + button {
  margin-left: 4px;
}

.subject-card {
  margin-bottom: 0;
}

</style>
