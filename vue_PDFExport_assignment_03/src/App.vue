<script setup>
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'

import ReportDocument from './components/ReportDocument.vue'
import { usePdfExport } from './composables/usePdfExport'

const DEFAULT_FILE_NAME = '林知夏-前端作业.pdf'

const fileName = ref(DEFAULT_FILE_NAME)
const paperSize = ref('A4')
const reportRef = ref(null)

const { isExporting, progress, stage, lastResult, exportPdf } = usePdfExport()

const canResetName = computed(() => fileName.value !== DEFAULT_FILE_NAME)

function normalizeFileName(rawValue) {
  const base = String(rawValue ?? '')
    .trim()
    .replace(/\.pdf$/i, '')
    .replace(/[\\/:*?"<>|\u0000-\u001f]+/g, '-')
    .replace(/\s+/g, ' ')
    .replace(/\s*-\s*/g, '-')
    .replace(/-{2,}/g, '-')
    .replace(/^[.\-\s]+|[.\-\s]+$/g, '')
    .slice(0, 60)
    .trim()

  return base ? `${base}.pdf` : ''
}

function resetFileName() {
  fileName.value = DEFAULT_FILE_NAME
}

async function handleExport() {
  if (isExporting.value) return

  const outputFileName = normalizeFileName(fileName.value)
  if (!outputFileName) {
    ElMessage.warning('请先填写 PDF 文件名')
    return
  }

  fileName.value = outputFileName

  try {
    await exportPdf(reportRef.value, outputFileName)
    ElMessage.success('PDF 导出成功，已开始下载')
  } catch (error) {
    console.error('[PDF Export] 导出失败：', error)
    ElMessage.error({
      message: `PDF 导出失败：${error?.message || '请刷新页面后重试'}`,
      duration: 5000,
      showClose: true,
    })
  }
}
</script>

<template>
  <div class="studio-shell">
    <header class="studio-header">
      <div class="studio-brand">
        <span class="studio-brand-mark">知</span>
        <div class="studio-brand-copy">
          <strong>STUDY ARCHIVE</strong>
          <span>学业档案 · PDF Studio</span>
        </div>
      </div>

      <div class="studio-header-meta">
        <span class="header-assignment">第三次作业</span>
        <span class="header-divider"></span>
        <span class="header-tech">Vue 3&nbsp;&nbsp;/&nbsp;&nbsp;html2canvas&nbsp;&nbsp;/&nbsp;&nbsp;jsPDF</span>
      </div>
    </header>

    <main class="studio-main">
      <!-- 操作控制区域：与 PDF 导出区域完全分离 -->
      <aside class="control-column" aria-label="操作控制区域">
        <div class="control-intro">
          <p class="eyebrow"><span></span>CONTROL PANEL / 操作控制区</p>
          <h1>把一页网页，<br /><em>装订</em>成一份报告。</h1>
          <p class="control-intro-text">
            输入文件名，点击导出。页面会以 2 倍像素渲染，再按内容的安全边界自动分页，装进一张张 A4 纸里。
          </p>
        </div>

        <section class="control-card" aria-labelledby="settings-title">
          <div class="card-heading">
            <h2 id="settings-title">导出设置</h2>
            <span>SETTINGS / 03</span>
          </div>

          <div class="form-field">
            <label for="pdf-filename">
              文件名
              <span>FILENAME</span>
            </label>
            <div class="text-input-wrap">
              <input
                id="pdf-filename"
                v-model="fileName"
                type="text"
                maxlength="64"
                autocomplete="off"
                spellcheck="false"
                placeholder="学生姓名-前端作业.pdf"
                aria-describedby="filename-hint"
                @keyup.enter="handleExport"
              />
              <button
                v-if="canResetName"
                class="reset-name"
                type="button"
                title="恢复默认文件名"
                aria-label="恢复默认文件名"
                @click="resetFileName"
              >
                <svg viewBox="0 0 20 20" aria-hidden="true">
                  <path d="M4.2 7.2A6.2 6.2 0 1 1 4 11.6" />
                  <path d="M4.4 3.6v4.1h4.1" />
                </svg>
              </button>
            </div>
            <p id="filename-hint" class="field-hint">
              默认「学生姓名-前端作业.pdf」，会自动过滤 \ / : * ? 等非法字符
            </p>
          </div>

          <div class="form-field">
            <label for="paper-size">
              纸张尺寸
              <span>PAPER SIZE</span>
            </label>
            <div class="select-wrap">
              <select id="paper-size" v-model="paperSize" aria-describedby="paper-hint">
                <option value="A4">A4 · 210 × 297 mm</option>
              </select>
              <svg viewBox="0 0 16 16" aria-hidden="true">
                <path d="m4 6 4 4 4-4" />
              </svg>
            </div>
            <p id="paper-hint" class="field-hint">纵向 · 上下左右各留 10 mm 页边距</p>
          </div>

          <div class="feature-list" aria-label="导出能力">
            <span><i></i>2× 高清渲染</span>
            <span><i></i>智能安全分页</span>
            <span><i></i>中文不乱码</span>
            <span><i></i>本地图片同源</span>
          </div>

          <button
            class="export-button"
            type="button"
            :disabled="isExporting"
            :aria-busy="isExporting"
            @click="handleExport"
          >
            <span v-if="isExporting" class="button-spinner" aria-hidden="true"></span>
            <svg v-else class="button-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 3v12" />
              <path d="m7.5 10.5 4.5 4.5 4.5-4.5" />
              <path d="M4.5 17.5v1.2a1.8 1.8 0 0 0 1.8 1.8h11.4a1.8 1.8 0 0 0 1.8-1.8v-1.2" />
            </svg>
            <span>{{ isExporting ? stage || '正在生成 PDF' : '导出 PDF' }}</span>
            <span class="button-tag">{{ isExporting ? `${progress}%` : 'A4' }}</span>
          </button>

          <div v-if="isExporting" class="progress-block" aria-live="polite">
            <div class="progress-copy">
              <span>{{ stage }}</span>
              <span>{{ progress }}%</span>
            </div>
            <div class="progress-track">
              <span :style="{ width: `${progress}%` }"></span>
            </div>
          </div>

          <p class="control-note">
            <svg viewBox="0 0 20 20" aria-hidden="true">
              <rect x="4.2" y="8.4" width="11.6" height="8.2" rx="1.8" />
              <path d="M6.8 8.4V6.3a3.2 3.2 0 0 1 6.4 0v2.1" />
            </svg>
            控制面板在导出区域之外，不会写入 PDF
          </p>
        </section>

        <section class="process-card" aria-labelledby="process-title">
          <div class="process-heading">
            <h2 id="process-title">导出流程</h2>
            <span>HOW IT WORKS</span>
          </div>
          <ol class="process-list">
            <li>
              <span class="process-no">01</span>
              <div>
                <strong>DOM</strong>
                <p>锁定报告节点，等待字体与本地图片加载完成。</p>
              </div>
            </li>
            <li>
              <span class="process-no">02</span>
              <div>
                <strong>CANVAS</strong>
                <p>html2canvas 以 2× 比例渲染，保留颜色、边框与间距。</p>
              </div>
            </li>
            <li>
              <span class="process-no">03</span>
              <div>
                <strong>PDF</strong>
                <p>按块级安全断点裁切长图，写入 A4 页面并触发下载。</p>
              </div>
            </li>
          </ol>
        </section>

        <p v-if="lastResult" class="last-export">
          <span></span>
          上次导出：{{ lastResult.pageCount }} 页 · {{ lastResult.fileName }}
        </p>
      </aside>

      <!-- PDF 导出区域：ref 指向的节点才是 html2canvas 的截图目标 -->
      <section class="preview-column" aria-labelledby="preview-title">
        <div class="preview-toolbar">
          <div>
            <p class="preview-eyebrow">LIVE PREVIEW</p>
            <h2 id="preview-title">
              PDF 导出区域
              <span>A4 · 210 × 297 mm</span>
            </h2>
          </div>
          <div class="preview-chips" aria-label="预览参数">
            <span>2×</span>
            <span>纵向</span>
            <span class="live-chip"><i></i>就绪</span>
          </div>
        </div>

        <div class="preview-stage">
          <div class="paper-frame">
            <div id="pdf-export-area" ref="reportRef" class="report-paper">
              <ReportDocument />
            </div>
          </div>

          <transition name="overlay-fade">
            <div v-if="isExporting" class="export-overlay" role="status" aria-live="polite">
              <div class="overlay-card">
                <div class="overlay-spinner"></div>
                <p class="overlay-label">正在装订 PDF</p>
                <p class="overlay-stage">{{ stage }}</p>
                <div class="overlay-progress">
                  <span :style="{ width: `${progress}%` }"></span>
                </div>
                <p class="overlay-percent">{{ progress }}%</p>
              </div>
            </div>
          </transition>
        </div>

        <p class="preview-footnote">
          <span></span>
          预览为连续长页；导出时按内容块的安全边界分页，文字与表格单元格不会被拦腰截断。
        </p>
      </section>
    </main>
  </div>
</template>

<style scoped>
.studio-shell {
  width: 100%;
  max-width: 1480px;
  margin: 0 auto;
  padding: 0 34px 52px;
}

.studio-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 84px;
  gap: 24px;
  border-bottom: 1px solid rgba(33, 55, 44, 0.14);
}

.studio-brand {
  display: flex;
  align-items: center;
  gap: 11px;
}

.studio-brand-mark {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  color: #f8f1e3;
  background: #21372c;
  font-family: var(--serif);
  font-size: 18px;
  font-weight: 700;
  box-shadow: 3px 3px 0 rgba(181, 95, 66, 0.28);
}

.studio-brand-copy {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.studio-brand-copy strong {
  color: #22382c;
  font-family: var(--mono);
  font-size: 9px;
  letter-spacing: 0.14em;
}

.studio-brand-copy span {
  color: #7b877d;
  font-size: 9px;
  letter-spacing: 0.07em;
}

.studio-header-meta {
  display: flex;
  align-items: center;
  gap: 13px;
  color: #7e897f;
}

.header-assignment {
  padding: 5px 9px;
  color: #8e513a;
  border: 1px solid rgba(181, 95, 66, 0.28);
  background: rgba(255, 253, 248, 0.5);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.header-divider {
  width: 22px;
  height: 1px;
  background: #bcc4b8;
}

.header-tech {
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.04em;
}

.studio-main {
  display: grid;
  grid-template-columns: 344px minmax(0, 1fr);
  gap: 38px;
  align-items: start;
  padding-top: 38px;
}

/* ---------- 左侧控制区 ---------- */
.control-column {
  position: sticky;
  top: 24px;
  min-width: 0;
}

.control-intro {
  margin-bottom: 22px;
  padding: 0 3px;
}

.eyebrow {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 13px;
  color: #98705d;
  font-family: var(--mono);
  font-size: 8px;
  letter-spacing: 0.13em;
}

.eyebrow span {
  width: 21px;
  height: 1px;
  background: #b55f42;
}

.control-intro h1 {
  margin: 0;
  color: #1d3026;
  font-family: var(--serif);
  font-size: 35px;
  font-weight: 700;
  line-height: 1.32;
  letter-spacing: -0.045em;
}

.control-intro h1 em {
  color: #b55f42;
  font-style: normal;
}

.control-intro-text {
  margin: 14px 0 0;
  color: #657168;
  font-size: 11.5px;
  line-height: 1.85;
  letter-spacing: 0.02em;
}

.control-card {
  padding: 21px 21px 18px;
  border: 1px solid rgba(33, 55, 44, 0.13);
  border-radius: 18px;
  background: rgba(255, 253, 248, 0.86);
  box-shadow: 0 18px 50px rgba(39, 57, 46, 0.09);
}

.card-heading,
.process-heading {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
}

.card-heading h2,
.process-heading h2 {
  margin: 0;
  color: #243a2d;
  font-family: var(--serif);
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.card-heading span,
.process-heading span {
  color: #9b9f94;
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.1em;
}

.form-field {
  margin-top: 18px;
}

.form-field label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 6px;
  color: #44564a;
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
}

.form-field label span {
  color: #9ca097;
  font-family: var(--mono);
  font-size: 6.5px;
  font-weight: 400;
  letter-spacing: 0.09em;
}

.text-input-wrap {
  position: relative;
}

.text-input-wrap input {
  width: 100%;
  height: 42px;
  padding: 0 39px 0 12px;
  border: 1px solid #d5d8ca;
  border-radius: 2px;
  outline: 0;
  color: #263b2e;
  background: #fffefa;
  font-size: 12px;
  letter-spacing: 0.02em;
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.text-input-wrap input::placeholder {
  color: #b2b5aa;
}

.text-input-wrap input:hover {
  border-color: #bcc4b4;
}

.text-input-wrap input:focus {
  border-color: #7d9683;
  box-shadow: 0 0 0 3px rgba(125, 150, 131, 0.13);
}

.reset-name {
  position: absolute;
  top: 50%;
  right: 7px;
  display: grid;
  width: 27px;
  height: 27px;
  padding: 0;
  place-items: center;
  border-radius: 50%;
  color: #849086;
  background: transparent;
  cursor: pointer;
  transform: translateY(-50%);
  transition:
    color 0.18s ease,
    background-color 0.18s ease;
}

.reset-name:hover {
  color: #b55f42;
  background: #f4e9e2;
}

.reset-name svg {
  width: 14px;
  height: 14px;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.4;
}

.field-hint {
  margin: 6px 0 0;
  color: #939b92;
  font-size: 8.5px;
  line-height: 1.6;
}

.select-wrap {
  position: relative;
}

.select-wrap select {
  width: 100%;
  height: 42px;
  padding: 0 35px 0 12px;
  border: 1px solid #d5d8ca;
  border-radius: 2px;
  outline: 0;
  color: #263b2e;
  background: #fffefa;
  font-size: 11.5px;
  letter-spacing: 0.01em;
  appearance: none;
  cursor: pointer;
}

.select-wrap select:focus {
  border-color: #7d9683;
  box-shadow: 0 0 0 3px rgba(125, 150, 131, 0.13);
}

.select-wrap svg {
  position: absolute;
  top: 50%;
  right: 12px;
  width: 14px;
  height: 14px;
  fill: none;
  stroke: #718074;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.4;
  pointer-events: none;
  transform: translateY(-50%);
}

.feature-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px 10px;
  margin-top: 17px;
  padding-top: 14px;
  border-top: 1px dashed #d9dbcf;
}

.feature-list span {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #738076;
  font-size: 8.5px;
}

.feature-list i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #9dad9a;
}

.export-button {
  display: flex;
  align-items: center;
  gap: 9px;
  width: 100%;
  height: 48px;
  margin-top: 18px;
  padding: 0 14px;
  border-radius: 2px;
  color: #f7f0e1;
  background: #21372c;
  cursor: pointer;
  transition:
    background-color 0.2s ease,
    transform 0.2s ease,
    box-shadow 0.2s ease;
}

.export-button:hover:not(:disabled) {
  background: #2d4939;
  box-shadow: 0 10px 24px rgba(33, 55, 44, 0.18);
  transform: translateY(-1px);
}

.export-button:active:not(:disabled) {
  transform: translateY(0);
}

.export-button:focus-visible {
  outline: 2px solid #b55f42;
  outline-offset: 3px;
}

.export-button:disabled {
  cursor: wait;
  opacity: 0.9;
}

.button-icon {
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.5;
}

.export-button > span:not(.button-tag):not(.button-spinner) {
  flex: 1;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-align: left;
}

.button-tag {
  color: #b7c6b8;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.08em;
}

.button-spinner {
  width: 16px;
  height: 16px;
  border: 1.5px solid rgba(247, 240, 225, 0.35);
  border-top-color: #f7f0e1;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.progress-block {
  margin-top: 12px;
}

.progress-copy {
  display: flex;
  justify-content: space-between;
  color: #7d897e;
  font-size: 8px;
}

.progress-copy span:last-child {
  font-family: var(--mono);
  color: #b55f42;
}

.progress-track {
  height: 3px;
  margin-top: 6px;
  overflow: hidden;
  background: #e4e6dc;
}

.progress-track span {
  display: block;
  height: 100%;
  background: #b55f42;
  transition: width 0.25s ease;
}

.control-note {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 12px 0 0;
  color: #9a9f94;
  font-size: 8px;
  line-height: 1.5;
}

.control-note svg {
  width: 13px;
  height: 13px;
  flex: 0 0 auto;
  fill: none;
  stroke: #94a096;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 1.2;
}

.process-card {
  margin-top: 17px;
  padding: 18px 21px 16px;
  border: 1px solid rgba(33, 55, 44, 0.1);
  border-radius: 18px;
  background: rgba(255, 253, 248, 0.46);
}

.process-list {
  margin: 13px 0 0;
  padding: 0;
  list-style: none;
}

.process-list li {
  display: grid;
  grid-template-columns: 23px minmax(0, 1fr);
  gap: 8px;
  padding: 8px 0;
  border-top: 1px solid rgba(33, 55, 44, 0.08);
}

.process-list li:first-child {
  border-top: 0;
  padding-top: 2px;
}

.process-no {
  color: #b27c66;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.02em;
}

.process-list strong {
  color: #4a5e50;
  font-family: var(--mono);
  font-size: 7.5px;
  letter-spacing: 0.1em;
}

.process-list p {
  margin: 2px 0 0;
  color: #818b81;
  font-size: 8.5px;
  line-height: 1.6;
}

.last-export {
  display: flex;
  align-items: center;
  gap: 7px;
  margin: 15px 4px 0;
  color: #7e8b80;
  font-size: 8.5px;
}

.last-export span {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #7d9a7f;
  box-shadow: 0 0 0 3px rgba(125, 154, 127, 0.13);
}

/* ---------- 右侧预览区 ---------- */
.preview-column {
  min-width: 0;
}

.preview-toolbar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  padding: 0 4px 13px;
}

.preview-eyebrow {
  margin: 0 0 4px;
  color: #9a725e;
  font-family: var(--mono);
  font-size: 7px;
  letter-spacing: 0.13em;
}

.preview-toolbar h2 {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin: 0;
  color: #20362a;
  font-family: var(--serif);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.02em;
}

.preview-toolbar h2 span {
  color: #8e988e;
  font-family: var(--mono);
  font-size: 7.5px;
  font-weight: 400;
  letter-spacing: 0.04em;
}

.preview-chips {
  display: flex;
  align-items: center;
  gap: 5px;
}

.preview-chips > span {
  padding: 4px 7px;
  border: 1px solid rgba(33, 55, 44, 0.13);
  color: #7e8a80;
  background: rgba(255, 253, 248, 0.4);
  font-family: var(--mono);
  font-size: 6.5px;
  letter-spacing: 0.06em;
}

.preview-chips .live-chip {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #54745a;
  border-color: rgba(84, 116, 90, 0.23);
}

.live-chip i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #6e946f;
}

