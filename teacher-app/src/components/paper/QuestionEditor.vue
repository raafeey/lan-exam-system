<template>
  <div class="card p-5">
    <div class="flex items-start gap-3">
      <div class="flex flex-col items-center gap-2 pt-1">
        <span class="drag-handle cursor-move text-slate-300 hover:text-slate-500">
          <GripVertical class="w-5 h-5" />
        </span>
        <span class="flex items-center justify-center w-7 h-7 bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400 rounded-lg text-sm font-bold">
          {{ index + 1 }}
        </span>
      </div>

      <div class="flex-1 space-y-4 min-w-0">
        <!-- Type + Score row -->
        <div class="flex flex-wrap items-center gap-3">
          <select v-model="q.type" class="input !w-auto" @change="onTypeChange">
            <option v-for="t in types" :key="t.value" :value="t.value">{{ t.label }}</option>
          </select>
          <div class="flex items-center gap-2">
            <span class="text-sm text-slate-500">Score:</span>
            <input v-model.number="q.score" type="number" min="0" step="0.5" class="input !w-20" />
          </div>
          <button @click="$emit('remove')" class="ml-auto p-2 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors">
            <Trash2 class="w-4 h-4" />
          </button>
        </div>

        <!-- Content -->
        <div>
          <label class="label">Question Content</label>
          <textarea v-model="q.content" rows="2" class="input resize-none" placeholder="Enter the question..."></textarea>
        </div>

        <!-- Options (choice questions) -->
        <div v-if="isChoice" class="space-y-2">
          <label class="label">Options</label>
          <div v-for="opt in q.options" :key="opt.key" class="flex items-center gap-2">
            <span class="flex items-center justify-center w-8 h-8 bg-slate-100 dark:bg-slate-800 rounded-lg text-sm font-semibold shrink-0">{{ opt.key }}</span>
            <input v-model="opt.value" class="input" :placeholder="`Option ${opt.key}`" />
            <label class="flex items-center gap-1 text-sm shrink-0 cursor-pointer px-2">
              <input v-if="q.type === 'single_choice'" type="radio" :value="opt.key" v-model="q.answer" class="accent-primary-500" />
              <input v-else type="checkbox" :value="opt.key" v-model="multiAnswer" @change="syncMulti" class="accent-primary-500" />
              <span class="text-slate-500">Correct</span>
            </label>
          </div>
          <button @click="addOption" class="text-sm text-primary-500 hover:text-primary-600 flex items-center gap-1">
            <Plus class="w-3.5 h-3.5" /> Add Option
          </button>
        </div>

        <!-- True/False -->
        <div v-if="q.type === 'true_false'">
          <label class="label">Correct Answer</label>
          <div class="flex gap-2">
            <button @click="q.answer = 'T'" :class="btnClass(q.answer === 'T')">True</button>
            <button @click="q.answer = 'F'" :class="btnClass(q.answer === 'F')">False</button>
          </div>
        </div>

        <!-- Fill blank -->
        <div v-if="q.type === 'fill_blank'" class="space-y-3">
          <div>
            <label class="label">Reference Answer</label>
            <input v-model="q.answer" class="input" placeholder="Expected answer" />
          </div>
          <div>
            <label class="label">Keywords (comma-separated, for auto-grading)</label>
            <input v-model="keywordsStr" @input="syncKeywords" class="input" placeholder="keyword1, keyword2" />
            <p class="text-xs text-slate-400 mt-1">Leave empty for manual grading</p>
          </div>
        </div>

        <!-- Subjective -->
        <div v-if="q.type === 'short_answer' || q.type === 'programming'" class="space-y-3">
          <div>
            <label class="label">Reference Answer (for grading)</label>
            <textarea v-model="q.answer" rows="2" class="input resize-none" placeholder="Model answer..."></textarea>
          </div>
          <div>
            <label class="label">Keywords (optional, comma-separated)</label>
            <input v-model="keywordsStr" @input="syncKeywords" class="input" placeholder="keyword1, keyword2" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { GripVertical, Trash2, Plus } from 'lucide-vue-next'

const props = defineProps({ q: Object, index: Number })
defineEmits(['remove'])

const types = [
  { value: 'single_choice', label: 'Single Choice' },
  { value: 'multiple_choice', label: 'Multiple Choice' },
  { value: 'true_false', label: 'True / False' },
  { value: 'fill_blank', label: 'Fill in the Blank' },
  { value: 'short_answer', label: 'Short Answer' },
  { value: 'programming', label: 'Programming' },
]

const isChoice = computed(() => ['single_choice', 'multiple_choice'].includes(props.q.type))
const multiAnswer = ref([])
const keywordsStr = ref('')

onMounted(() => {
  if (props.q.type === 'multiple_choice' && props.q.answer) {
    multiAnswer.value = props.q.answer.split('').filter(c => /[A-Z]/.test(c))
  }
  keywordsStr.value = (props.q.keywords || []).join(', ')
})

function btnClass(active) {
  return [
    'px-5 py-2 rounded-xl font-medium transition-all',
    active ? 'bg-primary-500 text-white shadow-md' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300'
  ]
}

function onTypeChange() {
  if (isChoice.value && (!props.q.options || !props.q.options.length)) {
    props.q.options = [
      { key: 'A', value: '' }, { key: 'B', value: '' },
      { key: 'C', value: '' }, { key: 'D', value: '' },
    ]
  }
  props.q.answer = props.q.type === 'multiple_choice' ? '' : props.q.answer
  multiAnswer.value = []
}

function addOption() {
  const next = String.fromCharCode(65 + props.q.options.length)
  props.q.options.push({ key: next, value: '' })
}

function syncMulti() {
  props.q.answer = [...multiAnswer.value].sort().join('')
}

function syncKeywords() {
  props.q.keywords = keywordsStr.value.split(',').map(k => k.trim()).filter(Boolean)
}
</script>
