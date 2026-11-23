<template>
  <!-- 登录页不套后台框架 -->
  <router-view v-if="isAuthPage" />

  <div v-else class="app" :class="{ 'rail-narrow': narrow }">

    <!-- ============================================================
         左侧导航
         ============================================================ -->
    <aside class="rail">

      <div class="rail-head">
        <div class="mark">成绩册</div>
        <div class="mark-sub">学生成绩多维分析</div>
      </div>

      <nav class="rail-nav">
        <section
          v-for="group in navGroups"
          :key="group.title"
          class="rail-group"
        >
          <h6 class="rail-group-name">{{ group.title }}</h6>

          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="rail-link"
            :title="item.label"
          >
            <svg class="rail-icon" viewBox="0 0 20 20" aria-hidden="true">
              <path :d="item.icon" />
            </svg>
            <span class="rail-text">{{ item.label }}</span>
          </router-link>
        </section>
      </nav>

      <div class="rail-foot">
        <button
          type="button"
          class="rail-toggle"
          @click="narrow = !narrow"
        >
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <path d="M12 5 7 10l5 5" />
          </svg>
          <span class="rail-text">收起导航</span>
        </button>
      </div>

    </aside>


    <!-- ============================================================
         内容区
         ============================================================ -->
    <main class="canvas">

      <!-- 顶栏：当前页面名 + 登录用户（退出登录在这里） -->
      <div class="topbar">
        <span class="topbar-title">{{ pageTitle }}</span>

        <UserMenu />
      </div>

      <router-view v-slot="{ Component }">
        <component :is="Component" />
      </router-view>
    </main>

  </div>
</template>


<script setup>

import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'

import UserMenu from './components/UserMenu.vue'
import { useAuthStore } from './stores/auth.js'


const narrow = ref(false)

const route = useRoute()

const auth = useAuthStore()


// 登录页自带整屏布局，不套左侧导航和顶栏
const isAuthPage = computed(() => route.path === '/login')

const pageTitle = computed(() => route.meta?.title || '')


const baseNavGroups = [
  {
    title: '概览',
    items: [
      {
        to: '/',
        label: '数据分析',
        icon: 'M3 16.5h14M5.5 16.5V9m4.5 7.5V4.5m4.5 12V11'
      }
    ]
  },
  {
    title: '基础档案',
    items: [
      {
        to: '/students',
        label: '学生管理',
        icon: 'M10 10.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM4 16.5c0-2.2 2.7-3.5 6-3.5s6 1.3 6 3.5'
      },
      {
        to: '/classes',
        label: '班级管理',
        icon: 'M3.5 17V8.2L10 3.5l6.5 4.7V17H3.5zM8 17v-4.5h4V17'
      },
      {
        to: '/subjects',
        label: '科目管理',
        icon: 'M5 3.5h9a1.5 1.5 0 0 1 1.5 1.5v11.5H6.5A1.5 1.5 0 0 1 5 15V3.5zM8 7h5M8 10h5'
      }
    ]
  },
  {
    title: '成绩',
    items: [
      {
        to: '/scores',
        label: '成绩管理',
        icon: 'M5 3.5h6l4 4V16.5H5V3.5zM11 3.5V7.5h4M7.5 11h5M7.5 13.5h3'
      },
      {
        to: '/ranking',
        label: '成绩排名',
        icon: 'M4 16.5h3.5V11H4v5.5zm4.25 0h3.5V5h-3.5v11.5zm4.25 0H16V8.5h-3.5v8z'
      },
      {
        to: '/batch-scores',
        label: '批量录入',
        icon: 'M3.5 4.5h13v11h-13v-11zM3.5 8h13M8 4.5v11M8 11.8h8.5'
      }
    ]
  },
  {
    title: '学情',
    items: [
      {
        to: '/warnings',
        label: '成绩预警',
        icon: 'M10 3.8 3.2 16h13.6L10 3.8zM10 8.6v3.2M10 14h.01'
      },
      {
        to: '/student-dashboard',
        label: '个人成绩',
        icon: 'M10 3.5a6.5 6.5 0 1 0 6.5 6.5H10V3.5zM12.6 3.9A6.5 6.5 0 0 1 16.1 7.4'
      }
    ]
  },
  {
    title: '帮助',
    items: [
      {
        to: '/help',
        label: '使用方法',
        icon: 'M10 3.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM8.2 8.2a1.9 1.9 0 1 1 2.6 1.8c-.5.2-.8.6-.8 1.1v.4M10 13.7h.01'
      }
    ]
  }
]


