<script setup>
import campusImage from '../assets/campus-report.png'

const profileMeta = [
  { label: '姓名 / NAME', value: '林知夏' },
  { label: '学号 / ID', value: '20240218' },
  { label: '专业 / MAJOR', value: '软件工程' },
  { label: '班级 / CLASS', value: '软工 2402' },
  { label: '导师 / MENTOR', value: '陈思远' },
]

const metrics = [
  { value: '92.1', unit: '分', label: '加权平均分', en: 'WEIGHTED AVERAGE', note: '较上学期 +3.4' },
  { value: '21.0', unit: '学分', label: '已修学分', en: 'CREDITS EARNED', note: '专业课程全通过' },
  { value: '3', unit: '/ 116', label: '专业排名', en: 'MAJOR RANKING', note: '前 2.6%' },
]

const courses = [
  { no: '01', name: '数据结构与算法', type: '专业核心', credit: '4.0', score: 94, gpa: '4.0', level: '优秀' },
  { no: '02', name: 'Web 前端开发', type: '专业核心', credit: '4.0', score: 96, gpa: '4.0', level: '优秀' },
  { no: '03', name: '数据库原理', type: '专业核心', credit: '3.0', score: 91, gpa: '3.7', level: '优秀' },
  { no: '04', name: '计算机网络', type: '专业核心', credit: '3.0', score: 88, gpa: '3.3', level: '良好' },
  { no: '05', name: '软件工程导论', type: '专业核心', credit: '3.0', score: 92, gpa: '3.7', level: '优秀' },
  { no: '06', name: '大学英语 IV', type: '通识必修', credit: '2.0', score: 86, gpa: '3.3', level: '良好' },
  { no: '07', name: '工程实践：校园助手', type: '实践课程', credit: '2.0', score: 95, gpa: '4.0', level: '优秀' },
]

const skills = [
  { label: '前端工程', en: 'FRONT-END', score: 92 },
  { label: '数据结构', en: 'ALGORITHM', score: 88 },
  { label: '协作沟通', en: 'COLLABORATION', score: 90 },
  { label: '文档表达', en: 'WRITING', score: 86 },
]

const projects = [
  {
    no: 'A',
    name: '校园助手',
    en: 'CAMPUS HELPER',
    role: '独立开发 · 12 个组件',
    desc: '面向本校学生的课程与空教室查询工具。独立完成组件拆分、状态管理与移动端适配，并把首屏加载时间从 2.4s 优化到 1.1s。',
    tags: ['Vue 3', 'Vite', '性能优化'],
  },
  {
    no: 'B',
    name: '数据看板',
    en: 'DATAVISTA',
    role: '前端负责人 · 3 人协作',
    desc: '复刻学院数据周报，负责指标口径梳理、图表交互与加载态设计，支持 4 类筛选条件联动，让数据阅读更有秩序。',
    tags: ['ECharts', '响应式', '数据可视化'],
  },
]
</script>

