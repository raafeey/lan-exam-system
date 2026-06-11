<template>
  <span class="badge" :class="meta.class">
    <span v-if="status === 'answering' || status === 'pending'" class="w-1.5 h-1.5 rounded-full" :class="meta.dot"
      :style="status === 'pending' ? '' : 'animation: pulse 1.5s infinite'"></span>
    {{ meta.label }}
  </span>
</template>

<script setup>
import { computed } from 'vue'
const props = defineProps({ status: String })

const map = {
  pending: { label: 'Not Logged In', class: 'bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400', dot: 'bg-slate-400' },
  logged_in: { label: 'Logged In', class: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400', dot: 'bg-amber-500' },
  answering: { label: 'Answering', class: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400', dot: 'bg-green-500' },
  submitted: { label: 'Submitted', class: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400', dot: 'bg-blue-500' },
  force_submitted: { label: 'Force Submitted', class: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400', dot: 'bg-red-500' },
}
const meta = computed(() => map[props.status] || map.pending)
</script>