// 管理员才看得到的「系统管理」分组
const ADMIN_GROUP = {
  title: '系统管理',
  items: [
    {
      to: '/admin',
      label: '后台概览',
      icon: 'M3.5 3.5h5v5h-5v-5zm8 0h5v5h-5v-5zm-8 8h5v5h-5v-5zm8 0h5v5h-5v-5z'
    },
    {
      to: '/admin/users',
      label: '账号管理',
      icon: 'M10 10.5a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM4 16.5c0-2.2 2.7-3.5 6-3.5s6 1.3 6 3.5'
    },
    {
      to: '/admin/logs',
      label: '操作日志',
      icon: 'M5 4.5h10v12H5v-12zM7.5 8h5M7.5 10.5h5M7.5 13h3'
    }
  ]
}


const navGroups = computed(() => {

  if (!auth.isAdmin) {
    return baseNavGroups
  }

  return [...baseNavGroups, ADMIN_GROUP]

})

</script>


<style>

/* ============================================================
   设计语言
   ------------------------------------------------------------
   意象：一本纸质成绩册。冷灰绿的纸面、真正的细线、
   等宽数字、克制的墨色。颜色只用来表达状态，不用来装饰。
   ============================================================ */

:root {
  /* 纸与墨 */
  --paper: #eceee9;
  --sheet: #fdfdfc;
  --sheet-2: #f4f5f1;
  --ink: #1b1f1c;
  --ink-70: #4b524c;
  --ink-45: #7d847d;
  --ink-25: #aeb3ac;

  /* 细线 */
  --rule: #d7dad2;
  --rule-soft: #e6e8e1;

  /* 状态色：只在状态出现时使用 */
  --pass: #2f6b4f;
  --watch: #8a6410;
  --risk: #9c3a2d;
  --pass-wash: #e8efe9;
  --watch-wash: #f3eee1;
  --risk-wash: #f2e7e4;

  --r: 3px;
  --r-lg: 6px;

  --rail: 216px;
  --rail-narrow: 62px;

  --num: "SF Mono", "Roboto Mono", ui-monospace, Menlo, Consolas, monospace;
}


* {
  box-sizing: border-box;
}


html {
  -webkit-text-size-adjust: 100%;
}


body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: "PingFang SC", "HarmonyOS Sans SC", "Microsoft YaHei",
    "Segoe UI", system-ui, sans-serif;
  font-size: 14px;
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
}


/* 数字统一等宽、等高，方便纵向比较 */
.num,
td.num,
.stat-value,
.display {
  font-family: var(--num);
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
}


:focus-visible {
  outline: 2px solid var(--ink);
  outline-offset: 2px;
}


/* ============================================================
   框架
   ============================================================ */

.app {
  display: flex;
  min-height: 100vh;
}


.rail {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 10;

  width: var(--rail);
  display: flex;
  flex-direction: column;

  background: var(--sheet);
  border-right: 1px solid var(--rule);

  transition: width .22s cubic-bezier(.4, 0, .2, 1);
}


.app.rail-narrow .rail {
  width: var(--rail-narrow);
}


.canvas {
  flex: 1;
  min-width: 0;
  margin-left: var(--rail);
  padding: 24px 40px 72px;
  transition: margin-left .22s cubic-bezier(.4, 0, .2, 1);
}


/* 顶栏：页面名 + 当前登录用户 */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;

  max-width: 1180px;
  margin: 0 auto 16px;
  padding-bottom: 12px;

  border-bottom: 1px solid var(--rule-soft);
  text-align: left;
}


.topbar-title {
  color: var(--ink-45);
  font-size: 12.5px;
  letter-spacing: .1em;
}


.app.rail-narrow .canvas {
  margin-left: var(--rail-narrow);
}


/* ---------------- 导航 ---------------- */

.rail-head {
  padding: 26px 18px 22px;
  border-bottom: 1px solid var(--rule-soft);
  overflow: hidden;
  white-space: nowrap;
}