<template>
  <article class="report" aria-label="林知夏的学业成长报告">
    <!-- 01. 封面区 -->
    <header class="report-hero" data-pdf-atomic>
      <div class="hero-topline">
        <div class="hero-brand">
          <span class="hero-brand-mark">知</span>
          <span>知夏 · 学业档案</span>
        </div>
        <span class="hero-topline-en">STUDENT LEARNING ARCHIVE</span>
        <span class="hero-topline-no">NO. 2402—03</span>
      </div>

      <div class="hero-body">
        <div class="hero-copy">
          <p class="hero-kicker"><span></span>SOFTWARE ENGINEERING / YEAR 02</p>
          <h1>学业成长<span class="hero-title-mark">报告</span></h1>
          <p class="hero-desc">把一学期的专注，整理成一份可以被看见的成长记录。</p>
        </div>

        <figure class="hero-figure">
          <img :src="campusImage" alt="校园图书馆插画" />
          <figcaption>
            <span>校园一隅 · 图书馆</span>
            <span>06 / 30</span>
          </figcaption>
        </figure>
      </div>

      <dl class="hero-meta">
        <div v-for="item in profileMeta" :key="item.label">
          <dt>{{ item.label }}</dt>
          <dd>{{ item.value }}</dd>
        </div>
      </dl>
    </header>

    <!-- 02. 学期概览 -->
    <section class="report-section" aria-labelledby="section-overview">
      <div class="section-lead" data-pdf-atomic>
        <div class="section-title-row">
          <span class="section-index">01</span>
          <h2 id="section-overview">学期概览</h2>
          <span class="section-line"></span>
          <span class="section-en">OVERVIEW</span>
        </div>
        <p class="section-intro">
          这一学期，知夏完成了从「会写页面」到「会设计完整交互」的转变。她开始主动拆解需求、记录取舍，也愿意在评审里听见不同的声音。比分数更值得记录的，是这些正在形成的工作方法。
        </p>
      </div>

      <div class="metric-grid" data-pdf-atomic>
        <div v-for="item in metrics" :key="item.label" class="metric-card">
          <span class="metric-en">{{ item.en }}</span>
          <p class="metric-value">
            {{ item.value }}<small>{{ item.unit }}</small>
          </p>
          <div class="metric-foot">
            <span>{{ item.label }}</span>
            <span>{{ item.note }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 03. 成绩明细 -->
    <section class="report-section" aria-labelledby="section-grades">
      <div class="grade-group" data-pdf-atomic>
        <div class="section-title-row">
          <span class="section-index">02</span>
          <h2 id="section-grades">成绩明细</h2>
          <span class="section-line"></span>
          <span class="section-en">ACADEMIC RECORD</span>
        </div>

        <div class="grade-subline">
          <span>2025—2026 学年 · 第二学期</span>
          <span>专业课程 / 共 7 门</span>
        </div>

        <div class="table-wrap">
          <table class="grade-table">
            <thead>
              <tr>
                <th class="col-no">序号</th>
                <th class="col-course">课程名称</th>
                <th>类别</th>
                <th class="col-number">学分</th>
                <th class="col-number">成绩</th>
                <th class="col-number">绩点</th>
                <th class="col-level">等级</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="course in courses" :key="course.no">
                <td class="cell-no">{{ course.no }}</td>
                <td class="cell-course">{{ course.name }}</td>
                <td class="cell-type">{{ course.type }}</td>
                <td class="cell-number">{{ course.credit }}</td>
                <td class="cell-score">{{ course.score }}</td>
                <td class="cell-number">{{ course.gpa }}</td>
                <td>
                  <span class="grade-badge" :class="course.level === '优秀' ? 'is-excellent' : 'is-good'">
                    {{ course.level }}
                  </span>
                </td>
              </tr>
            </tbody>
            <tfoot>
              <tr>
                <td colspan="3" class="cell-total">合计 / TOTAL</td>
                <td class="cell-number">21.0</td>
                <td class="cell-score">92.1</td>
                <td class="cell-number">3.75</td>
                <td class="cell-number">—</td>
              </tr>
            </tfoot>
          </table>
        </div>

        <p class="table-note">
          注：总评成绩由平时作业 30%、课程项目 30% 与期末考核 40% 组成；绩点按 4.0 制计算。
        </p>
      </div>
    </section>

    <!-- 04. 能力画像 -->
    <section class="report-section" aria-labelledby="section-skills">
      <div class="skills-group" data-pdf-atomic>
        <div class="section-title-row">
          <span class="section-index">03</span>
          <h2 id="section-skills">能力画像</h2>
          <span class="section-line"></span>
          <span class="section-en">CAPABILITY</span>
        </div>

        <div class="skills-layout">
          <div class="skill-list">
            <div v-for="skill in skills" :key="skill.label" class="skill-item">
              <div class="skill-head">
                <span>{{ skill.label }}<em>{{ skill.en }}</em></span>
                <strong>{{ skill.score }}</strong>
              </div>
              <div class="skill-track">
                <span :style="{ width: `${skill.score}%` }"></span>
              </div>
            </div>
          </div>

          <aside class="skill-note">
            <span class="skill-note-mark">“</span>
            <p class="skill-note-quote">把复杂留给自己，<br />把清晰留给用户。</p>
            <p class="skill-note-label">本学期关键词</p>
            <div class="skill-tags">
              <span>组件化</span>
              <span>可访问性</span>
              <span>性能</span>
              <span>复盘</span>
            </div>
          </aside>
        </div>
      </div>
    </section>

    <!-- 05. 项目与实践 -->
    <section class="report-section" aria-labelledby="section-projects">
      <div class="project-group" data-pdf-atomic>
        <div class="section-title-row">
          <span class="section-index">04</span>
          <h2 id="section-projects">项目与实践</h2>
          <span class="section-line"></span>
          <span class="section-en">SELECTED WORK</span>
        </div>

        <div class="project-grid">
          <article v-for="project in projects" :key="project.no" class="project-card">
            <div class="project-top">
              <span class="project-no">{{ project.no }}</span>
              <span class="project-en">{{ project.en }}</span>
            </div>
            <h3>{{ project.name }}</h3>
            <p class="project-role">{{ project.role }}</p>
            <p class="project-desc">{{ project.desc }}</p>
            <div class="project-tags">
              <span v-for="tag in project.tags" :key="tag">{{ tag }}</span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- 06. 导师评语 -->
    <section class="report-section" aria-labelledby="section-mentor">
      <div class="advisor-group" data-pdf-atomic>
        <div class="section-title-row">
          <span class="section-index">05</span>
          <h2 id="section-mentor">导师评语</h2>
          <span class="section-line"></span>
          <span class="section-en">MENTOR'S NOTE</span>
        </div>

        <div class="advisor-panel">
          <span class="advisor-quote-mark">“</span>
          <p class="advisor-text">
            知夏的作业有一种难得的「完成度」：不仅功能可用，还会照顾到空状态、错误提示和阅读节奏。继续把这种对细节的在意，延伸到更复杂的系统里。
          </p>
          <div class="advisor-foot">
            <div>
              <p class="advisor-name">陈思远</p>
              <p class="advisor-title">软件工程专业 · 学业导师</p>
            </div>
            <div class="advisor-seal">已阅</div>
            <span class="advisor-date">2026.06.30</span>
          </div>
        </div>
      </div>
    </section>

    <footer class="report-footer" data-pdf-atomic>
      <div class="footer-brand">
        <span class="footer-mark">知</span>
        <span>知夏 · 学业档案</span>
      </div>
      <span class="footer-note">本报告由学习档案系统生成 · 数据截至 2026.06.30</span>
      <span class="footer-end">END / 2026</span>
    </footer>
  </article>
</template>

<style scoped>
.report {
  width: 794px;
  padding: 46px 48px 38px;
  color: #1c2c24;
  background: #fffdf8;
  font-family: var(--sans);
  font-size: 12px;
  line-height: 1.65;
  letter-spacing: 0.01em;
}

.report p,
.report h1,
.report h2,
.report h3,
.report dl,
.report dd,
.report figure {
  margin: 0;
}

/* ---------- 封面 ---------- */
.report-hero {
  padding-bottom: 2px;
}

.hero-topline {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid #dcd6c8;
  color: #526158;
  font-size: 9px;
  letter-spacing: 0.16em;
}

.hero-brand {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #21372c;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.hero-brand-mark {
  display: grid;
  width: 22px;
  height: 22px;
  place-items: center;
  color: #f8f1e3;
  background: #21372c;
  font-family: var(--serif);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0;
}

.hero-topline-en {
  flex: 1;
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.18em;
}

.hero-topline-no {
  color: #8f978f;
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.08em;
}

.hero-body {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 278px;
  gap: 30px;
  align-items: center;
  padding: 28px 0 22px;
}

.hero-kicker {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #8b6b58;
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.16em;
}

.hero-kicker span {
  width: 18px;
  height: 1px;
  background: #b55f42;
}

.hero-copy h1 {
  margin-top: 13px;
  color: #1a2d23;
  font-family: var(--serif);
  font-size: 52px;
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.055em;
}

.hero-title-mark {
  position: relative;
  display: inline-block;
  margin-left: 7px;
  color: #b55f42;
}

.hero-title-mark::after {
  position: absolute;
  right: 1px;
  bottom: -4px;
  left: 3px;
  height: 4px;
  content: '';
  background: #d8b09d;
}

.hero-desc {
  max-width: 336px;
  margin-top: 19px !important;
  color: #6b756d;
  font-size: 12px;
  line-height: 1.9;
  letter-spacing: 0.06em;
}

.hero-figure {
  width: 278px;
}

.hero-figure img {
  display: block;
  width: 278px;
  height: 185px;
  border: 1px solid #ded7c8;
  border-radius: 2px;
  background: #e9e2d2;
}

.hero-figure figcaption {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 1px 0;
  color: #7c877e;
  font-family: var(--mono);
  font-size: 7.5px;
  letter-spacing: 0.06em;
}

.hero-meta {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  overflow: hidden;
  border: 1px solid #e1dbce;
  background: #f7f3e9;
}

.hero-meta > div {
  padding: 10px 12px 9px;
  border-left: 1px solid #e5dfd2;
}

.hero-meta > div:first-child {
  border-left: 0;
}

.hero-meta dt {
  color: #8a928a;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.04em;
}

.hero-meta dd {
  margin-top: 2px;
  color: #263a2f;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

/* ---------- 通用章节 ---------- */
.report-section {
  margin-top: 26px;
}

.section-title-row {
  display: flex;
  align-items: center;
  gap: 11px;
  min-height: 26px;
}

.section-index {
  color: #b55f42;
  font-family: var(--mono);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.section-title-row h2 {
  color: #21372c;
  font-family: var(--serif);
  font-size: 22px;
  font-weight: 700;
  line-height: 1.2;
  letter-spacing: 0.02em;
  white-space: nowrap;
}

.section-line {
  flex: 1;
  height: 1px;
  margin-left: 3px;
  background: #ded8ca;
}

.section-en {
  color: #9aa198;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.1em;
  white-space: nowrap;
}

.section-intro {
  max-width: 660px;
  margin-top: 10px !important;
  color: #5b675f;
  font-size: 12.5px;
  line-height: 1.9;
  text-align: justify;
}

/* ---------- 概览指标 ---------- */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 16px;
}

.metric-card {
  position: relative;
  min-height: 94px;
  padding: 12px 14px 11px;
  border-top: 2px solid #b55f42;
  background: #f7f3e9;
}

.metric-card:nth-child(2) {
  border-top-color: #5f7564;
}

.metric-card:nth-child(3) {
  border-top-color: #b28a55;
}

.metric-en {
  color: #9a9e94;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.1em;
}

.metric-value {
  margin-top: 4px !important;
  color: #1e3327;
  font-family: var(--serif);
  font-size: 29px;
  font-weight: 700;
  line-height: 1.05;
  letter-spacing: -0.03em;
}

.metric-value small {
  margin-left: 3px;
  color: #6f7c71;
  font-family: var(--sans);
  font-size: 9px;
  font-weight: 400;
  letter-spacing: 0;
}

.metric-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 7px;
  color: #4f5e53;
  font-size: 9.5px;
}

.metric-foot span:last-child {
  color: #9b8b78;
  font-size: 8px;
}

/* ---------- 成绩表 ---------- */
.grade-subline {
  display: flex;
  justify-content: space-between;
  margin: 5px 1px 9px;
  color: #858d84;
  font-size: 8.5px;
  letter-spacing: 0.04em;
}

.table-wrap {
  overflow: hidden;
  border: 1px solid #d9d3c5;
}

.grade-table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  font-size: 10.5px;
  font-variant-numeric: tabular-nums;
}