.preview-stage {
  position: relative;
  padding: 30px;
  overflow: auto;
  border: 1px solid rgba(33, 55, 44, 0.12);
  border-radius: 22px;
  background:
    linear-gradient(rgba(255, 255, 255, 0.52), rgba(255, 255, 255, 0.12)),
    repeating-linear-gradient(
      0deg,
      rgba(83, 105, 89, 0.08) 0,
      rgba(83, 105, 89, 0.08) 1px,
      transparent 1px,
      transparent 24px
    ),
    repeating-linear-gradient(
      90deg,
      rgba(83, 105, 89, 0.08) 0,
      rgba(83, 105, 89, 0.08) 1px,
      transparent 1px,
      transparent 24px
    ),
    #e3e8dd;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.8),
    0 24px 60px rgba(37, 56, 44, 0.08);
  scrollbar-color: #b8c2b4 transparent;
  scrollbar-width: thin;
}

.paper-frame {
  width: 794px;
  margin: 0 auto;
  box-shadow:
    0 1px 0 rgba(255, 255, 255, 0.8),
    0 22px 45px rgba(35, 51, 41, 0.19),
    0 66px 90px rgba(35, 51, 41, 0.08);
}

.report-paper {
  width: 794px;
  background: #fffdf8;
}

.export-overlay {
  position: absolute;
  inset: 0;
  z-index: 3;
  display: grid;
  padding: 24px;
  place-items: center;
  background: rgba(226, 232, 220, 0.76);
  backdrop-filter: blur(3px);
}

