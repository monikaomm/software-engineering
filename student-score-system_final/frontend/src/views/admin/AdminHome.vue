<template>
  <div class="page">

    <div class="page-header">
      <div>
        <h2>后台管理</h2>
        <p>账号、数据量和最近的操作都在这一页。</p>
      </div>

      <div class="header-actions">
        <router-link class="link-button" to="/admin/users">账号管理</router-link>
        <router-link class="link-button" to="/admin/logs">操作日志</router-link>
      </div>
    </div>


    <!-- 关键数字 -->
    <div class="stat-grid">

      <article class="stat-card">
        <p class="stat-label">账号总数</p>
        <p class="stat-value num">{{ data.users }}</p>
        <p class="stat-note">
          管理员 {{ data.admins }} · 教师 {{ data.teachers }}
          <span v-if="data.disabled_users"> · 停用 {{ data.disabled_users }}</span>
        </p>
      </article>

      <article class="stat-card">
        <p class="stat-label">学生</p>
        <p class="stat-value num">{{ data.students }}</p>
        <p class="stat-note">{{ data.classes }} 个班 · {{ data.subjects }} 门科目</p>
      </article>

      <article class="stat-card">
        <p class="stat-label">成绩记录</p>
        <p class="stat-value num">{{ data.scores }}</p>
        <p class="stat-note">入库的数据行数</p>
      </article>

      <article class="stat-card">
        <p class="stat-label">今日操作</p>
        <p class="stat-value num">{{ data.today_logs }}</p>
        <p class="stat-note">
          失败 <b :class="{ risk: data.today_failed > 0 }">{{ data.today_failed }}</b>
          · 累计 {{ data.logs }}
        </p>
      </article>

    </div>


    <div class="panel-grid">

      <!-- 模块分布 -->
      <section class="sheet">
        <div class="sheet-bar">
          <h3>操作分布</h3>
          <span>按模块统计</span>
        </div>

        <div class="sheet-body">
          <p v-if="!data.modules.length" class="empty-note">
            还没有操作记录，随便新增一条成绩就会出现在这里。
          </p>

          <ul v-else class="bars">
            <li v-for="item in data.modules" :key="item.name">
              <div class="bar-head">
                <span>{{ item.name }}</span>
                <b class="num">{{ item.count }}</b>
              </div>
              <span class="gauge">
                <i :style="{ width: percent(item.count) + '%' }"></i>
              </span>
            </li>
          </ul>
        </div>
      </section>


      <!-- 最近操作 -->
      <section class="sheet">
        <div class="sheet-bar">
          <h3>最近操作</h3>
          <router-link class="link-button" to="/admin/logs">全部日志</router-link>
        </div>

        <div class="table-scroll">
          <table>
            <thead>
              <tr>
                <th>时间</th>
                <th>操作人</th>
                <th>模块</th>
                <th>动作</th>
                <th>结果</th>
              </tr>
            </thead>

            <tbody>
              <tr v-for="row in data.recent" :key="row.id">
                <td class="cell-muted num">{{ formatTime(row.created_at) }}</td>
                <td class="cell-key">{{ row.real_name || row.username || '—' }}</td>
                <td>{{ row.module }}</td>
                <td>{{ row.action }}</td>
                <td>
                  <span class="tag" :class="row.status === 'success' ? 'normal' : 'danger'">
                    {{ row.status === 'success' ? '成功' : '失败' }}
                  </span>
                </td>
              </tr>

              <tr v-if="!data.recent.length">
                <td colspan="5" class="empty">还没有操作记录</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

    </div>

  </div>
</template>


<script setup>

import { onMounted, reactive } from 'vue'

import { api } from '../../api.js'

const data = reactive({
  users: 0,
  admins: 0,
  teachers: 0,
  disabled_users: 0,
  students: 0,
  classes: 0,
  subjects: 0,
  scores: 0,
  logs: 0,
  today_logs: 0,
  today_failed: 0,
  modules: [],
  actions: [],
  recent: []
})


function percent(count) {

  const max = Math.max(...data.modules.map(item => item.count), 1)

  return Math.round((count / max) * 100)

}


function formatTime(value) {

  if (!value) return '—'

  return value.replace('T', ' ').slice(5, 19)

}


async function load() {

  try {

    const result = await api.get('/api/admin/overview')

    Object.assign(data, result)

  } catch (error) {

    window.alert(error.message || '后台数据加载失败。')

  }

}


onMounted(load)

</script>


<style scoped>

.header-actions {
  display: flex;
  gap: 8px;
}

.link-button {
  display: inline-flex;
  align-items: center;

  height: 34px;
  padding: 0 14px;

  border: 1px solid var(--rule);
  border-radius: var(--r);
  background: var(--sheet);

  color: var(--ink-70);
  font-size: 13px;
  text-decoration: none;

  transition: border-color .14s, color .14s, background .14s;
}

.link-button:hover {
  border-color: var(--ink-25);
  background: var(--sheet-2);
  color: var(--ink);
}


.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.stat-card {
  padding: 16px 18px 15px;

  background: var(--sheet);
  border: 1px solid var(--rule);
  border-radius: var(--r-lg);
}

.stat-card .stat-value {
  margin: 6px 0 4px;
  font-size: 30px;
}

.stat-note {
  margin: 0;
  color: var(--ink-45);
  font-size: 12px;
}

.stat-note b {
  font-weight: 500;
}

.stat-note .risk {
  color: var(--risk);
}


.panel-grid {
  display: grid;
  grid-template-columns: minmax(0, 320px) minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}

.panel-grid .sheet {
  margin-bottom: 0;
}


.bars {
  display: grid;
  gap: 14px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.bar-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 12.5px;
  color: var(--ink-70);
}

.bar-head b {
  color: var(--ink);
  font-weight: 500;
}


@media (max-width: 900px) {

  .panel-grid {
    grid-template-columns: 1fr;
  }

}

</style>
