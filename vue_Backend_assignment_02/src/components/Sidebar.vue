<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

// 退出登录：清掉 token，回到登录页
function handleLogout() {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  router.push('/login')
}
</script>

<template>
  <aside class="sidebar">

    <div class="sidebar-brand">
      <span class="brand-mark">管</span>
      <span class="brand-text">
        <strong>后台管理</strong>
        <small>Admin Console</small>
      </span>
    </div>

    <nav class="sidebar-menu">

      <!-- 当前路由会自动带上 is-active，用于高亮 -->
      <router-link
        to="/admin/user"
        class="menu-item"
        active-class="is-active"
      >
        <span class="menu-icon">用</span>
        <span>用户管理</span>
      </router-link>

    </nav>

    <button
      class="logout-button"
      @click="handleLogout"
    >
      退出登录
    </button>

  </aside>
</template>

<style scoped>
.sidebar {
  width: 208px;
  flex-shrink: 0;

  display: flex;
  flex-direction: column;

  background: #1f2937;
  color: #e5e7eb;
  padding: 18px 14px;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 8px 18px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.09);
}

.brand-mark {
  width: 32px;
  height: 32px;
  flex-shrink: 0;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 8px;
  background: #3b82f6;
  color: #ffffff;
  font-size: 15px;
  font-weight: 700;
}

.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.brand-text strong {
  font-size: 14.5px;
  color: #ffffff;
}

.brand-text small {
  font-size: 11px;
  color: #9ca3af;
  letter-spacing: 0.3px;
}

.sidebar-menu {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding-top: 14px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 9px;

  padding: 10px 12px;
  border-radius: 7px;

  color: #d1d5db;
  font-size: 13.5px;
  text-decoration: none;
  transition: background 0.2s, color 0.2s;
}

.menu-item:hover {
  background: rgba(255, 255, 255, 0.07);
  color: #ffffff;
}

/* 当前页高亮 */
.menu-item.is-active {
  background: #3b82f6;
  color: #ffffff;
  font-weight: 600;
}

.menu-icon {
  width: 20px;
  height: 20px;

  display: flex;
  align-items: center;
  justify-content: center;

  border-radius: 5px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 11.5px;
}

.logout-button {
  margin-top: 12px;
  padding: 9px 12px;

  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 7px;
  background: transparent;

  color: #e5e7eb;
  font-size: 13.5px;
  cursor: pointer;
  transition: background 0.2s, border-color 0.2s;
}

.logout-button:hover {
  background: rgba(239, 68, 68, 0.16);
  border-color: rgba(239, 68, 68, 0.5);
  color: #ffffff;
}
</style>
