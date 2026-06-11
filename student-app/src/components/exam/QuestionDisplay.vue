<template>
  <div class="card p-6">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <span class="flex items-center justify-center w-8 h-8 bg-primary-500 text-white rounded-lg font-bold text-sm">{{ index + 1 }}</span>
        <span class="badge bg-slate-100 text-slate-600 px-2.5 py-1 rounded-full text-xs font-medium">{{ typeLabel }}</span>
        <span class="text-xs text-slate-400">{{ question.score }} pts</span>
      </div>
      <button @click="$emit('toggle-mark')"
        class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm transition-colors"
        :class="marked ? 'bg-amber-100 text-amber-700' : 'bg-slate-100 text-slate-500 hover:bg-slate-200'">
        <Flag class="w-4 h-4" :fill="marked ? 'currentColor' : 'none'" />
        {{ marked ? 'Marked' : 'Mark' }}
      </button>
    </div>

    <!-- Content -->
    <p class="text-lg text-slate-800 mb-6 leading-relaxed whitespace-pre-wrap">{{ question.content }}</p>

    <!-- Answer component -->
    <component :is="answerComponent" :question="question" :model-value="modelValue"
      @update:model-value="$emit('update:modelValue', $event)" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Flag } from 'lucide-vue-next'
import SingleChoice from './questions/SingleChoice.vue'
import MultipleChoice from './questions/MultipleChoice.vue'
import TrueFalse from './questions/TrueFalse.vue'
import FillBlank from './questions/FillBlank.vue'
import ShortAnswer from './questions/ShortAnswer.vue'
import Programming from './questions/Programming.vue'

const props = defineProps({ question: Object, index: Number, modelValue: String, marked: Boolean })
defineEmits(['update:modelValue', 'toggle-mark'])

const componentMap = {
  single_choice: SingleChoice, multiple_choice: MultipleChoice, true_false: TrueFalse,
  fill_blank: FillBlank, short_answer: ShortAnswer, programming: Programming,
}
const answerComponent = computed(() => componentMap[props.question.type] || FillBlank)

const typeLabels = {
  single_choice: 'Single Choice', multiple_choice: 'Multiple Choice', true_false: 'True/False',
  fill_blank: 'Fill in the Blank', short_answer: 'Short Answer', programming: 'Programming',
}
const typeLabel = computed(() => typeLabels[props.question.type] || props.question.type)
</script>
