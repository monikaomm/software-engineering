# 学生成绩多维分析系统

一个面向高中（新高考 3+1+2 选科）的成绩管理与多维分析系统。
后端 FastAPI + SQLAlchemy，前端 Vue 3 + ECharts，数据库默认 SQLite。

**下载下来双击 `run_gui.bat` 就能用**：只需要装 Python，不用装数据库。
系统里自带一份完整的示例数据（34 个班 / 1332 名学生 / 10 门科目 / 7992 条成绩）。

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

## 三、功能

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
- **使用方法** 页面：系统内置了完整的操作说明。

## 四、数据说明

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

## 五、目录结构

```
student-score-system_final/
├── run_gui.bat                 一键启动（双击）
├── README.md
├── .gitignore
├── backend/                    后端（FastAPI）
│   ├── main.py                 入口：API 路由 + 托管前端页面
│   ├── database.py             数据库连接（默认 SQLite，可切 MySQL）
│   ├── init_db.py              数据库自检：自动建库建表
│   ├── requirements.txt        后端依赖
│   ├── .env / .env.example     配置（.env 不提交）
│   ├── data/                   SQLite 数据文件（数据本体，随项目提交）
│   ├── models/                 ORM 模型：班级/学生/科目/成绩/预警
│   └── routes/                 接口：班级/学生/科目/成绩/统计/预警
├── frontend/                   前端（Vue 3 + ECharts）
│   ├── dist/                   构建好的页面（后端直接托管，已提交）
│   └── src/                    源码：views / components / router
├── scripts/                    数据脚本
│   ├── seed_gaosan.py          生成示例数据
│   └── migrate_mysql_to_sqlite.py  MySQL → SQLite 迁移（一次性）
└── backup/                     数据快照（本机用，不提交）
```

## 六、开发模式（改前端代码时用）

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

## 七、常见问题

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
| 提示缺 `frontend\dist\index.html` | 这份项目少了构建产物；装 Node 后 `cd frontend && npm install && npm run build`（npm 慢可加 `--registry=https://registry.npmmirror.com`） |

## 八、技术栈

- 后端：Python 3 / FastAPI / SQLAlchemy 2 / SQLite（或 MySQL + PyMySQL）
- 前端：Vue 3（`<script setup>`）/ Vue Router / ECharts 6 / Vite 8
- 设计与实现要点：选科规则强校验（每生固定 6 科、同班同一组合、新组合需新建班级）、
  满分不同（150 / 100）时统一按「得分率」比较、列表分页避免大数据量卡顿。