.mark {
  font-size: 17px;
  font-weight: 600;
  letter-spacing: .22em;
  text-indent: .22em;
}


.mark-sub {
  margin-top: 4px;
  font-size: 11.5px;
  color: var(--ink-45);
  letter-spacing: .04em;
}


.rail-narrow .mark-sub,
.rail-narrow .rail-text,
.rail-narrow .rail-group-name {
  opacity: 0;
  pointer-events: none;
}


.rail-nav {
  flex: 1;
  padding: 16px 10px;
  overflow-y: auto;
  overflow-x: hidden;
}


.rail-group + .rail-group {
  margin-top: 20px;
}


.rail-group-name {
  margin: 0 0 6px;
  padding: 0 8px;
  font-size: 11.5px;
  font-weight: 500;
  color: var(--ink-25);
  letter-spacing: .1em;
  white-space: nowrap;
  transition: opacity .15s;
}


.rail-link {
  display: flex;
  align-items: center;
  gap: 11px;

  height: 34px;
  padding: 0 10px;
  border-radius: var(--r);

  color: var(--ink-70);
  text-decoration: none;
  font-size: 13.5px;
  white-space: nowrap;

  transition: background .14s, color .14s;
}


.rail-link:hover {
  background: var(--sheet-2);
  color: var(--ink);
}


.rail-link.router-link-exact-active {
  background: var(--ink);
  color: var(--sheet);
}


.rail-icon {
  flex: none;
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.4;
  stroke-linecap: round;
  stroke-linejoin: round;
}


.rail-text {
  overflow: hidden;
  transition: opacity .15s;
}


.rail-foot {
  padding: 10px;
  border-top: 1px solid var(--rule-soft);
}


.rail-toggle {
  display: flex;
  align-items: center;
  gap: 11px;
  width: 100%;
  height: 32px;
  padding: 0 10px;

  border: 0;
  border-radius: var(--r);
  background: transparent;

  color: var(--ink-45);
  font: inherit;
  font-size: 12.5px;
  white-space: nowrap;
  cursor: pointer;
}


.rail-toggle:hover {
  background: var(--sheet-2);
  color: var(--ink);
}


.rail-toggle svg {
  flex: none;
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
  transition: transform .22s;
}


.rail-narrow .rail-toggle svg {
  transform: rotate(180deg);
}


/* ============================================================
   页面骨架
   ============================================================ */

.page,
.dashboard {
  max-width: 1180px;
  margin: 0 auto;
}


/* 进场：整页一次，不逐块飞入 */
.page,
.dashboard {
  animation: enter .28s cubic-bezier(.22, .8, .3, 1) both;
}


@keyframes enter {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
}


.page-title,
.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  flex-wrap: wrap;

  padding-bottom: 20px;
  margin-bottom: 26px;
  border-bottom: 1px solid var(--rule);

  /* style.css 的 #app 带了 text-align: center，
     左侧标题块宽度又随各页描述长度变化，
     导致每个页面的标题水平位置都不一样。
     这里显式左对齐，标题都从内容左边缘起排。 */
  text-align: left;
}


.page-title h2,
.page-header h2 {
  margin: 0;
  font-size: 27px;
  font-weight: 500;
  letter-spacing: -.01em;
  /* 固定用墨色，避免跟随系统深色模式变成白字白底 */
  color: var(--ink);
}


.page-title p,
.page-header p {
  margin: 5px 0 0;
  max-width: 52ch;
  color: var(--ink-45);
  font-size: 13px;
}


/* ============================================================
   纸张（内容容器）
   ------------------------------------------------------------
   不做成一堆等大的圆角卡片：纸张只有白底 + 细边框，
   层级靠留白和分隔线，而不是阴影。
   ============================================================ */

.sheet,
.form-card,
.filter-card,
.toolbar,
.select-card,
.student-card,
.class-card,
.subject-card,
.score-card,
.ranking-card,
.table-card,
.chart-card,
.tip-card,
.empty-card {
  background: var(--sheet);
  border: 1px solid var(--rule);
  border-radius: var(--r-lg);
}


.sheet,
.form-card,
.filter-card,
.toolbar,
.select-card,
.student-card,
.class-card,
.subject-card,
.score-card,
.ranking-card,
.table-card,
.tip-card {
  margin-bottom: 18px;
}