.grade-table th {
  height: 31px;
  padding: 0 9px;
  color: #4a5a4f;
  background: #edf0e6;
  font-size: 8.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-align: left;
}

.grade-table td {
  height: 37px;
  padding: 0 9px;
  border-top: 1px solid #e5dfd2;
  color: #35463b;
}

.grade-table .col-no {
  width: 42px;
  text-align: center;
}

.grade-table .col-course {
  width: 210px;
}

.grade-table .col-number {
  width: 57px;
  text-align: center;
}

.grade-table .col-level {
  width: 62px;
  text-align: center;
}

.grade-table td:nth-child(4),
.grade-table td:nth-child(5),
.grade-table td:nth-child(6),
.grade-table td:nth-child(7) {
  text-align: center;
}

.grade-table tbody tr:nth-child(even) {
  background: #fcfaf4;
}

.cell-no {
  color: #a3a69c !important;
  font-family: var(--mono);
  font-size: 8px;
  text-align: center;
}

.cell-course {
  color: #1f3328 !important;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.cell-type {
  color: #7f887f !important;
  font-size: 8.5px;
}

.cell-score {
  color: #a65035 !important;
  font-family: var(--serif);
  font-size: 14px;
  font-weight: 700;
  text-align: center;
}

.grade-badge {
  display: inline-block;
  width: 36px;
  padding: 2px 0;
  border: 1px solid #d9cfbe;
  color: #7d6d5a;
  font-size: 7px;
  line-height: 1.3;
  text-align: center;
}

