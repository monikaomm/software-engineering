# 学生成绩多维分析系统

一个面向高中（新高考 3+1+2 选科）的成绩管理与多维分析系统。
后端 FastAPI + SQLAlchemy，前端 Vue 3 + ECharts，数据库默认 SQLite。

**下载下来双击 `run_gui.bat` 就能用**：只需要装 Python，不用装数据库。
系统里自带一份完整的示例数据（34 个班 / 1332 名学生 / 10 门科目 / 7992 条成绩）。

**带登录与后台管理**：管理员可进「账号管理 / 操作日志」，
教师只能用教学功能；操作日志由后端自动记录，不用手写埋点。

---

## 一、运行环境

| 软件 | 版本要求 | 是否必须 |
|---|---|---|
| **Python** | 3.10 或更高 | ✅ 必须（安装时勾选 *Add Python to PATH*） |
| Node.js | 20.19+ 或 22.12+ | ❌ 不需要（只有开发前端时才要） |
| MySQL | 8.0+ | ❌ 不需要（默认用文件型数据库 SQLite） |

> 数据库默认是 SQLite，数据就是项目里的一个文件：
> `backend/data/student_score_system.db`。
> 它跟着项目一起下载，所以打开就有数据，也不用配账号密码。

## 二、怎么启动

### 方式 1：双击（推荐）

1. 下载 / 克隆本项目到本地；
2. 双击根目录的 **`run_gui.bat`**；
3. 脚本会自动：检查并修复 Python 环境 → 安装后端依赖 → 自检数据库 → 启动服务 → **打开浏览器**；
4. 浏览器里访问 <http://127.0.0.1:8000> 即可（页面和接口都在这个端口）。

首次运行会自动创建 Python 虚拟环境并联网安装依赖，需要等 1～2 分钟；
之后再启动只要几秒。

> **国内网络不用梯子**：脚本装依赖时会自动走国内镜像
> （依次尝试 **清华 → 阿里云 → 官方源**），不需要自己配代理。

### 方式 2：命令行

```bat
cd backend
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe init_db.py
venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

（`-i` 后面是清华镜像。不加也能装，但国内直连 pypi.org 经常超时。
其它镜像：`https://mirrors.aliyun.com/pypi/simple/`、
`https://mirrors.cloud.tencent.com/pypi/simple`、
`https://mirrors.huaweicloud.com/repository/pypi/simple`。）

然后浏览器打开 <http://127.0.0.1:8000>；接口文档在 <http://127.0.0.1:8000/docs>。

### 停止

关闭标题为「成绩系统-后端」的窗口即可。

## 三、登录账号

第一次启动时 `init_db.py` 会自动建两个账号（表里已有账号就不会覆盖）：

| 账号 | 密码 | 角色 | 能做什么 |
|---|---|---|---|
| `admin` | `admin123` | 管理员 | 全部教学功能 + 账号管理 + 操作日志 |
| `teacher` | `teacher123` | 教师 | 教学功能（学生/班级/科目/成绩/分析/预警/个人看板） |

- 登录页有**验证码**（服务端出的四则运算题，答案不在前端代码里），点图片可以换一张。
- 登录后右上角是账号菜单，可以在里面**修改密码**或**退出登录**。
- 管理员在「账号管理」里可以新增账号、重置密码（默认重置成 `123456`）、停用或删除账号。
- 令牌默认 12 小时有效。想改签名密钥或有效期，在 `backend/.env` 里设
  `AUTH_SECRET` 与 `AUTH_TOKEN_TTL`（秒）；不设就用内置的开发用串。

## 四、功能

- **基础档案**：学生的增删改查（可按班级筛选、按姓名/学号搜索、分页）；
  班级维护；科目维护（名称与满分可改，支持新增课程）。
- **成绩录入**：单条增删改；一屏批量录入一个班；**CSV 批量导入 / 导出**。
- **筛选**：按班级、科目、分数区间（也支持按总分查询）。
- **数据分析**：班级平均总分、各科平均分，以及按学科分列的
  **6 张成绩分布雷达图**（每张图显示该科各分数段的人数）。
