<script setup>
import { computed } from 'vue'

import { getOperationMeta } from '@/constants/audit'

const props = defineProps({
  type: {
    type: String,
    required: true,
  },
})

const meta = computed(() => getOperationMeta(props.type))
</script>

<template>
  <span
    class="operation-tag"
    :class="`operation-tag--${meta.tone}`"
    :aria-label="`操作类型：${meta.label}`"
  >
    <i aria-hidden="true"></i>
    <span>{{ meta.label }}</span>
  </span>
</template>

<style scoped>
.operation-tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 23px;
  padding: 0 8px;
  border: 1px solid transparent;
  border-radius: 1px;
  font-size: 11.5px;
  font-weight: 700;
  line-height: 1;
  letter-spacing: 0.03em;
  white-space: nowrap;
}

.operation-tag i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: currentColor;
}

.operation-tag--login {
  color: #3f6280;
  border-color: #c8d8e4;
  background: #eaf1f6;
}

.operation-tag--create {
  color: #476c4e;
  border-color: #c8d9c6;
  background: #ebf2e9;
}

.operation-tag--update {
  color: #8b5c28;
  border-color: #e5cfad;
  background: #f8eedf;
}

.operation-tag--delete {
  color: #8b4039;
  border-color: #e4c4bc;
  background: #f8eae6;
}

.operation-tag--default {
  color: #6c746b;
  border-color: #d9d2c3;
  background: #f1ede4;
}
</style>
