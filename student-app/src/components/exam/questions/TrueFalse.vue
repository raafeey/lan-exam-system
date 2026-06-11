<template>
  <div class="grid grid-cols-2 gap-3">
    <button @click="select('T')"
      class="flex items-center justify-center gap-2 p-5 rounded-xl border-2 font-semibold text-lg transition-all"
      :class="modelValue === 'T' ? 'border-green-500 bg-green-50 text-green-700 shadow-sm' : 'border-slate-200 hover:border-slate-300 text-slate-600'">
      <CheckCircle2 class="w-5 h-5" /> True
    </button>
    <button @click="select('F')"
      class="flex items-center justify-center gap-2 p-5 rounded-xl border-2 font-semibold text-lg transition-all"
      :class="modelValue === 'F' ? 'border-red-500 bg-red-50 text-red-700 shadow-sm' : 'border-slate-200 hover:border-slate-300 text-slate-600'">
      <XCircle class="w-5 h-5" /> False
    </button>
  </div>
</template>

<script setup>
import { CheckCircle2, XCircle } from 'lucide-vue-next'
const props = defineProps({ question: Object, modelValue: String })
const emit = defineEmits(['update:modelValue'])
function select(v) { emit('update:modelValue', v) }
</script>
