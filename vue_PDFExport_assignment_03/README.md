# 第三次作业：Vue 页面内容导出 PDF

基于 Vue 3 的学业成长报告页面。页面分为「PDF 导出区域」和「操作控制区域」：点击【导出 PDF】后，用 html2canvas 将报告渲染为长图，再按内容的安全边界分页写入 jsPDF，最终下载 A4 PDF。控制区不会出现在 PDF 中。

- 技术栈：Vue 3（`<script setup>`）+ Vite + html2canvas + jsPDF + Element Plus
- 技术方案：方案 B（html2canvas + jsPDF），未使用 html2pdf.js
- 导出尺寸：A4 纵向，210 × 297 mm，上下左右各留 10 mm 页边距
- 演示数据：林知夏 / 20240218，提交前可在 `ReportDocument.vue` 和 `App.vue` 中替换为自己的姓名、学号和文件名

## 一、怎么运行

```bash
# 需要 Node.js 22.18 以上（或 24.12 以上）
npm install
npm run dev
```

然后浏览器打开终端里显示的地址（默认 <http://localhost:5173>）。

> 国内网络装依赖慢的话：`npm install --registry=https://registry.npmmirror.com`

**操作步骤**：

1. 在左侧输入自定义文件名（默认 `林知夏-前端作业.pdf`）；
2. 纸张固定为 A4，点击【导出 PDF】；
3. 浏览器下载 PDF，页面提示「PDF 导出成功，已开始下载」。

生产构建：

```bash
npm run build
npm run preview
```

## 二、功能与需求对照

| 需求 | 实现位置 / 说明 |
|---|---|
| 明确标记的 PDF 导出区域 | `App.vue` 中的 `#pdf-export-area`，同时用 `ref="reportRef"` 指向该节点 |
| 【导出 PDF】主按钮 | 左侧控制区，点击后调用 `handleExport` |
| 文件名自定义输入框 | 默认 `林知夏-前端作业.pdf`；导出前自动补 `.pdf`、过滤 Windows 文件名非法字符 |
| 纸张尺寸 A4 | 控制区下拉框固定为 `A4 · 210 × 297 mm`，纵向 |
| 中文标题、段落、分割线 | `ReportDocument.vue`，包含封面标题、章节标题、说明段落、章节细线和页脚分割线 |
| 表格至少 3 行 | 成绩表共 7 门课程，另有合计行；带边框、表头底色和斑马纹 |
| 一张本地图片 | `src/assets/campus-report.png`，通过 `import` 引入，同源加载，不使用网络图片 |
| 控制区不导出 | 控制区与导出区域是兄弟节点，截图目标只包含报告本身；同时支持 `data-html2canvas-ignore` 主动排除区域内元素 |
| 自动分页且不截断内容 | `collectSafeBreaks` + `planPageBreaks`，在内容块的安全边界分页；成绩表整体作为原子块，不会切到某一行或某个单元格 |
| 样式基本保留 | 2× 高清渲染；等待字体和图片加载；颜色、边框、内边距、渐变条、表格样式均保留 |
| 导出成功提示 | `ElMessage.success('PDF 导出成功，已开始下载')` |
| 导出失败提示 | `try/catch` 捕获，`ElMessage.error('PDF 导出失败：…')`，控制台保留错误堆栈 |

### 几个实现说明

- **为什么选方案 B**：需要对分页位置做精确控制。直接使用 html2pdf.js 很难避免表格行被切断，因此先用 html2canvas 生成一张长图，再按 DOM 中的块级安全断点自己裁切。
- **智能分页**：在封面、指标卡组、整张成绩表、能力画像、项目、导师评语、页脚上添加 `data-pdf-atomic`。`collectSafeBreaks` 把这些元素的边界换算成 canvas 像素坐标，`planPageBreaks` 取「不超过当前页底部」的最后一个安全断点换页。成绩表是一个原子块，所以不会出现半行文字或半个单元格。
- **中文不乱码**：中文由浏览器用系统字体先绘制进 canvas，再作为图片写入 PDF，不依赖 PDF 内置中文字体，因此不会出现方框字。
- **控制区排除**：html2canvas 的截图目标是 `#pdf-export-area`，不是整个页面。左侧按钮、输入框、纸张下拉框、流程说明都在目标之外；`onclone` 里还保留了 `data-html2canvas-ignore` 的通用排除能力。
- **文件名处理**：输入 `测试 / 报告: 2026.pdf` 会导出为 `测试-报告-2026.pdf`；输入为空或只有 `.pdf` 时提示「请先填写 PDF 文件名」。
- **图片加载**：导出前检查本地 `<img>` 是否加载完成；如果图片失败会中断导出并给出失败提示，不会生成空白图片的 PDF。

