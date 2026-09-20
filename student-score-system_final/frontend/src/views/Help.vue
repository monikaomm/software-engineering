<template>
  <div class="page">

    <div class="page-title">
      <div>
        <h2>使用方法</h2>
        <p>三条硬规则、推荐的上手顺序，以及每个页面在做什么。</p>
      </div>
    </div>


    <!-- =========================
         三条硬规则
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>三条规则</h3>
        <span>系统会按这三条拦住不合规的录入</span>
      </div>

      <div class="sheet-body">

        <ol class="rule-list">
          <li>
            <b>每个学生固定 6 科</b>
            <p>
              语文、数学、外语 3 门必选；物理、历史 2 选 1；
              化学、生物、政治、地理、新增课程等等 n 选 2。
              已经录满 6 科的学生，系统不会再让他多一科。因为超过6科排名、均分等等会不公平。
            </p>
          </li>

          <li>
            <b>同一个班必须是同一套选科组合</b>
            <p>
              不能只有个别学生多一科或少一科。
              要开新的选科组合，请到「班级管理」<b>新建一个班级</b>；
              选的人太少就不建议单独开班。
            </p>
          </li>

          <li>
            <b>满分不同</b>
            <p>
              语文、数学、外语满分 <span class="num">150</span>，
              其余 n 科满分 <span class="num">100</span>。
              满分在「科目管理」里可以改，改完校验、图表、预警会一起跟着变。
            </p>
          </li>
        </ol>

      </div>
    </section>


    <!-- =========================
         上手顺序
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>上手顺序</h3>
        <span>从零开始建一个班，按这个顺序走</span>
      </div>

      <div class="sheet-body">

        <ol class="step-list">
          <li>
            <span class="step-no num">1</span>
            <div>
              <b>科目管理</b> —— 确认各门科目的名称和满分；
              要新增课程（比如技术）也是在这里加。
            </div>
          </li>
          <li>
            <span class="step-no num">2</span>
            <div>
              <b>班级管理</b> —— 一个选科组合对应一个班，
              例如「高三1班」= 物理+化学+生物。班级名和班主任自己填。
            </div>
          </li>
          <li>
            <span class="step-no num">3</span>
            <div>
              <b>学生管理</b> —— 把学生加进对应的班级。
              学号不能重复，班级决定了这个学生的选科组合。
            </div>
          </li>
          <li>
            <span class="step-no num">4</span>
            <div>
              <b>批量录入</b> —— 选班级，一屏把这个班所有学生的成绩填完。
              学生没选的科目会显示「未选此科」，不用管它。
            </div>
          </li>
          <li>
            <span class="step-no num">5</span>
            <div>
              <b>成绩预警</b> —— 点右上角「重新生成预警」，
              系统会按满分百分比重新算一遍低分/不及格名单。
            </div>
          </li>
          <li>
            <span class="step-no num">6</span>
            <div>
              <b>数据分析 / 个人成绩 / 成绩排名</b> —— 看结果。
            </div>
          </li>
        </ol>

      </div>
    </section>


    <!-- =========================
         页面一览
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>页面一览</h3>
      </div>

      <div class="table-scroll">
        <table class="help-table">

          <thead>
            <tr>
              <th class="col-page">页面</th>
              <th>用途</th>
            </tr>
          </thead>

          <tbody>
            <tr>
              <td class="cell-key">数据分析</td>
              <td>
                按班级看整体水平：班级平均总分（各科平均分之和）、各科平均分，
                以及底部按学科分列的 <b>6 张成绩分布雷达图</b>
                （每张图为该科各分数段的人数）。
              </td>
            </tr>

            <tr>
              <td class="cell-key">学生管理</td>
              <td>增删改学生，按班级筛选。学号唯一。</td>
            </tr>

            <tr>
              <td class="cell-key">班级管理</td>
              <td>
                增删改班级。不同选科组合要建不同的班；
                班级下还有学生时不能删。
              </td>
            </tr>

            <tr>
              <td class="cell-key">科目管理</td>
              <td>
                各门科目的名称与满分，新增课程也在这里添加。
                已经有成绩的科目不能删，需要先删掉该科的成绩。
              </td>
            </tr>

            <tr>
              <td class="cell-key">成绩管理</td>
              <td>
                单条增删改成绩，可按班级 / 科目 / 分数区间筛选；
                低于满分 60% 标成「不及格」、低于 50% 标成「低分预警」。
                勾选后能批量修改 / 批量删除，支持分页与 <b>导出 CSV</b>。
                添加表单会显示这名学生已经选了哪几科，并拦住不合规的科目。
              </td>
            </tr>

            <tr>
              <td class="cell-key">成绩排名</td>
              <td>
                默认是 <b>总分榜</b>（各科成绩之和），选中某一科就切成单科榜。
                可按班级、科目、分数区间筛选（总分榜筛总分），
                名次并列时同名次，支持分页与 <b>导出 CSV</b>。
              </td>
            </tr>

            <tr>
              <td class="cell-key">批量录入</td>
              <td>
                一屏填完一个班。留空表示暂不录入；
                未选的科目显示「未选此科」，不提供输入框。
                支持<b>下载导入模板</b>和<b>导入 CSV</b>（导入只填表，
                核对后点「保存全部成绩」才写库）；异常分数会高亮。
              </td>
            </tr>

            <tr>
              <td class="cell-key">成绩预警</td>
              <td>
                低分与不及格名单，按「占满分百分比」判断，
                可按班级 / 科目筛选、按姓名 / 学号搜索，
                需要手动点「重新生成预警」。
              </td>
            </tr>

            <tr>
              <td class="cell-key">个人成绩</td>
              <td>
                一名学生的总分、平均分、最高 / 最低分、班级排名与成绩明细，
                以及一张 <b>6 轴雷达图</b>：
                主三科在上方三个顶点、副三科在下方三个顶点；
                黑线是本人成绩，浅红虚线是全校平均，浅蓝虚线是本班平均。
              </td>
            </tr>
          </tbody>

        </table>
      </div>
    </section>


    <!-- =========================
         统计口径
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>统计口径</h3>
        <span>数字是怎么算出来的</span>
      </div>

      <div class="sheet-body">

        <dl class="glossary">
          <div>
            <dt>得分率</dt>
            <dd>
              成绩 ÷ 该科满分。跨科目比较（各科平均分、最强/最弱科目、
              排名位置条）都用它，否则 150 分制会天然压倒 100 分制。
            </dd>
          </div>

          <div>
            <dt>全校平均（雷达图里的浅红虚线）</dt>
            <dd>
              语文、数学、外语按全体学生算；
              副科只统计<b>选了这门课</b>的学生 ——
              没选的人在成绩表里没有记录，天然不计入。
            </dd>
          </div>

          <div>
            <dt>本班平均（雷达图里的浅蓝虚线）</dt>
            <dd>本班选了这门课的学生平均分。</dd>
          </div>

          <div>
            <dt>分数段</dt>
            <dd>
              按占满分的百分比划分，所以 100 分制的物理是
              <span class="num">60分以下 / 60-69 / 70-79 / 80-89 / 90-100</span>，
              150 分制的语文是
              <span class="num">90分以下 / 90-104 / 105-119 / 120-134 / 135-150</span>。
            </dd>
          </div>

          <div>
            <dt>预警阈值</dt>
            <dd>
              低于满分的 <span class="num">50%</span> 记为「低分预警」，
              低于 <span class="num">60%</span> 记为「不及格预警」。
            </dd>
          </div>
        </dl>

      </div>
    </section>


    <!-- =========================
         常见提示
         ========================= -->

    <section class="sheet">
      <div class="sheet-bar">
        <h3>遇到这些提示是什么意思</h3>
      </div>

      <div class="sheet-body">

        <dl class="glossary">
          <div>
            <dt>「不能给 XX 增加《某科》……」</dt>
            <dd>
              该生已经录满 6 科，或者这一科不在本班的组合里。
              请确认是不是选错了学生；如果是新组合，先去新建班级。
            </dd>
          </div>

          <div>
            <dt>「成绩必须在 0 到 150 / 100 之间」</dt>
            <dd>
              超出该科满分的分数不被接受。满分可在「科目管理」调整。
            </dd>
          </div>

          <div>
            <dt>「该学生该科目成绩已经存在」</dt>
            <dd>
              同一学生同一科目只有一条成绩，要改请用「修改」。
            </dd>
          </div>

          <div>
            <dt>某科没有出现在图表里</dt>
            <dd>
              这门课还没有任何成绩，所以不参与班级统计；
              录了成绩就会自动出现。
            </dd>
          </div>

          <div>
            <dt>「无法连接后端服务器」</dt>
            <dd>
              后端没启动或正在重启。确认后端终端里
              <span class="num">uvicorn</span> 还在运行，稍等几秒再试。
            </dd>
          </div>
        </dl>

      </div>
    </section>


    <!-- =========================
         数据备份
         ========================= -->

    <div class="tip-card">

      <h3>数据备份与重建</h3>

      <p>
        项目根目录的 <span class="num">backup/</span> 存放清库前的数据快照。
      </p>

      <p>
        根目录 <span class="num">scripts/seed_gaosan.py</span>
        可以一键重建整套示例数据（34 个班 / 1332 名学生 / 10 门科目）。
        <b>它会先清空所有班级、学生、科目、成绩、预警</b>，
        执行前会自动备份到 <span class="num">backup/</span>。
      </p>

      <p>
        想先看它会生成什么，用
        <span class="num">--dry-run</span>；确定要重建再加
        <span class="num">--yes</span>。日常在页面上增删改数据不会触发它。
      </p>

    </div>

  </div>
