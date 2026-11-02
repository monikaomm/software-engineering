# 第四次作业：Vue 操作日志模块

基于 Vue 3 的后台操作台账。系统包含独立的【操作日志】菜单页，并通过 Pinia 读取当前登录用户，在登录、新增用户、修改用户、删除用户成功后自动写入审计日志。日志只支持新增与查看，页面不提供任何编辑、删除入口。

- 技术栈：Vue 3（`<script setup>`）+ Vite + Element Plus
- 状态管理：Pinia
- 数据方案：纯前端 Mock 数组 + localStorage
- 默认地址：登录后进入 <http://localhost:5173/logs>
- 演示账号：`super_admin` / `123456Ab.`
- 初始数据：12 个用户、16 条示例日志（首次访问自动写入 localStorage）

> 演示数据中的姓名、账号、部门均为虚构数据。提交前可按需替换 `src/mock/seedData.js` 和 `src/services/authService.js`。

## 一、怎么运行

```bash
# 需要 Node.js 22.18 以上（或 24.12 以上）
npm install
npm run dev
```

然后浏览器打开终端里显示的地址（默认 <http://localhost:5173>）。

> 国内网络装依赖慢的话：`npm install --registry=https://registry.npmmirror.com`

**操作路径**：

1. 在登录页点击「一键填入」，使用演示账号登录；
2. 登录成功会自动产生一条「登录」日志，并进入【操作日志】；
3. 进入【用户管理】，新增、编辑或删除一个成员；
4. 回到【操作日志】，可以看到对应的新增 / 修改 / 删除记录；
5. 用操作人、类型、时间范围筛选，切换页码或每页条数，点「详情」查看完整字段。

生产构建：

```bash
npm run build
npm run preview
```

**重置演示数据**：在浏览器 DevTools 的 Console 执行：

```js
localStorage.removeItem('se04:auth')
localStorage.removeItem('se04:users')
localStorage.removeItem('se04:audit-logs')
location.reload()
```

刷新后会重新生成 12 个用户与 16 条示例日志。

## 二、功能与需求对照

| 需求 | 实现位置 / 说明 |
|---|---|
| 新增【操作日志】独立菜单页 | `src/views/AuditLog.vue`，路由 `/logs`；登录后默认进入该页 |
| 日志自动埋点、不可手动新增 | 日志页没有新增按钮；日志服务只暴露 `appendLog` / `queryLogs` |
| 埋点 1：登录成功 | `LoginView.vue` 的 `handleLogin`，`authStore.login()` 成功后调用 `recordLog(LOGIN)` |
| 埋点 2：新增用户成功 | `UserManagement.vue` 的 `submitForm`，`createUser()` 成功后调用 `recordLog(CREATE)` |
| 埋点 3：修改用户成功 | 同一处 `updateUser()` 成功后调用 `recordLog(UPDATE)` |
| 埋点 4：删除用户成功 | `UserManagement.vue` 的 `handleDelete`，`deleteUser()` 成功后调用 `recordLog(DELETE)` |
| 日志核心字段 | `operatorAccount`、`type`、`description`、`objectId`、`objectName`、`timestamp/createdAt`、`clientIp` |
| 操作人账号 | 由 `useAuditTrail` 从 Pinia `authStore.currentUser` 读取，页面不会手填操作人 |
| 客户端 IP | 固定 Mock 值 `10.24.8.16`，在登录态和日志服务中统一 |
| 筛选区域 | 操作人模糊输入、类型下拉、日期范围、查询与重置 |
| 表格列 | 操作人、操作类型、操作描述、操作对象、操作时间、IP 地址，另加序号与详情 |
| 类型颜色标签 | 登录蓝色、新增绿色、修改橙色、删除红色，见 `OperationTag.vue` |
| 分页 | 支持页码切换与每页 10 / 20 / 50 条切换，默认按操作时间倒序 |
| 详情弹窗（加分项） | 展示操作人、类型、描述、对象、时间、IP、来源、记录编号 |
| 日志不可编辑 / 删除 | 日志页没有任何修改、删除按钮；`auditLogService.js` 也没有 update / delete 方法 |
| loading | 查询时表格显示 `v-loading`，查询按钮同步 loading |
| 空状态 | 表格 `#empty` 插槽显示「没有匹配的操作记录」与恢复筛选入口 |
| Pinia 复用登录数据 | `stores/auth.js` 持久化用户与 token；布局、日志埋点都从该 store 读数据 |
| localStorage | `utils/storage.js` 统一封装；日志刷新后仍保留 |

### 几个实现说明

- **只在成功回调里埋点**：四个埋点都写在 `await` 业务接口成功之后；登录失败、表单校验失败、删除取消都不会产生日志。实测失败登录前后日志条数不变。
- **操作人不由页面传入**：`useAuditTrail` 内部读取 `useAuthStore().currentUser`，再把账号、姓名、客户端 IP 补齐。这样不会出现「页面伪造操作人」的问题。
- **日志只读是双重约束**：UI 上不渲染新增、编辑、删除按钮；服务层文件里也没有 `updateLog` / `deleteLog`，只有 `appendLog` 和 `queryLogs`。
- **时间范围包含起止当天**：`dateRangeToBounds` 把开始日期转成 `00:00:00`，结束日期转成 `23:59:59.999`，避免只查到开始当天 0 点或漏掉结束当天。
- **分页和排序在数据层完成**：`queryLogs` 先按 `timestamp` 倒序，再过滤、切片；页面只负责展示当前页，避免前端排序与分页状态互相打架。
- **修改日志尽量说清楚改了什么**：`collectChanges` 比较姓名、手机号、邮箱、部门、角色、状态，生成「修改用户「某某」的姓名、账号状态」这样的描述。
- **登录页和操作台账共用一套视觉语言**：墨绿、米白、陶土红、细边框与编辑设计式排版，没有使用花哨渐变或玻璃拟态。