- **成绩排名**：**总分榜** / 单科榜，可按班级、科目、分数区间筛选，并列同名次，可导出 CSV。
- **个人成绩看板**：总分、平均分、最高/最低分、班级排名，
  以及一张 **6 轴雷达图**（主三科在上三点、副三科在下三点；
  黑线是本人成绩，浅红虚线是全校平均，浅蓝虚线是本班平均）。
- **异常分数预警**：低于满分 60% 记「不及格」、低于 50% 记「低分预警」，
  在成绩列表、批量录入、预警页和个人成绩页都有标记。
- **登录与权限**：验证码登录、令牌鉴权、路由守卫；
  未登录访问任何接口都会被拒绝（401），教师进后台会被告知没权限（403）。
- **后台管理**（仅管理员）：账号列表支持关键字 / 角色 / 状态筛选与分页，
  可新增、修改、重置密码、停用、删除；不允许删掉自己，也不允许把最后一个管理员降级。
- **操作日志**：中间件自动记录**每一次写操作**（新增 / 修改 / 删除 / 登录 / 退出），
  含操作人、模块、对象、来源 IP、耗时、成功与否；支持按模块 / 动作 / 结果 /
  日期筛选、点行展开详情、导出 CSV、清理历史日志。
- **导出 PDF**：个人成绩页右上角「导出 PDF」，
  html2canvas 渲染 + jsPDF 按 A4 智能分页（避免把表格行切开），中文不依赖 PDF 字体。
- **使用方法** 页面：系统内置了完整的操作说明。

## 五、数据说明

- 数据文件：`backend/data/student_score_system.db`（SQLite，约 1.5 MB）。
- 自带示例数据：10 门科目（语数外 150 分，其余 100 分）、
  34 个班级（含物化生实验班/普通班、历政地实验班、物化技创新班、华武班/华文班等）、
  1332 名学生、7992 条成绩、1658 条预警。
- 想重新生成一套示例数据（**会清空现有数据**）：

  ```bat
  venv\Scripts\python.exe ..\scripts\seed_gaosan.py --dry-run   :: 只看方案
  venv\Scripts\python.exe ..\scripts\seed_gaosan.py --yes       :: 确认重建（会自动备份）
  ```

- 想改用 MySQL：把 `backend/.env` 里的 `DB_ENGINE` 改成 `mysql`，
  填好下面的连接信息，再执行 `venv\Scripts\python.exe init_db.py`（库和表会自动创建）。

## 六、目录结构

```
student-score-system_final/
├── run_gui.bat                 一键启动（双击）
├── README.md
├── .gitignore
├── backend/                    后端（FastAPI）
│   ├── main.py                 入口：API 路由 + 托管前端页面
│   ├── database.py             数据库连接（默认 SQLite，可切 MySQL）
│   ├── init_db.py              数据库自检：自动建库建表 + 建默认账号
│   ├── security.py             密码摘要（PBKDF2）+ 令牌签发/校验（HMAC）
│   ├── middleware.py           请求闸门：令牌鉴权 + 写操作记日志
│   ├── audit.py                操作日志的模块/动作归类与落库
│   ├── requirements.txt        后端依赖
│   ├── .env / .env.example     配置（.env 不提交）
│   ├── data/                   SQLite 数据文件（数据本体，随项目提交）
│   ├── models/                 ORM 模型：班级/学生/科目/成绩/预警/账号/日志
│   └── routes/                 接口：班级/学生/科目/成绩/统计/预警/登录/后台
├── frontend/                   前端（Vue 3 + ECharts + Pinia）
│   ├── dist/                   构建好的页面（后端直接托管，已提交）
│   └── src/
│       ├── views/              页面（含 views/admin/ 后台三个页面）
│       ├── components/         Pager、UserMenu（账号菜单/改密码/退出）
│       ├── stores/auth.js      登录状态（Pinia + localStorage）
│       ├── api.js              统一请求封装（自动带令牌、401 回登录页）
│       └── composables/        usePdfExport（A4 分页导出 PDF）
├── scripts/                    数据脚本
│   ├── seed_gaosan.py          生成示例数据
│   └── migrate_mysql_to_sqlite.py  MySQL → SQLite 迁移（一次性）
└── backup/                     数据快照（本机用，不提交）
```