.grade-badge.is-excellent {
  border-color: #d5b5a5;
  color: #a65035;
  background: #fbefe9;
}

.grade-badge.is-good {
  border-color: #ccd4c7;
  color: #5f7564;
  background: #f1f4ed;
}

.grade-table tfoot td {
  height: 34px;
  border-top: 1px solid #cfc8b9;
  color: #46574b;
  background: #f5f1e6;
  font-size: 9px;
  font-weight: 700;
}

.cell-total {
  color: #7f887f !important;
  font-size: 7.5px !important;
  letter-spacing: 0.06em;
}

.table-note {
  margin-top: 7px !important;
  color: #999c91;
  font-size: 7.5px;
  line-height: 1.6;
}

/* ---------- 能力画像 ---------- */
.skills-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.18fr) minmax(0, 0.82fr);
  gap: 18px;
  margin-top: 13px;
}

.skill-list {
  padding: 4px 0;
}

.skill-item {
  margin-bottom: 13px;
}

.skill-item:last-child {
  margin-bottom: 0;
}

.skill-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 6px;
  color: #3b4e42;
  font-size: 10.5px;
}

.skill-head em {
  margin-left: 8px;
  color: #a4a89d;
  font-family: var(--mono);
  font-size: 6px;
  font-style: normal;
  letter-spacing: 0.08em;
}