## 三、目录结构

```text
vue_OperationLog_assignment_04/
├── index.html
├── package.json
├── vite.config.js
├── jsconfig.json
├── public/
│   └── favicon.ico
├── sample-output/
│   ├── preview-login.png
│   ├── preview-audit.png
│   ├── preview-detail.png
│   └── preview-users.png
└── src/
    ├── main.js                   入口：Pinia、Router、Element Plus
    ├── App.vue
    ├── assets/
    │   └── base.css              Element Plus 主题与全局样式
    ├── components/
    │   ├── OperationTag.vue      四色操作类型标签
    │   └── StatusTag.vue         启用 / 停用状态标签
    ├── composables/
    │   └── useAuditTrail.js      统一埋点入口（读取 Pinia）
    ├── constants/
    │   └── audit.js              类型、颜色、分页与固定 IP
    ├── layouts/
    │   └── AppLayout.vue         侧边栏、顶部栏、退出登录
    ├── mock/
    │   └── seedData.js           12 个用户 + 16 条示例日志
    ├── router/
    │   └── index.js              路由与登录守卫
    ├── services/
    │   ├── authService.js        Mock 登录
    │   ├── auditLogService.js    日志 append / query
    │   └── userService.js        用户 CRUD
    ├── stores/
    │   └── auth.js               Pinia 登录态
    ├── utils/
    │   ├── date.js               时间格式化与日期范围换算
    │   ├── delay.js              Mock 延迟
    │   └── storage.js            localStorage 封装
    └── views/
        ├── LoginView.vue         登录页
        ├── AuditLog.vue          操作日志页
        └── UserManagement.vue    用户管理页
```

## 四、测试用例

使用 Chrome Headless + Playwright 实测，当前构建 `npm run build` 通过，正常流程无 JS 报错。

| # | 测试内容 | 实测结果 |
|---|---|---|
| 1 | 未登录直接访问 `/logs` | 跳转 `/login?redirect=/logs` |
| 2 | 登录成功 | 进入 `/logs`，顶部出现一条「登录」日志，操作人为 `super_admin` |
| 3 | 新增成员 | 用户列表出现新成员；日志新增「新增用户「测试成员」」 |
| 4 | 编辑成员 | 成员姓名/状态更新；日志新增「修改用户「测试成员已修改」的姓名、账号状态」 |
| 5 | 删除成员 | 成员消失；日志新增「删除用户「测试成员已修改」」 |
| 6 | 日志页权限 | 页面没有新增、编辑、删除按钮；只有查询、重置、详情、关闭 |
| 7 | 操作人模糊筛选 | 输入 `zhou.ning`，5 条结果的操作账号全部为 `zhou.ning` |
| 8 | 类型筛选 | 选择「修改」后，结果标签全部为「修改」 |
| 9 | 时间范围 | 选择「近 7 天」，查询结果为 18 条，与本地数据计算一致；起止日期均包含当天 |
| 10 | 重置 | 操作人清空、类型恢复「全部」，记录数恢复 20 条 |
| 11 | 分页 | 共 20 条：第 2 页显示 10 条；切到 20 条/页后显示 20 条 |
| 12 | 详情弹窗 | 展示全部核心字段、记录编号、只读提示；没有编辑 / 删除入口 |
| 13 | 空状态 | 输入不存在的操作人后显示「没有匹配的操作记录」 |
| 14 | loading | 查询时出现表格 loading，查询按钮同步 loading |
| 15 | 刷新持久化 | 刷新页面仍保持登录，日志仍为 20 条 |
| 16 | 失败登录 | 输入错误密码，提示账号或密码错误，日志条数保持不变，不产生无效日志 |

## 五、和前三次作业的关系

- 与前三次作业一样使用 Vue 3 + Vite、`<script setup>` 和一致的目录 / README 结构。
- 第四次作业开始引入 **Pinia**；登录账号沿用第二次作业的 `super_admin / 123456Ab.`，用户目录的概念也来自第二次作业，但这次重新实现为 Pinia + localStorage 版本。
- 本次是独立页面，不依赖第三次作业的 PDF 导出功能。

## 六、界面预览

| 登录页 | 操作日志 |
|---|---|
| ![登录页](./sample-output/preview-login.png) | ![操作日志](./sample-output/preview-audit.png) |

| 日志详情 | 用户管理 |
|---|---|
| ![日志详情](./sample-output/preview-detail.png) | ![用户管理](./sample-output/preview-users.png) |

### 边界说明

- 项目是纯前端 Mock：`localStorage` 可以被开发者工具修改，因此「不可篡改」在演示层面指**页面与业务服务不提供修改 / 删除能力**。真实审计系统需要后端只追加（append-only）接口、权限校验与独立存储。
- 登录模块只提供一个演示账号，新增的用户用于维护成员目录，不会自动变成可登录账号。
- 时间统一按浏览器本地时区显示。