.page > *:last-child,
.dashboard > *:last-child {
  margin-bottom: 0;
}


/* 操作说明：正文跟随 #app 的 text-align: center 会变成居中，
   与页面其它文字的左对齐基准不一致，这里同样显式左对齐。 */
.tip-card {
  text-align: left;
}


/* 纸张内的横向分隔栏 */
.sheet-bar,
.list-header,
.card-title,
.table-title,
.score-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;

  padding: 15px 22px;
  border-bottom: 1px solid var(--rule-soft);
}


.sheet-bar h3,
.list-header h3,
.card-title h3,
.table-title h3,
.score-header h3 {
  margin: 0;
  font-size: 14.5px;
  font-weight: 600;
  letter-spacing: .01em;
}


.sheet-bar > span,
.list-header > span,
.card-title > span,
.table-title > span,
.score-header > span {
  color: var(--ink-45);
  font-size: 12.5px;
}


.sheet-body {
  padding: 22px;
}


/* ============================================================
   数字层级
   ============================================================ */

.display {
  font-size: clamp(52px, 7vw, 76px);
  font-weight: 300;
  line-height: .92;
  letter-spacing: -.04em;
}


.display-unit {
  margin-left: 8px;
  font-size: 15px;
  font-weight: 400;
  color: var(--ink-25);
  letter-spacing: 0;
}


.stat-label {
  font-size: 12px;
  color: var(--ink-45);
}


.stat-value {
  font-size: 25px;
  font-weight: 400;
  line-height: 1.15;
  letter-spacing: -.02em;
}


/* 0—100 的刻度条：本产品的视觉记号 */
.gauge {
  position: relative;
  display: block;
  height: 3px;
  background: var(--rule-soft);
  border-radius: 2px;
  overflow: hidden;
}


.gauge i {
  position: absolute;
  inset: 0 auto 0 0;
  display: block;
  background: var(--ink);
  border-radius: 2px;
  transition: width .5s cubic-bezier(.22, .8, .3, 1);
}


.gauge.is-pass i {
  background: var(--pass);
}


.gauge.is-watch i {
  background: var(--watch);
}


.gauge.is-risk i {
  background: var(--risk);
}


/* ============================================================
   表单控件
   ============================================================ */

input[type="text"],
input[type="number"],
input:not([type]),
select {
  height: 34px;
  padding: 0 10px;

  border: 1px solid var(--rule);
  border-radius: var(--r);
  background: var(--sheet);

  color: var(--ink);
  font: inherit;
  font-size: 13.5px;

  outline: none;
  transition: border-color .14s, background .14s;
}


select {
  appearance: none;
  cursor: pointer;
  padding-right: 28px;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='none' stroke='%237d847d' stroke-width='1.5' stroke-linecap='round'><path d='M6 8.5l4 4 4-4'/></svg>");
  background-repeat: no-repeat;
  background-position: right 8px center;
  background-size: 14px;
}


input:hover,
select:hover {
  border-color: var(--ink-25);
}


input:focus,
select:focus {
  border-color: var(--ink);
}


input::placeholder {
  color: var(--ink-25);
}


input[type="number"] {
  font-family: var(--num);
  font-variant-numeric: tabular-nums;
}


input[type="checkbox"] {
  width: 14px;
  height: 14px;
  accent-color: var(--ink);
  cursor: pointer;
}


label {
  font-size: 13px;
  color: var(--ink-45);
}


/* ============================================================
   按钮
   ------------------------------------------------------------
   实心墨色 = 主操作；细线 = 次操作；纯文字 = 行内操作。
   没有渐变，没有彩色按钮。
   ============================================================ */

button {
  height: 34px;
  padding: 0 15px;

  border: 1px solid var(--rule);
  border-radius: var(--r);
  background: var(--sheet);

  color: var(--ink);
  font: inherit;
  font-size: 13px;

  cursor: pointer;
  transition: background .14s, border-color .14s, color .14s;
}


button:hover {
  border-color: var(--ink-25);
  background: var(--sheet-2);
}


button:active {
  background: var(--rule-soft);
}


/* 主操作 */
.add-button,
.save-button,
.generate-btn {
  border-color: var(--ink);
  background: var(--ink);
  color: var(--sheet);
}