</template>


<script setup>
// 纯说明页，没有数据请求
</script>


<style scoped>

/* =========================
   文字对齐
   ------------------------------------------------------------
   全局 style.css 的 #app 带了 text-align: center，
   说明页的正文如果不显式指定，就会一半居中、一半左对齐
   （表格和 tip-card 在别处被单独设成了左对齐）。
   这里统一：正文一律左对齐。
   ========================= */

.page {
  text-align: left;
}

/* 正文共用同一个行宽，右边缘才齐整 */
.rule-list p,
.step-list div,
.glossary dd {
  max-width: 74ch;
}


/* =========================
   规则 / 步骤
   ========================= */

.rule-list,
.step-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.rule-list li {
  padding: 16px 0;
}

.rule-list li + li,
.step-list li + li {
  border-top: 1px solid var(--rule-soft);
}

.rule-list li:first-child,
.step-list li:first-child {
  padding-top: 0;
}

.rule-list li:last-child,
.step-list li:last-child {
  padding-bottom: 0;
}

.rule-list b {
  font-size: 14px;
  color: var(--ink);
}

.rule-list p {
  margin: 6px 0 0;
  color: var(--ink-70);
}

.step-list li {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 0;
}

.step-no {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  margin-top: 1px;
  border: 1px solid var(--rule);
  border-radius: 50%;
  color: var(--ink-45);
  font-size: 12px;
}

