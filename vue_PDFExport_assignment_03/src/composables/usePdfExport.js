import { ref } from 'vue'
import html2canvas from 'html2canvas'
import { jsPDF } from 'jspdf'

/**
 * A4 纸张与页边距（mm）
 * 导出区域会等比缩放到 CONTENT_WIDTH_MM 的宽度内。
 */
const A4_WIDTH_MM = 210
const A4_HEIGHT_MM = 297
const PAGE_MARGIN_MM = 10
const CONTENT_WIDTH_MM = A4_WIDTH_MM - PAGE_MARGIN_MM * 2
const CONTENT_HEIGHT_MM = A4_HEIGHT_MM - PAGE_MARGIN_MM * 2

/** 2 倍渲染，保证 PDF 中文字和表格线清晰。 */
const RENDER_SCALE = 2
const CAPTURE_BACKGROUND = '#fffdf8'

/**
 * 纯函数：根据安全断点和每页高度规划分页。
 * 规则：优先取「不超过本页底部」的最后一个安全断点，避免把文字/表格行切开。
 */
export function planPageBreaks({ totalHeight, pageHeight, safeBreaks, minFill = 0.34 }) {
  const points = [...new Set(safeBreaks)]
    .map((point) => Math.round(point))
    .filter((point) => point > 0 && point < totalHeight)
    .sort((a, b) => a - b)

  const pages = []
  let start = 0
  let guard = 0

  while (start < totalHeight - 1 && guard < 200) {
    const idealEnd = Math.min(start + pageHeight, totalHeight)

    if (idealEnd >= totalHeight - 1) {
      pages.push({ start, end: totalHeight })
      break
    }

    const candidates = points.filter((point) => point > start + 1 && point <= idealEnd)
    const preferred = candidates.filter((point) => point >= start + pageHeight * minFill)
    const pool = preferred.length ? preferred : candidates
    let end = pool.length ? pool[pool.length - 1] : idealEnd

    // 极端情况下，避免生成只有几像素高的“纸片页”。
    if (end <= start + 48) end = idealEnd
    end = Math.round(Math.min(end, totalHeight))

    pages.push({ start, end })
    start = end
    guard += 1
  }

  return pages
}

/**
 * 读取所有 PDF 块级元素的边界，换算到 canvas 像素坐标。
 * data-pdf-atomic: 内部不允许分页（表格、卡片组等）。
 * data-pdf-block: 普通块，只允许在边界处分页。
 */
export function collectSafeBreaks(element, canvas) {
  const rootRect = element.getBoundingClientRect()
  const cssHeight = element.scrollHeight || rootRect.height
  const ratioY = canvas.height / cssHeight
  const points = new Set([0, canvas.height])
  const nodes = element.querySelectorAll('[data-pdf-block], [data-pdf-atomic]')

  nodes.forEach((node) => {
    const atomicParent = node.closest('[data-pdf-atomic]')
    if (atomicParent && atomicParent !== node) return

    const rect = node.getBoundingClientRect()
    const top = (rect.top - rootRect.top) * ratioY
    const bottom = (rect.bottom - rootRect.top) * ratioY

    ;[top, bottom].forEach((value) => {
      if (value > 1 && value < canvas.height - 1) points.add(Math.round(value))
    })
  })

  return [...points].sort((a, b) => a - b)
}

function waitForImages(element) {
  const images = [...element.querySelectorAll('img')]
  return Promise.all(
    images.map((image) => {
      if (image.complete && image.naturalWidth > 0) return Promise.resolve()
      if (image.complete && image.naturalWidth === 0) {
        return Promise.reject(new Error('报告中的本地图片加载失败'))
      }

      return new Promise((resolve, reject) => {
        image.addEventListener('load', resolve, { once: true })
        image.addEventListener('error', () => reject(new Error('报告中的本地图片加载失败')), {
          once: true,
        })
      })
    }),
  )
}

function nextFrame() {
  return new Promise((resolve) => {
    requestAnimationFrame(() => requestAnimationFrame(resolve))
  })
}

function createPageCanvas(sourceCanvas, start, end) {
  const width = sourceCanvas.width
  const height = Math.max(1, Math.round(end - start))
  const pageCanvas = document.createElement('canvas')
  pageCanvas.width = width
  pageCanvas.height = height

  const context = pageCanvas.getContext('2d')
  context.fillStyle = CAPTURE_BACKGROUND
  context.fillRect(0, 0, width, height)
  context.drawImage(
    sourceCanvas,
    0,
    Math.round(start),
    width,
    height,
    0,
    0,
    width,
    height,
  )

  return pageCanvas
}

