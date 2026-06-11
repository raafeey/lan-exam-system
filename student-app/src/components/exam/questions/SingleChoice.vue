<template>
  <div class="space-y-2.5">
    <button v-for="opt in question.options" :key="opt.key"
      @click="select(opt.key)"
      class="w-full flex items-center gap-3 p-4 rounded-xl border-2 text-left transition-all"
      :class="modelValue === opt.key
        ? 'border-primary-500 bg-primary-50 shadow-sm'
        : 'border-slate-200 hover:border-slate-300 bg-white'">
      <span class="flex items-center justify-center w-8 h-8 rounded-lg font-semibold shrink-0 transition-colors"
        :class="modelValue === opt.key ? 'bg-primary-500 text-white' : 'bg-slate-100 text-slate-600'">
        {{ opt.key }}
      </span>
      <span class="text-slate-700">{{ opt.value }}</span>
    </button>
  </div>
</template>

<script setup>
const props = defineProps({ question: Object, modelValue: String })
const emit = defineEmits(['update:modelValue'])
function select(key) { emit('update:modelValue', key) }
</script>
