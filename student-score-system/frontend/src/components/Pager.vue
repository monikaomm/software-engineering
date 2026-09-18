<template>
  <div
    v-if="total > pageSize"
    class="pager"
  >
    <span class="pager-info">
      共 <b class="num">{{ total }}</b> 条 ·
      第 <b class="num">{{ page }}</b> / <b class="num">{{ pageCount }}</b> 页
    </span>

    <div class="pager-buttons">
      <button
        type="button"
        :disabled="page <= 1"
        @click="go(1)"
      >
        首页
      </button>

      <button
        type="button"
        :disabled="page <= 1"
        @click="go(page - 1)"
      >
        上一页
      </button>

      <button
        type="button"
        :disabled="page >= pageCount"
        @click="go(page + 1)"
      >
        下一页
      </button>

      <button
        type="button"
        :disabled="page >= pageCount"
        @click="go(pageCount)"
      >
        末页
      </button>
    </div>
  </div>
</template>


<script setup>
import { computed } from 'vue'

const props = defineProps({
  // 总条数（筛选后的）
  total: { type: Number, default: 0 },

  // 当前页，从 1 开始
  page: { type: Number, default: 1 },

  // 每页条数
  pageSize: { type: Number, default: 50 }
})

const emit = defineEmits(['update:page'])

const pageCount = computed(() =>
  Math.max(1, Math.ceil(props.total / props.pageSize))
)

function go(target) {

  const next = Math.min(
    Math.max(1, target),
    pageCount.value
  )

  if (next !== props.page) {
    emit('update:page', next)
  }

}
</script>


<style scoped>

.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;

  padding: 12px 22px;
  border-top: 1px solid var(--rule-soft);
}

.pager-info {
  color: var(--ink-45);
  font-size: 12.5px;
}

.pager-info b {
  color: var(--ink);
  font-weight: 500;
}

.pager-buttons {
  display: flex;
  gap: 6px;
}

.pager-buttons button {
  height: 28px;
  padding: 0 11px;
  font-size: 12.5px;
  color: var(--ink-70);
}

.pager-buttons button:disabled {
  color: var(--ink-25);
  cursor: not-allowed;
  background: var(--sheet);
  border-color: var(--rule-soft);
}

</style>