/**
 * 使用 html2canvas 将 DOM 渲染成一张长图，再按安全断点裁切、分页写入 jsPDF。
 * 中文由浏览器直接光栅化进图片，因此不依赖 PDF 内置字体，也不会乱码。
 */
export function usePdfExport() {
  const isExporting = ref(false)
  const progress = ref(0)
  const stage = ref('')
  const lastResult = ref(null)

  async function exportPdf(element, fileName, options = {}) {
    if (isExporting.value) return null
    if (!element) throw new Error('没有找到 PDF 导出区域')

    const reportProgress = (value, label) => {
      progress.value = value
      stage.value = label
      options.onProgress?.({ percent: value, label })
    }

    isExporting.value = true
    progress.value = 0
    stage.value = '正在准备页面'
    lastResult.value = null

    try {
      reportProgress(8, '正在准备页面')
      await document.fonts?.ready
      await waitForImages(element)
      await nextFrame()

      if (!element.scrollWidth || !element.scrollHeight) {
        throw new Error('导出区域尺寸异常，请刷新页面后重试')
      }

      reportProgress(22, '正在高清渲染页面')
      const canvas = await html2canvas(element, {
        scale: RENDER_SCALE,
        useCORS: true,
        allowTaint: false,
        backgroundColor: CAPTURE_BACKGROUND,
        logging: false,
        imageTimeout: 15000,
        width: element.scrollWidth,
        height: element.scrollHeight,
        windowWidth: Math.max(document.documentElement.clientWidth, element.scrollWidth + 40),
        windowHeight: Math.max(document.documentElement.clientHeight, element.scrollHeight + 120),
        onclone: (_clonedDocument, clonedElement) => {
          clonedElement.classList.add('is-pdf-capture')
          clonedElement.querySelectorAll('[data-html2canvas-ignore]').forEach((node) => {
            node.remove()
          })
        },
      })

      if (!canvas.width || !canvas.height) {
        throw new Error('页面渲染结果为空，请稍后重试')
      }

      reportProgress(62, '正在智能分页')
      const sourcePageHeight = (canvas.width * CONTENT_HEIGHT_MM) / CONTENT_WIDTH_MM
      const safeBreaks = collectSafeBreaks(element, canvas)
      const pages = planPageBreaks({
        totalHeight: canvas.height,
        pageHeight: sourcePageHeight,
        safeBreaks,
      })

      if (!pages.length) throw new Error('未能计算出有效的分页结果')

      reportProgress(78, '正在写入 PDF')
      const pdf = new jsPDF({
        orientation: 'portrait',
        unit: 'mm',
        format: 'a4',
        compress: true,
      })

      pages.forEach((page, index) => {
        if (index > 0) pdf.addPage('a4', 'portrait')

        // 让页边距与报告底色一致，避免最后不足一页时出现突兀的白边。
        pdf.setFillColor(255, 253, 248)
        pdf.rect(0, 0, A4_WIDTH_MM, A4_HEIGHT_MM, 'F')

        const pageCanvas = createPageCanvas(canvas, page.start, page.end)
        const imageHeightMm = (pageCanvas.height / canvas.width) * CONTENT_WIDTH_MM
        const imageWidthMm = CONTENT_WIDTH_MM

        pdf.addImage(
          pageCanvas.toDataURL('image/jpeg', 0.96),
          'JPEG',
          PAGE_MARGIN_MM,
          PAGE_MARGIN_MM,
          imageWidthMm,
          imageHeightMm,
          undefined,
          'FAST',
        )
      })

      // 页码写在 PDF 页边距里，不挤占报告正文。
      const totalPages = pages.length
      for (let index = 1; index <= totalPages; index += 1) {
        pdf.setPage(index)
        pdf.setFont('helvetica', 'normal')
        pdf.setFontSize(7)
        pdf.setTextColor(150, 154, 147)
        pdf.text(
          `${String(index).padStart(2, '0')} / ${String(totalPages).padStart(2, '0')}`,
          A4_WIDTH_MM - PAGE_MARGIN_MM,
          A4_HEIGHT_MM - 4.5,
          { align: 'right' },
        )
      }

      reportProgress(94, '正在生成下载文件')
      pdf.save(fileName)

      reportProgress(100, '导出完成')
      lastResult.value = { pageCount: totalPages, fileName }
      return { pageCount: totalPages, fileName }
    } finally {
      isExporting.value = false
      setTimeout(() => {
        if (!isExporting.value) {
          progress.value = 0
          stage.value = ''
        }
      }, 700)
    }
  }

  return {
    isExporting,
    progress,
    stage,
    lastResult,
    exportPdf,
  }
}