.skill-head strong {
  color: #b55f42;
  font-family: var(--serif);
  font-size: 13px;
  font-weight: 700;
}

.skill-track {
  height: 5px;
  overflow: hidden;
  background: #e9e7dc;
}

.skill-track span {
  display: block;
  height: 100%;
  background: linear-gradient(to right, #708475, #a3b29e);
}

.skill-item:nth-child(2n) .skill-track span {
  background: linear-gradient(to right, #b87458, #dbb49e);
}

.skill-note {
  position: relative;
  min-height: 178px;
  padding: 15px 18px 14px;
  overflow: hidden;
  color: #f5eedf;
  background: #22382c;
}

.skill-note-mark {
  display: block;
  height: 21px;
  color: #caa68c;
  font-family: var(--serif);
  font-size: 38px;
  line-height: 0.9;
}

.skill-note-quote {
  margin-top: 1px !important;
  font-family: var(--serif);
  font-size: 15px;
  line-height: 1.6;
  letter-spacing: 0.04em;
}

.skill-note-label {
  margin-top: 12px !important;
  color: #9caf9f;
  font-size: 7px;
  letter-spacing: 0.08em;
}

.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 6px;
}

.skill-tags span {
  padding: 3px 7px;
  border: 1px solid rgba(235, 226, 207, 0.28);
  color: #d9d1bf;
  font-size: 7.5px;
  line-height: 1.3;
}

/* ---------- 项目 ---------- */
.project-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 11px;
  margin-top: 13px;
}