## 三、目录结构

```text
vue_PDFExport_assignment_03/
├── index.html
├── package.json
├── vite.config.js
├── jsconfig.json
├── public/
│   └── favicon.ico
├── sample-output/
│   ├── 林知夏-前端作业.pdf      # 实际导出的示例 PDF（2 页 A4）
│   ├── preview-full.png         # 页面预览
│   ├── pdf-page-1.png           # PDF 第 1 页渲染图
│   └── pdf-page-2.png           # PDF 第 2 页渲染图
├── scripts/
│   └── make_illustration.py     # 生成本地校园插画素材
└── src/
    ├── main.js                  # 入口：只引入 ElMessage 样式
    ├── App.vue                  # 布局、控制区、文件名校验、成功/失败提示
    ├── assets/
    │   ├── base.css             # 全局字体、背景、ElMessage 主题
    │   └── campus-report.png    # 本地图片素材
    ├── components/
    │   └── ReportDocument.vue   # 导出区域：报告内容与样式
    └── composables/
        └── usePdfExport.js      # html2canvas + jsPDF + 智能分页
```

## 四、测试用例

| # | 测试内容 | 预期结果 / 实测结果 |
|---|---|---|
| 1 | 点击【导出 PDF】 | 下载 `林知夏-前端作业.pdf`，提示「PDF 导出成功，已开始下载」，共 2 页 A4 |
| 2 | 检查 PDF 内容 | 标题、中文段落、7 行成绩表、本地图片、分割线、导师评语均正常，无乱码 |
| 3 | 检查控制区 | PDF 中不出现按钮、文件名输入框、纸张下拉框、流程说明 |
| 4 | 自定义文件名 | 输入 `测试 / 报告: 2026.pdf`，实际下载 `测试-报告-2026.pdf` |
| 5 | 文件名留空 | 提示「请先填写 PDF 文件名」，不触发下载 |
| 6 | 页面滚动后导出 | 滚动到页面中部再导出，PDF 与顶部导出内容一致，无空白或移位 |
| 7 | 820px 窄屏导出 | 页面可横向滚动查看 A4 预览；导出的 PDF 仍完整为 2 页，未被容器裁切 |
| 8 | 图片加载失败 | 提示 `PDF 导出失败：报告中的本地图片加载失败`，不生成损坏的 PDF |
| 9 | 分页检查 | 第 1 页在成绩表之后结束，第 2 页从「能力画像」开始，没有截断表格行或文字 |

## 五、和前两次作业的关系

- 和前两次作业一样使用 Vue 3 + Vite，组件和脚本采用 `<script setup>`；目录、`package.json`、README 章节结构保持一致。
- 本作业是一个独立页面，没有复用登录页和后台用户管理的业务代码；只沿用了前两次作业的 Vue 3 项目组织方式。
- 新增依赖为 `html2canvas`、`jspdf` 和 `element-plus`（只使用 `ElMessage`）。

## 六、导出效果

| PDF 第 1 页 | PDF 第 2 页 |
|---|---|
| ![PDF 第 1 页](./sample-output/pdf-page-1.png) | ![PDF 第 2 页](./sample-output/pdf-page-2.png) |

- 示例 PDF：[林知夏-前端作业.pdf](./sample-output/林知夏-前端作业.pdf)
- 页面预览：[preview-full.png](./sample-output/preview-full.png)

> 说明：html2canvas 方案导出的是图片型 PDF，文字不可选中、不可全文检索；这是为了中文不乱码和样式高保真做的取舍。
