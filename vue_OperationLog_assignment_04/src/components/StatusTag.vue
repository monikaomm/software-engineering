<script setup>
import { computed } from 'vue'

const props = defineProps({
  status: {
    type: String,
    default: 'active',
  },
})

const label = computed(() => (props.status === 'active' ? '启用' : '停用'))
</script>

<template>
  <span class="status-tag" :class="`status-tag--${status}`">
    <i aria-hidden="true"></i>
    {{ label }}
  </span>
</template>

<style scoped>
.status-tag {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding: 0 8px;
  border: 1px solid;
  border-radius: 1px;
  font-size: 11px;
  font-weight: 700;
  line-height: 1;
}

.status-tag i {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: currentColor;
}

.status-tag--active {
  color: #476c4e;
  border-color: #c8d9c6;
  background: #ebf2e9;
}

.status-tag--disabled {
  color: #777d73;
  border-color: #d8d3c7;
  background: #f1ede4;
}
</style>