.project-card {
  padding: 13px 15px 12px;
  border: 1px solid #ddd6c6;
  background: #fffcf4;
}

.project-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.project-no {
  color: #b55f42;
  font-family: var(--serif);
  font-size: 14px;
  font-weight: 700;
}

.project-en {
  color: #a7aa9e;
  font-family: var(--mono);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.project-card h3 {
  margin-top: 2px !important;
  color: #20352a;
  font-family: var(--serif);
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.03em;
}

.project-role {
  margin-top: 2px !important;
  color: #9a806c;
  font-size: 7.5px;
  letter-spacing: 0.02em;
}

.project-desc {
  margin-top: 8px !important;
  color: #657067;
  font-size: 9px;
  line-height: 1.75;
  text-align: justify;
}

.project-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 9px;
}

.project-tags span {
  padding: 2px 6px;
  color: #6d7d70;
  background: #eef1e8;
  font-family: var(--mono);
  font-size: 6.5px;
  line-height: 1.4;
}

/* ---------- 导师评语 ---------- */
.advisor-panel {
  position: relative;
  margin-top: 12px;
  padding: 16px 20px 14px;
  border-left: 3px solid #b55f42;
  background: #f7f3e9;
}

.advisor-quote-mark {
  position: absolute;
  top: 4px;
  right: 16px;
  color: #e4d7c7;
  font-family: var(--serif);
  font-size: 58px;
  line-height: 1;
}

.advisor-text {
  position: relative;
  max-width: 590px;
  color: #4a5b50;
  font-family: var(--serif);
  font-size: 13px;
  line-height: 1.9;
  text-align: justify;
}

.advisor-foot {
  display: flex;
  align-items: flex-end;
  gap: 14px;
  margin-top: 12px;
}

.advisor-name {
  color: #253a2e;
  font-family: var(--serif);
  font-size: 12px;
  font-weight: 700;
}

.advisor-title {
  margin-top: 1px !important;
  color: #92988e;
  font-size: 7.5px;
}

.advisor-seal {
  display: grid;
  width: 30px;
  height: 30px;
  margin-left: auto;
  place-items: center;
  border: 1px solid #c98b73;
  border-radius: 50%;
  color: #b55f42;
  font-family: var(--serif);
  font-size: 7px;
  letter-spacing: 0.04em;
}

.advisor-date {
  color: #8f958b;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.04em;
}

/* ---------- 页脚 ---------- */
.report-footer {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 25px;
  padding-top: 10px;
  border-top: 1px solid #ddd7c9;
  color: #8d948b;
  font-size: 8px;
}

.footer-brand {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #56655a;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.footer-mark {
  display: grid;
  width: 16px;
  height: 16px;
  place-items: center;
  color: #f8f1e3;
  background: #21372c;
  font-family: var(--serif);
  font-size: 9px;
}

.footer-note {
  flex: 1;
  color: #a2a69c;
  font-size: 7px;
  letter-spacing: 0.02em;
}

.footer-end {
  color: #a3a69b;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.12em;
}
</style>
