<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

import Sidebar from '@/components/Sidebar.vue'

const route = useRoute()

// 顶部标题跟着子路由的 meta.title 变
const pageTitle = computed(() => route.meta.title || '后台管理')

// 登录时存下来的用户名（用于右上角展示）
const username = localStorage.getItem('username') || '未登录'
</script>

<template>
  <div class="layout">

    <!-- 左侧：侧边栏（抽离成了独立组件） -->
    <Sidebar />

    <!-- 右侧：头部 + 内容区 -->
    <div class="layout-main">

      <header class="layout-header">
        <h2 class="layout-title">
          {{ pageTitle }}
        </h2>

        <span class="layout-user">
          当前用户：{{ username }}
        </span>
      </header>

      <main class="layout-content">
        <!-- 子路由（用户管理）渲染在这里 -->
        <router-view />
      </main>

    </div>
  </div>
</template>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
  background: #f4f6fa;
}

.layout-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.layout-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;

  height: 60px;
  padding: 0 24px;
  background: #ffffff;
  border-bottom: 1px solid #e6eaf2;
}

.layout-title {
  margin: 0;
  font-size: 17px;
  font-weight: 600;
  color: #1f2937;
}

.layout-user {
  font-size: 13px;
  color: #6b7280;
}

.layout-content {
  flex: 1;
  padding: 22px 24px 32px;
}
</style>