.add-button:hover,
.save-button:hover,
.generate-btn:hover {
  background: #2e342f;
  border-color: #2e342f;
  color: var(--sheet);
}


/* 危险操作：靠文字颜色表达，不靠红色块 */
.delete-button,
.batch-delete-button {
  color: var(--risk);
}


.delete-button:hover,
.batch-delete-button:hover {
  border-color: var(--risk);
  background: var(--risk-wash);
}


/* 表格行内操作：纯文字 */
td button {
  height: 26px;
  padding: 0 8px;
  border-color: transparent;
  background: transparent;
  color: var(--ink-45);
  font-size: 12.5px;
}


td button:hover {
  background: var(--sheet-2);
  border-color: var(--rule);
  color: var(--ink);
}


td .delete-button {
  color: var(--ink-45);
}


td .delete-button:hover {
  color: var(--risk);
  border-color: var(--rule);
  background: var(--risk-wash);
}


.form-buttons {
  display: flex;
  gap: 10px;
  padding: 16px 22px;
  border-top: 1px solid var(--rule-soft);
  background: var(--sheet-2);
  border-radius: 0 0 var(--r-lg) var(--r-lg);
}


/* ============================================================
   表单
   ============================================================ */

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 18px 28px;
  padding: 22px;
}


.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}


.form-item label {
  font-size: 12px;
  color: var(--ink-45);
}


.form-item input,
.form-item select {
  width: 100%;
}


/* ============================================================
   表格
   ============================================================ */

.table-scroll {
  overflow-x: auto;
}


table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13.5px;
}


th,
td {
  padding: 0 14px;
  text-align: left;
  white-space: nowrap;       /* 姓名、科目不再被挤成竖排 */
  vertical-align: middle;
}


thead th {
  height: 38px;
  color: var(--ink-45);
  font-weight: 500;
  font-size: 12px;
  letter-spacing: .02em;
  border-bottom: 1px solid var(--rule);
  background: var(--sheet);
}


tbody td {
  height: 46px;
  color: var(--ink-70);
  border-bottom: 1px solid var(--rule-soft);
}


tbody tr:last-child td {
  border-bottom: 0;
}


tbody tr {
  transition: background .12s;
}


tbody tr:hover td {
  background: var(--sheet-2);
}


/* 数字列右对齐、等宽 */
.col-num,
th.col-num,
td.col-num {
  text-align: right;
  font-family: var(--num);
  font-variant-numeric: tabular-nums;
}


.cell-key {
  color: var(--ink);
  font-weight: 500;
}


.cell-muted {
  color: var(--ink-25);
}


.empty {
  height: 180px;
  text-align: center;
  color: var(--ink-45);
  font-size: 13px;
  white-space: normal;
}


.empty-note {
  display: block;
  margin-top: 6px;
  color: var(--ink-25);
  font-size: 12.5px;
}


/* ============================================================
   状态标记
   ------------------------------------------------------------
   一个小方块 + 文字。不用大面积色块。
   ============================================================ */

.tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
  color: var(--ink-70);
  white-space: nowrap;
}


.tag::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 1px;
  background: var(--ink-25);
}


.tag.normal {
  color: var(--pass);
}


.tag.normal::before {
  background: var(--pass);
}


.tag.warning {
  color: var(--watch);
}


.tag.warning::before {
  background: var(--watch);
}


.tag.danger {
  color: var(--risk);
}


.tag.danger::before {
  background: var(--risk);
}


.tag.not-recorded {
  color: var(--ink-25);
}


/* ============================================================
   响应式
   ============================================================ */

@media (max-width: 1000px) {

  .canvas {
    padding: 18px 22px 56px;
  }

}


@media (max-width: 760px) {

  .app .rail {
    width: var(--rail-narrow);
  }

  .app .canvas {
    margin-left: var(--rail-narrow);
  }

  .app .rail-text,
  .app .mark-sub,
  .app .rail-group-name {
    opacity: 0;
    pointer-events: none;
  }

  .mark {
    font-size: 13px;
    letter-spacing: 0;
    text-indent: 0;
  }

}


@media (prefers-reduced-motion: reduce) {

  *,
  *::before,
  *::after {
    animation-duration: .01ms !important;
    transition-duration: .01ms !important;
  }

}

</style>
