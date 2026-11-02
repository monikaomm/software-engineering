<script setup>
import { computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, SwitchButton, User } from '@element-plus/icons-vue'
import { useRoute, useRouter } from 'vue-router'

import { formatChineseDate } from '@/utils/date'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const navItems = [
  {
    to: '/logs',
    index: '01',
    label: '操作日志',
    en: 'AUDIT TRAIL',
    icon: Document,
  },
  {
    to: '/users',
    index: '02',
    label: '用户管理',
    en: 'SUBJECTS',
    icon: User,
  },
]

const currentTitle = computed(() => route.meta.title || '审计工作台')
const today = formatChineseDate(new Date())

async function handleLogout() {
  try {
    await ElMessageBox.confirm('退出后当前登录态会被清除，需要重新登录才能查看台账。', '退出登录', {
      confirmButtonText: '退出登录',
      cancelButtonText: '继续留在这里',
      type: 'warning',
      distinguishCancelAndClose: true,
    })
  } catch {
    return
  }

  authStore.logout()
  ElMessage.success('已退出登录')
  await router.replace('/login')
}
</script>

<template>
  <div class="app-shell">
    <aside class="app-sidebar">
      <div class="sidebar-top">
        <div class="brand">
          <span class="brand-number">04</span>
          <div class="brand-copy">
            <strong>OPERATION LEDGER</strong>
            <span>操作台账 · 内部审计</span>
          </div>
        </div>

        <div class="sidebar-rule">
          <span>AUDIT SYSTEM</span>
          <span>2026 / INTERNAL</span>
        </div>

        <nav class="sidebar-nav" aria-label="主导航">
          <RouterLink v-for="item in navItems" :key="item.to" :to="item.to" class="nav-item">
            <span class="nav-index">{{ item.index }}</span>
            <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
            <span class="nav-copy">
              <strong>{{ item.label }}</strong>
              <small>{{ item.en }}</small>
            </span>
            <span class="nav-arrow" aria-hidden="true">↗</span>
          </RouterLink>
        </nav>
      </div>

      <div class="sidebar-bottom">
        <div class="readonly-note">
          <span class="note-mark">!</span>
          <p>
            审计记录只读
            <small>日志仅支持新增与查看</small>
          </p>
        </div>

        <div class="user-card">
          <span class="user-avatar">{{ authStore.initials }}</span>
          <div class="user-copy">
            <strong>{{ authStore.displayName }}</strong>
            <span>{{ authStore.account }} · {{ authStore.currentUser?.role }}</span>
          </div>
          <button class="logout-button" type="button" aria-label="退出登录" @click="handleLogout">
            <el-icon><SwitchButton /></el-icon>
          </button>
        </div>
      </div>
    </aside>

    <div class="main-shell">
      <header class="main-topbar">
        <div class="breadcrumb">
          <span class="breadcrumb-root">OPERATIONS</span>
          <span class="breadcrumb-divider">/</span>
          <strong>{{ currentTitle }}</strong>
        </div>

        <div class="topbar-meta">
          <span class="readonly-pill"><i></i>AUDIT READ ONLY</span>
          <span class="topbar-date">{{ today }}</span>
        </div>
      </header>

      <main class="main-content">
        <RouterView />
      </main>

      <footer class="main-footer">
        <span>OPERATION LEDGER / 04</span>
        <span>仅限内部使用 · 所有操作均留痕</span>
        <span>MOCK / LOCAL STORAGE</span>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.app-shell {
  display: grid;
  grid-template-columns: 252px minmax(0, 1fr);
  min-height: 100vh;
  background: var(--paper);
}

.app-sidebar {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  width: 252px;
  height: 100vh;
  padding: 27px 20px 20px;
  overflow: hidden;
  color: #e8e2d4;
  background: var(--ink-950);
  border-right: 1px solid #2f4036;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-number {
  display: grid;
  width: 42px;
  height: 42px;
  flex: 0 0 auto;
  place-items: center;
  color: var(--ink-950);
  background: #f0e9da;
  font-family: var(--mono);
  font-size: 15px;
  font-weight: 700;
  letter-spacing: -0.04em;
  box-shadow: 4px 4px 0 rgba(166, 80, 54, 0.7);
}

.brand-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 2px;
}

.brand-copy strong {
  overflow: hidden;
  color: #f3edde;
  font-family: var(--mono);
  font-size: 9px;
  letter-spacing: 0.12em;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.brand-copy span {
  color: #87968a;
  font-size: 9px;
  letter-spacing: 0.04em;
}

.sidebar-rule {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 24px 1px 0;
  padding-top: 11px;
  border-top: 1px solid #2f4036;
  color: #687a6e;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.08em;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-top: 24px;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 58px;
  padding: 9px 10px;
  color: #9aa99c;
  transition:
    color 0.18s ease,
    background-color 0.18s ease;
}

.nav-item::before {
  position: absolute;
  top: 11px;
  bottom: 11px;
  left: 0;
  width: 2px;
  content: '';
  background: transparent;
}

.nav-item:hover {
  color: #f0eadb;
  background: #1f3027;
}

.nav-item.router-link-active {
  color: #f3edde;
  background: #263b2f;
}

.nav-item.router-link-active::before {
  background: var(--accent);
}

.nav-index {
  width: 18px;
  color: #607268;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.04em;
}

.nav-item.router-link-active .nav-index {
  color: #c8866f;
}

.nav-icon {
  color: #7f9083;
  font-size: 16px;
}

.nav-item.router-link-active .nav-icon {
  color: #e4d5bd;
}

.nav-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 1px;
}

.nav-copy strong {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.05em;
}

.nav-copy small {
  color: #75867a;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.08em;
}

