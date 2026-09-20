# 第二次作业：后台用户管理页面

基于第一次作业（Vue 登录页）扩展的后台管理系统。
后台采用**嵌套路由 + 左右布局**，包含用户管理列表（Mock 接口、查询、分页、删除）和退出登录。

- 技术栈：Vue 3（`<script setup>`）+ Vue Router 4 + Vite + mockjs
- 登录页沿用第一次作业的页面，只加了「登录成功 → 存 token → 进后台」这一段逻辑

## 一、怎么运行

```bash
# 需要 Node.js 22.18 以上（或 24.12 以上）
npm install
npm run dev
```

然后浏览器打开终端里显示的地址（默认 <http://localhost:5173>）。

> 国内网络装依赖慢的话：`npm install --registry=https://registry.npmmirror.com`

**测试账号**：`super_admin` / `123456Ab.`（验证码按图片输入，不区分大小写）

## 二、功能与需求对照

| 需求 | 实现位置 |
|---|---|
| 嵌套路由：`/login`、`/admin`（重定向到 `/admin/user`）、`/admin/user` | `src/router/index.js` |
| 后台布局容器 Layout：左侧侧边栏 + 右侧内容区 | `src/layout/Layout.vue` |
| 侧边栏抽离成独立组件 | `src/components/Sidebar.vue` |
| 路由守卫：未登录访问后台 → 跳登录页 | `src/router/index.js` 的 `router.beforeEach` |
| 侧边菜单：用户管理、退出登录（清 token → 回登录页） | `src/components/Sidebar.vue` |
| Mock：`GET /api/user/list` | `src/mock/user.js` |
| 表格字段：序号、ID、用户名、手机号、邮箱、账号状态、创建时间、操作 | `src/views/UserList.vue` |
| 查询：输入用户名 → 点击查询 → 模糊筛选 | `src/views/UserList.vue` 的 `handleSearch` |
| 分页：每页 5 条、上一页/下一页、显示当前页/总页数 | `src/views/UserList.vue` 的 `goPrev` / `goNext` |
| 删除：确认框 → 删除 → 刷新列表 | `src/views/UserList.vue` 的 `handleDelete` |
| 请求方法（XHR 封装） | `src/api/request.js` |
| 接口定义 | `src/api/user.js` |

### 几个实现说明

- **为什么请求用 XMLHttpRequest 而不是 fetch**：mockjs 拦截的是 XHR，用 fetch 发的请求拦不到，
  所以沿用了第一次作业登录页的写法，封成 `src/api/request.js` 复用。
- **带参数的接口必须用正则注册**：mockjs 是拿整个 URL（含 `?page=1`）去匹配的，
  `Mock.mock('/api/user/list', ...)` 匹配不上带查询串的地址，所以写成了 `/\/api\/user\/list(\?.*)?$/`。
- **查询和分页都在 mock 里做**（前端只负责传参），更接近真实后端的分工。
- **删除**：需求只要求了列表接口，这里额外加了一个 `POST /api/user/delete`。
  删除只改内存里的 mock 数组 —— 页面内立即生效，**刷新浏览器后恢复初始 12 条**。
- **序号跨页连续**：序号是 `(当前页 - 1) × 每页条数 + 行号`，所以第 2 页从 6 开始。
- **删空当页会自动回退**：删掉某页最后一条后，若当前页码超出总页数，会自动退回最后一页。

## 三、目录结构

```
vue_Backend_assignment_02/
├── index.html
├── package.json
├── vite.config.js
├── jsconfig.json
├── public/
│   └── favicon.ico
└── src/
    ├── main.js                 入口：加载样式、挂载 mock、挂载路由
    ├── App.vue                 只放一个 <router-view />
    ├── api/
    │   ├── request.js          XHR + Promise 的通用请求方法
    │   └── user.js             用户列表 / 删除接口
    ├── mock/
    │   ├── index.js            统一挂载 mock
    │   ├── login.js            POST /api/login（来自作业一）
    │   └── user.js             GET /api/user/list、POST /api/user/delete
    ├── router/
    │   └── index.js            路由表 + 登录守卫
    ├── layout/
    │   └── Layout.vue          后台布局（左菜单 + 右内容）
    ├── components/
    │   └── Sidebar.vue         侧边栏（用户管理 / 退出登录）
    ├── views/
    │   ├── LoginPage.vue       登录页（来自作业一，仅改登录成功分支）
    │   └── UserList.vue        用户管理列表页
    └── assets/
        ├── base.css
        └── main.css
```

## 四、测试用例（老师给的 6 条）

| # | 测试内容 | 预期结果 |
|---|---|---|
| 1 | 不登录直接访问 `/admin/user` | 自动跳到 `/login`（地址栏带 `?redirect=/admin/user`） |
| 2 | 登录成功后 | 进入后台，看到左侧菜单和用户表格（12 条数据、每页 5 条） |
| 3 | 查询框输入用户名（如 `zhang`）点查询 | 列表只剩用户名包含该词的用户 |
| 4 | 点击下一页 | 显示第 2 页数据，序号从 6 开始，页码显示「第 2 / 3 页」 |
| 5 | 点某行【删除】→ 确认 | 该行消失，总条数减 1 |
| 6 | 点【退出登录】 | token 被清空，回到登录页；此时再访问 `/admin/user` 又会被拦回登录页 |

## 五、和第一次作业的关系

- 登录页 `views/LoginPage.vue` 从 `vue_LoginPage_assignment_01/src/components/LoginPage.vue` 原样复制，
  只改了脚本开头（引入路由）和登录成功分支（存 token + 跳转），验证码、表单校验、mock 请求都没动。
- 登录 mock 也原样搬到了 `src/mock/login.js`，账号与返回结构完全一致。