.overlay-card {
  width: min(300px, 100%);
  padding: 26px 25px 22px;
  border: 1px solid rgba(33, 55, 44, 0.13);
  background: #fffdf8;
  box-shadow: 0 22px 50px rgba(35, 51, 41, 0.17);
  text-align: center;
}

.overlay-spinner {
  width: 30px;
  height: 30px;
  margin: 0 auto 14px;
  border: 1.5px solid #dfe2d6;
  border-top-color: #b55f42;
  border-radius: 50%;
  animation: spin 0.85s linear infinite;
}

.overlay-label {
  margin: 0;
  color: #263e30;
  font-family: var(--serif);
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.overlay-stage {
  margin: 5px 0 0;
  color: #7c887e;
  font-size: 9px;
}

.overlay-progress {
  height: 3px;
  margin-top: 15px;
  overflow: hidden;
  background: #e7e8de;
}

.overlay-progress span {
  display: block;
  height: 100%;
  background: #b55f42;
  transition: width 0.25s ease;
}

.overlay-percent {
  margin: 5px 0 0;
  color: #a2a69c;
  font-family: var(--mono);
  font-size: 7px;
  text-align: right;
}

.preview-footnote {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 12px 4px 0;
  color: #879287;
  font-size: 8.5px;
  line-height: 1.6;
}

.preview-footnote span {
  width: 18px;
  height: 1px;
  flex: 0 0 auto;
  background: #b7beb2;
}

.overlay-fade-enter-active,
.overlay-fade-leave-active {
  transition: opacity 0.2s ease;
}

.overlay-fade-enter-from,
.overlay-fade-leave-to {
  opacity: 0;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 1240px) {
  .studio-main {
    grid-template-columns: 318px minmax(0, 1fr);
    gap: 28px;
  }

  .preview-stage {
    padding: 24px;
  }
}

@media (max-width: 1080px) {
  .studio-shell {
    padding: 0 24px 42px;
  }

  .studio-main {
    grid-template-columns: 1fr;
    gap: 32px;
  }

  .control-column {
    position: static;
    display: grid;
    grid-template-columns: minmax(0, 1fr) 360px;
    gap: 24px;
    align-items: start;
  }

  .control-intro {
    grid-column: 1;
    margin-bottom: 0;
    padding-top: 8px;
  }

  .control-card {
    grid-column: 2;
    grid-row: 1 / span 2;
  }

  .process-card {
    grid-column: 1;
    margin-top: 0;
  }

  .last-export {
    grid-column: 1;
  }
}

@media (max-width: 900px) {
  .control-column {
    display: block;
  }

  .control-card {
    margin-top: 20px;
  }

  .process-card {
    margin-top: 16px;
  }

  .preview-toolbar {
    flex-wrap: wrap;
  }
}

@media (max-width: 760px) {
  .studio-shell {
    padding: 0 14px 30px;
  }

  .studio-header {
    min-height: 72px;
  }

  .studio-header-meta {
    display: none;
  }

  .studio-main {
    padding-top: 24px;
  }

  .control-column {
    display: block;
  }

  .control-card {
    margin-top: 20px;
  }

  .process-card {
    margin-top: 16px;
  }

  .control-intro h1 {
    font-size: 31px;
  }

  .preview-toolbar {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
  }

  .preview-stage {
    padding: 16px;
    border-radius: 14px;
  }
}
</style>
