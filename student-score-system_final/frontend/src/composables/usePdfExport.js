import { ref } from 'vue'

/**
 * 导出 PDF（第三次作业的内容，接进期末项目的个人成绩单）。
 *
 * 做法：html2canvas 把 DOM 渲染成一张长图，再按安全断点切成 A4 页
 * 塞进 jsPDF。中文由浏览器光栅化，不依赖 PDF 内置字体，所以不会乱码。
 */

const A4_WIDTH_MM = 210
const A4_HEIGHT_MM = 297
const PAGE_MARGIN_MM = 10
const CONTENT_WIDTH_MM = A4_WIDTH_MM - PAGE_MARGIN_MM * 2
const CONTENT_HEIGHT_MM = A4_HEIGHT_MM - PAGE_MARGIN_MM * 2

/** 2 倍渲染，文字和表格线在 PDF 里才清晰 */
const RENDER_SCALE = 2

/** 与系统纸张色一致，导出的白边不突兀 */
const CAPTURE_BACKGROUND = '#fdfdfc'


/**
 * 按安全断点规划分页：优先在「块与块之间」切开，
 * 避免把一行表格或一段文字劈成两半。
 */
export function planPageBreaks({ totalHeight, pageHeight, safeBreaks, minFill = 0.34 }) {

  const points = [...new Set(safeBreaks)]
    .map(point => Math.round(point))
    .filter(point => point > 0 && point < totalHeight)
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

    const candidates = points.filter(point => point > start + 1 && point <= idealEnd)
    const preferred = candidates.filter(point => point >= start + pageHeight * minFill)
    const pool = preferred.length ? preferred : candidates

    let end = pool.length ? pool[pool.length - 1] : idealEnd

    if (end <= start + 48) end = idealEnd

    end = Math.round(Math.min(end, totalHeight))

    pages.push({ start, end })

    start = end
    guard += 1

  }

  return pages
}


/**
 * 收集所有 data-pdf-block 元素的上下边界，换算成 canvas 像素坐标。
 */
export function collectSafeBreaks(element, canvas) {

  const rootRect = element.getBoundingClientRect()
  const cssHeight = element.scrollHeight || rootRect.height
  const ratioY = canvas.height / cssHeight

  const points = new Set([0, canvas.height])

  element.querySelectorAll('[data-pdf-block], [data-pdf-atomic]').forEach(node => {

    const atomicParent = node.closest('[data-pdf-atomic]')

    if (atomicParent && atomicParent !== node) return

    const rect = node.getBoundingClientRect()

    const top = (rect.top - rootRect.top) * ratioY
    const bottom = (rect.bottom - rootRect.top) * ratioY

    ;[top, bottom].forEach(value => {
      if (value > 1 && value < canvas.height - 1) points.add(Math.round(value))
    })

  })

  return [...points].sort((a, b) => a - b)
}


function nextFrame() {
  return new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))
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
    height
  )

  return pageCanvas
}


export function usePdfExport() {

  const isExporting = ref(false)
  const stage = ref('')

  async function exportPdf(element, fileName) {

    if (isExporting.value) return null
    if (!element) throw new Error('没有找到要导出的区域')

    isExporting.value = true
    stage.value = '正在准备页面'

    try {

      await document.fonts?.ready
      await nextFrame()

      // html2canvas + jsPDF 加起来近 1MB，点「导出」时才按需加载，
      // 别人只是看成绩就不用为这两个库付首屏体积。
      const [{ default: html2canvas }, { jsPDF }] = await Promise.all([
        import('html2canvas'),
        import('jspdf')
      ])

      stage.value = '正在渲染'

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
        // 图表是 canvas 画的，高度要够，不然会被裁掉
        windowHeight: Math.max(document.documentElement.clientHeight, element.scrollHeight + 120),
        onclone: (_clonedDocument, clonedElement) => {
          clonedElement.querySelectorAll('[data-html2canvas-ignore]').forEach(node => {
            node.remove()
          })
        }
      })

      if (!canvas.width || !canvas.height) {
        throw new Error('页面渲染结果为空，请刷新后重试')
      }

      stage.value = '正在分页'

      const sourcePageHeight = (canvas.width * CONTENT_HEIGHT_MM) / CONTENT_WIDTH_MM

      const pages = planPageBreaks({
        totalHeight: canvas.height,
        pageHeight: sourcePageHeight,
        safeBreaks: collectSafeBreaks(element, canvas)
      })

      if (!pages.length) throw new Error('没能算出有效的分页')

      stage.value = '正在写 PDF'

      const pdf = new jsPDF({
        orientation: 'portrait',
        unit: 'mm',
        format: 'a4',
        compress: true
      })

      pages.forEach((page, index) => {

        if (index > 0) pdf.addPage('a4', 'portrait')

        pdf.setFillColor(253, 253, 252)
        pdf.rect(0, 0, A4_WIDTH_MM, A4_HEIGHT_MM, 'F')

        const pageCanvas = createPageCanvas(canvas, page.start, page.end)

        const imageHeightMm = (pageCanvas.height / canvas.width) * CONTENT_WIDTH_MM

        pdf.addImage(
          pageCanvas.toDataURL('image/jpeg', 0.96),
          'JPEG',
          PAGE_MARGIN_MM,
          PAGE_MARGIN_MM,
          CONTENT_WIDTH_MM,
          imageHeightMm,
          undefined,
          'FAST'
        )

      })

      // 页码写在页边距里
      pages.forEach((_page, index) => {

        pdf.setPage(index + 1)

        pdf.setFont('helvetica', 'normal')
        pdf.setFontSize(7)
        pdf.setTextColor(150, 154, 147)

        pdf.text(
          `${String(index + 1).padStart(2, '0')} / ${String(pages.length).padStart(2, '0')}`,
          A4_WIDTH_MM - PAGE_MARGIN_MM,
          A4_HEIGHT_MM - 4.5,
          { align: 'right' }
        )

      })

      stage.value = '正在下载'

      pdf.save(fileName)

      return { pageCount: pages.length, fileName }

    } finally {

      isExporting.value = false
      stage.value = ''

    }

  }

  return { isExporting, stage, exportPdf }

}