.step-list b {
  color: var(--ink);
}

.step-list div {
  color: var(--ink-70);
}


/* =========================
   页面一览表
   ========================= */

.help-table td {
  white-space: normal;
  vertical-align: top;
  padding-top: 12px;
  padding-bottom: 12px;
  line-height: 1.65;
}

.help-table .col-page {
  width: 128px;
  white-space: nowrap;
}

/* 表格首列 / 末列与正文左右边缘对齐
   （表格直接用在整个 sheet 上，没有 sheet-body 的 22px 内边距） */
.help-table th:first-child,
.help-table td:first-child {
  padding-left: 22px;
}

.help-table th:last-child,
.help-table td:last-child {
  padding-right: 22px;
}


/* =========================
   术语表
   ========================= */

.glossary {
  margin: 0;
}

.glossary > div + div {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--rule-soft);
}

.glossary dt {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--ink);
}

.glossary dd {
  margin: 5px 0 0;
  color: var(--ink-70);
  line-height: 1.7;
}

.glossary b {
  color: var(--ink);
}

/* 底部说明卡：与「批量录入」页保持同一种虚线卡样式，
   并且留出内边距（否则文字会贴着边框） */
.tip-card {
  padding: 20px 24px;
  margin-bottom: 0;
  background: transparent;
  border-style: dashed;
}

.tip-card h3 {
  margin: 0 0 10px;
  font-size: 13.5px;
  font-weight: 600;
}

.tip-card p {
  margin: 0;
  padding: 5px 0;
  max-width: 74ch;
  color: var(--ink-45);
  font-size: 13px;
}

.tip-card b {
  color: var(--ink);
}

</style>
