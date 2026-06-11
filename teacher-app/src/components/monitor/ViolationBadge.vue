<template>
  <span v-if="count > 0" class="badge" :class="severityClass">
    <AlertTriangle class="w-3 h-3" />
    {{ count }} {{ count === 1 ? 'switch' : 'switches' }}
  </span>
  <span v-else class="text-xs text-slate-400 flex items-center gap-1">
    <ShieldCheck class="w-3.5 h-3.5 text-green-500" /> Clean
  </span>
</template>

<script setup>
import { computed } from 'vue'
import { AlertTriangle, ShieldCheck } from 'lucide-vue-next'
const props = defineProps({ count: { type: Number, default: 0 } })

const severityClass = computed(() => {
  if (props.count >= 3) return 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400 animate-pulse'
  if (props.count >= 1) return 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400'
  return 'bg-slate-100 text-slate-500'
})
</script>
