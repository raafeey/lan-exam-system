<template>
  <div class="card p-4">
    <div class="flex items-center justify-between text-sm mb-2">
      <span class="text-green-600 font-medium flex items-center gap-1">
        <CheckCircle2 class="w-4 h-4" /> Answered: {{ answered }}
      </span>
      <span class="text-slate-400 flex items-center gap-1">
        <Circle class="w-4 h-4" /> Remaining: {{ total - answered }}
      </span>
    </div>
    <div class="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
      <div class="h-full bg-gradient-to-r from-primary-400 to-primary-600 transition-all duration-500"
        :style="{ width: pct + '%' }"></div>
    </div>
    <p class="text-xs text-slate-400 mt-1.5 text-center">{{ answered }} / {{ total }} questions</p>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { CheckCircle2, Circle } from 'lucide-vue-next'
const props = defineProps({ answered: Number, total: Number })
const pct = computed(() => props.total ? Math.round((props.answered / props.total) * 100) : 0)
</script>
