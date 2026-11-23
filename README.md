# software-engineering

课程项目仓库，目前包含四次课程作业与一个期末项目：

| 目录 | 项目 | 技术栈 |
|---|---|---|
| [`vue_LoginPage_assignment_01/`](vue_LoginPage_assignment_01) | 第一次作业：Vue 登录页（验证码 + Mock 登录） | Vue 3 + Vite + mockjs |
| [`vue_Backend_assignment_02/`](vue_Backend_assignment_02) | 第二次作业：后台用户管理（嵌套路由 + Mock 列表 / 查询 / 分页 / 删除） | Vue 3 + Vue Router 4 + mockjs |
| [`vue_PDFExport_assignment_03/`](vue_PDFExport_assignment_03) | 第三次作业：Vue 页面内容导出 PDF（学业报告 + 智能分页 + A4） | Vue 3 + Vite + html2canvas + jsPDF |
| [`vue_OperationLog_assignment_04/`](vue_OperationLog_assignment_04) | 第四次作业：Vue 操作日志模块（Pinia + 自动埋点 + 筛选 / 分页） | Vue 3 + Pinia + Element Plus |
| [`student-score-system_final/`](student-score-system_final) | **学生成绩多维分析系统**（期末项目） | FastAPI + Vue 3 + ECharts（数据用 SQLite） |

---

## 学生成绩多维分析系统

面向高中新高考选科（3+1+2）的成绩管理与多维分析系统：
学生 / 班级 / 科目维护、成绩录入与 CSV 导入导出、按班级/科目/分数段筛选、
班级平均分与成绩分布雷达图、总分与单科排名、个人成绩看板、异常分数预警。

**自带一份完整示例数据**（34 个班 / 1332 名学生 / 10 门科目 / 7992 条成绩），
数据就是项目里的一个文件（SQLite），所以**不需要装 MySQL**。

**带登录与后台管理**：管理员可进「账号管理 / 操作日志」，教师只能用教学功能。
默认账号 `admin / admin123`（管理员）、`teacher / teacher123`（教师）。

### 怎么运行

只需要 **Python 3.10 或更高版本**（不需要 Node.js、不需要数据库）：

1. 把本仓库下载 / 克隆到本地；
2. 进入 `student-score-system_final/` 目录；
3. **双击 `run_gui.bat`**；
4. 脚本会自动准备 Python 环境、检查数据库、启动服务，并**自动打开浏览器**；
5. 页面地址：<http://127.0.0.1:8000>（接口文档在 `/docs`）。

首次运行需要联网安装依赖，大约 1～2 分钟；之后就很快了。

停止：关闭标题为「成绩系统-后端」的窗口。

### 更多说明

安装要求、功能清单、目录结构、开发模式、常见问题，都写在
[`student-score-system_final/README.md`](student-score-system_final/README.md) 里。
