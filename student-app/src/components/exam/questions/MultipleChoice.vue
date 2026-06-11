<template>
  <div class="space-y-2.5">
    <p class="text-xs text-slate-400 mb-2">Select all that apply</p>
    <button v-for="opt in question.options" :key="opt.key"
      @click="toggle(opt.key)"
      class="w-full flex items-center gap-3 p-4 rounded-xl border-2 text-left transition-all"
      :class="selected.includes(opt.key)
        ? 'border-primary-500 bg-primary-50 shadow-sm'
        : 'border-slate-200 hover:border-slate-300 bg-white'">
      <span class="flex items-center justify-center w-8 h-8 rounded-lg shrink-0 transition-colors"
        :class="selected.includes(opt.key) ? 'bg-primary-500 text-white' : 'bg-slate-100 text-slate-600'">
        <Check v-if="selected.includes(opt.key)" class="w-4 h-4" />
        <span v-else class="font-semibold">{{ opt.key }}</span>
      </span>
      <span class="text-slate-700">{{ opt.value }}</span>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Check } from 'lucide-vue-next'

const props = defineProps({ question: Object, modelValue: String })
const emit = defineEmits(['update:modelValue'])

const selected = computed(() => (props.modelValue || '').split('').filter(c => /[A-Z]/.test(c)))

function toggle(key) {
  const set = new Set(selected.value)
  if (set.has(key)) set.delete(key)
  else set.add(key)
  emit('update:modelValue', [...set].sort().join(''))
}
</script>