## 七、开发模式（改前端代码时用）

```bat
run_gui.bat --dev
```

会用 Vite 起前端开发服务器（<http://localhost:5173>，支持热更新），
后端仍在 8000。这个模式**需要装 Node.js 20.19+ / 22.12+**。
改完前端要发布成静态页面时执行（npm 慢的话加国内镜像）：

```bat
cd frontend
npm install --registry=https://registry.npmmirror.com
npm run build
```

## 八、常见问题

| 现象 | 处理 |
|---|---|
| 提示「没找到 python 命令」 | 装 Python 3.10+，安装时勾选 *Add Python to PATH*，然后重开命令行 |
| 装依赖时报**超时 / 连接被重置 / No matching distribution** | 国内直连 pypi.org 不稳。启动器已自动按 **清华 → 阿里云 → 官方** 换源；手动装时加 `-i https://pypi.tuna.tsinghua.edu.cn/simple`。仍失败可换手机热点 |
| 报 `'xxx' 不是内部或外部命令`，且 xxx 是中文 | 老版本的批处理编码问题（cmd 解析 UTF-8 批处理会错行），已在最新版修复：`run_gui.bat` 改为 **GBK 编码 + 不调用 chcp**。请重新下载最新版本 |
| `run_gui.bat` 用 VSCode 打开显示乱码 | 正常现象：它是 GBK(ANSI) 编码，为的是在 cmd 里稳定运行；用记事本打开显示正常，不影响使用 |
| 提示「后端依赖安装失败」 | 先看上面的报错是不是网络；也可以换镜像重试，或直接删掉 `backend\venv` 再双击一次 |
| 打开页面提示「无法连接后端服务器」 | 后端窗口被关了；重新双击 `run_gui.bat` |
| 端口 8000 被占用 | `netstat -ano \| findstr :8000` 找到占用进程并结束它 |
| 页面没有数据 | 数据库文件丢了；执行 `scripts/seed_gaosan.py --yes` 重新生成 |
| 忘记密码 / 登不进去 | 用 `admin` 在「账号管理」里重置（重置为 `123456`）；管理员自己也忘了就停掉服务，删掉 `backend/data/student_score_system.db` 里的 `sys_user` 表数据（或直接重跑 `init_db.py` 建新账号），注意别删业务表 |
| 一直提示「登录状态已失效」 | 换了 `AUTH_SECRET`、或者令牌超过 12 小时；重新登录即可 |
| 合并别人代码后登录报 401 | 对方后端没有更新；把 `backend/` 一起更新，然后重跑一次 `init_db.py`（会补建 `sys_user` / `sys_operation_log` 两张表） |
| 提示缺 `frontend\dist\index.html` | 这份项目少了构建产物；装 Node 后 `cd frontend && npm install && npm run build`（npm 慢可加 `--registry=https://registry.npmmirror.com`） |

## 九、技术栈

- 后端：Python 3 / FastAPI / SQLAlchemy 2 / SQLite（或 MySQL + PyMySQL）
- 登录：PBKDF2-HMAC-SHA256 存密码、HMAC-SHA256 自签令牌（不引 JWT 库，少一个装不上的依赖）
- 前端：Vue 3（`<script setup>`）/ Vue Router / Pinia / ECharts 6 / Vite 8
- 导出：html2canvas + jsPDF（按需动态加载，不占首屏体积）
- 设计与实现要点：选科规则强校验（每生固定 6 科、同班同一组合、新组合需新建班级）、
  满分不同（150 / 100）时统一按「得分率」比较、列表分页避免大数据量卡顿、
  全局中间件统一鉴权与审计（业务路由不用逐个加依赖）。
