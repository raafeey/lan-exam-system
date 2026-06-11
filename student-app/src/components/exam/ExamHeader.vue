<template>
  <header class="sticky top-0 z-20 bg-white border-b border-slate-200 shadow-sm">
    <div class="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between gap-4">
      <div class="min-w-0">
        <h1 class="font-semibold text-slate-800 truncate">{{ examName }}</h1>
        <p class="text-xs text-slate-400 truncate">{{ studentName }}</p>
      </div>

      <div class="flex items-center gap-3 shrink-0">
        <!-- Countdown -->
        <div class="flex items-center gap-2 px-4 py-2 rounded-xl"
          :class="isWarning ? 'bg-red-50' : 'bg-slate-100'">
          <Clock class="w-4 h-4" :class="isWarning ? 'text-red-500' : 'text-slate-500'" />
          <span class="font-mono font-bold text-lg tabular-nums"
            :class="isWarning ? 'text-red-500 animate-flash-red' : 'text-slate-700'">
            {{ formatted }}
          </span>
        </div>

        <button @click="$emit('submit')" class="btn-primary !py-2">
          Submit
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { Clock } from 'lucide-vue-next'
defineProps({ examName: String, studentName: String, formatted: String, isWarning: Boolean })
defineEmits(['submit'])
</script>