.nav-item.router-link-active .nav-copy small {
  color: #9aad9e;
}

.nav-arrow {
  color: #607268;
  font-family: var(--mono);
  font-size: 9px;
  opacity: 0;
  transition: opacity 0.18s ease;
}

.nav-item:hover .nav-arrow,
.nav-item.router-link-active .nav-arrow {
  opacity: 1;
}

.sidebar-bottom {
  margin-top: auto;
}

.readonly-note {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-bottom: 15px;
  padding: 12px 11px;
  border: 1px solid #304238;
  background: #1e2f26;
}

.note-mark {
  display: grid;
  width: 16px;
  height: 16px;
  flex: 0 0 auto;
  place-items: center;
  border: 1px solid #8c5a47;
  border-radius: 50%;
  color: #c68d74;
  font-family: var(--mono);
  font-size: 8px;
}

.readonly-note p {
  margin: 0;
  color: #c8c2b4;
  font-size: 9px;
  font-weight: 600;
  line-height: 1.5;
}

.readonly-note small {
  display: block;
  color: #73857a;
  font-size: 8px;
  font-weight: 400;
}

.user-card {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 11px 9px;
  border-top: 1px solid #2f4036;
}

.user-avatar {
  display: grid;
  width: 31px;
  height: 31px;
  flex: 0 0 auto;
  place-items: center;
  color: #1b2a23;
  background: #d7c9b2;
  font-family: var(--serif);
  font-size: 14px;
  font-weight: 700;
}

.user-copy {
  display: flex;
  min-width: 0;
  flex: 1;
  flex-direction: column;
  gap: 1px;
}

.user-copy strong {
  overflow: hidden;
  color: #ede6d8;
  font-size: 10px;
  font-weight: 600;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-copy span {
  overflow: hidden;
  color: #7f9083;
  font-family: var(--mono);
  font-size: 6.5px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.logout-button {
  display: grid;
  width: 26px;
  height: 26px;
  place-items: center;
  color: #7f9083;
  background: transparent;
  cursor: pointer;
  transition:
    color 0.18s ease,
    background-color 0.18s ease;
}

.logout-button:hover {
  color: #e4d5bd;
  background: #2b4034;
}

.main-shell {
  display: flex;
  min-width: 0;
  min-height: 100vh;
  flex-direction: column;
}

.main-topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 66px;
  padding: 0 38px;
  border-bottom: 1px solid var(--line);
  background: var(--paper);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--muted);
  font-size: 9px;
}

.breadcrumb-root {
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.12em;
}

.breadcrumb-divider {
  color: var(--line-strong);
  font-family: var(--mono);
}

.breadcrumb strong {
  color: var(--ink-700);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.topbar-meta {
  display: flex;
  align-items: center;
  gap: 16px;
}

.readonly-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #6a7b6e;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.08em;
}

.readonly-pill i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--green);
}

.topbar-date {
  color: var(--muted);
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.03em;
}

.main-content {
  width: 100%;
  max-width: 1460px;
  flex: 1;
  margin: 0 auto;
  padding: 34px 38px 54px;
}

.main-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 0 38px;
  padding: 14px 0 18px;
  border-top: 1px solid var(--line);
  color: #9b9e93;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.06em;
}

@media (max-width: 1180px) {
  .app-shell {
    grid-template-columns: 224px minmax(0, 1fr);
  }

  .app-sidebar {
    width: 224px;
    padding-left: 16px;
    padding-right: 16px;
  }

  .main-topbar {
    padding: 0 26px;
  }

  .main-content {
    padding-right: 26px;
    padding-left: 26px;
  }

  .main-footer {
    margin-right: 26px;
    margin-left: 26px;
  }
}

@media (max-width: 980px) {
  .app-shell {
    display: block;
  }

  .app-sidebar {
    position: static;
    width: 100%;
    height: auto;
    padding: 18px 20px 14px;
    border-right: 0;
    border-bottom: 1px solid #2f4036;
  }

  .sidebar-top {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 14px;
  }

  .brand {
    flex: 1;
  }

  .brand-number {
    width: 36px;
    height: 36px;
    font-size: 13px;
  }

  .sidebar-rule {
    display: none;
  }

  .sidebar-nav {
    width: 100%;
    flex-direction: row;
    gap: 5px;
    margin-top: 4px;
    order: 3;
  }

  .nav-item {
    min-height: 48px;
    flex: 1;
    padding: 8px 10px;
  }

  .nav-item::before {
    top: auto;
    right: 10px;
    bottom: 0;
    left: 10px;
    width: auto;
    height: 2px;
  }

  .nav-arrow {
    display: none;
  }

  .sidebar-bottom {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #2f4036;
  }

  .readonly-note {
    display: none;
  }

  .user-card {
    width: 100%;
    padding: 0;
    border-top: 0;
  }

  .main-topbar {
    position: static;
  }
}

@media (max-width: 680px) {
  .app-sidebar {
    padding: 14px 14px 12px;
  }

  .brand-copy span,
  .topbar-date,
  .breadcrumb-root,
  .breadcrumb-divider {
    display: none;
  }

  .sidebar-nav {
    gap: 4px;
  }

  .nav-index {
    display: none;
  }

  .nav-copy small {
    display: none;
  }

  .nav-item {
    min-height: 42px;
    justify-content: center;
  }

  .nav-icon {
    font-size: 15px;
  }

  .nav-copy {
    flex: 0 1 auto;
  }

  .main-topbar {
    min-height: 54px;
    padding: 0 18px;
  }

  .main-content {
    padding: 22px 16px 40px;
  }

  .main-footer {
    display: none;
  }

  .readonly-pill {
    font-size: 6px;
  }
}
</style>
