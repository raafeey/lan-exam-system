<template>
  <div class="max-w-4xl mx-auto space-y-6 pb-24" v-if="record">
    <div class="flex items-center gap-3">
      <button @click="$router.push('/grading')" class="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800">
        <ArrowLeft class="w-5 h-5" />
      </button>
      <div class="flex-1">
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">{{ record.student_name }}</h1>
        <p class="text-sm text-slate-500 font-mono">{{ record.student_no }}</p>
      </div>
      <div class="text-right">
        <p class="text-sm text-slate-400">Total Score</p>
        <p class="text-2xl font-bold text-primary-500">{{ record.total_score }}</p>
      </div>
    </div>

    <!-- Score summary -->
    <div class="card p-4 flex gap-6 text-sm">
      <div><span class="text-slate-400">Objective:</span> <b class="text-slate-700 dark:text-white">{{ record.objective_score }}</b></div>
      <div><span class="text-slate-400">Subjective:</span> <b class="text-slate-700 dark:text-white">{{ record.subjective_score }}</b></div>
      <div class="ml-auto text-slate-400">Tab switches: <b :class="record.tab_switch_count >= 3 ? 'text-red-500' : 'text-slate-600'">{{ record.tab_switch_count }}</b></div>
    </div>

    <!-- Questions -->
    <div v-for="(item, i) in items" :key="item.question.id" class="card p-5"
      :class="{ 'ring-2 ring-primary-400': focusedIndex === i && isSubjective(item.question.type) }">
      <div class="flex items-center gap-2 mb-3">
        <span class="flex items-center justify-center w-7 h-7 bg-primary-50 dark:bg-primary-900/30 text-primary-600 rounded-lg text-sm font-bold">{{ i + 1 }}</span>
        <span class="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{{ typeLabel(item.question.type) }}</span>
        <span class="text-xs text-slate-400">Max {{ item.question.score }} pts</span>
        <span v-if="!isSubjective(item.question.type)" class="ml-auto badge"
          :class="item.answer?.is_correct ? 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' : 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400'">
          {{ item.answer?.is_correct ? 'Correct' : 'Incorrect' }} · {{ item.answer?.score_obtained || 0 }} pts
        </span>
      </div>

      <p class="text-slate-800 dark:text-slate-100 mb-4 font-medium">{{ item.question.content }}</p>

      <!-- Auto-graded display -->
      <div v-if="!isSubjective(item.question.type)" class="grid grid-cols-2 gap-4 text-sm">
        <div class="p-3 bg-slate-50 dark:bg-slate-800/50 rounded-xl">
          <p class="text-xs text-slate-400 mb-1">Student Answer</p>
          <p class="font-mono text-slate-700 dark:text-slate-200">{{ item.answer?.student_answer || '(blank)' }}</p>
        </div>
        <div class="p-3 bg-green-50 dark:bg-green-900/10 rounded-xl">
          <p class="text-xs text-slate-400 mb-1">Correct Answer</p>
          <p class="font-mono text-green-700 dark:text-green-400">{{ item.question.answer }}</p>
        </div>
      </div>

      <!-- Subjective grading -->
      <div v-else class="space-y-4">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div class="p-4 bg-slate-50 dark:bg-slate-800/50 rounded-xl">
            <p class="text-xs text-slate-400 mb-2 font-semibold uppercase">Student Answer</p>
            <pre v-if="item.question.type === 'programming'" class="font-mono text-xs text-slate-700 dark:text-slate-200 whitespace-pre-wrap overflow-x-auto">{{ item.answer?.student_answer || '(blank)' }}</pre>
            <div v-else class="text-sm text-slate-700 dark:text-slate-200 whitespace-pre-wrap" v-html="item.answer?.student_answer || '(blank)'"></div>
          </div>
          <div class="p-4 bg-green-50 dark:bg-green-900/10 rounded-xl">
            <p class="text-xs text-slate-400 mb-2 font-semibold uppercase">Reference Answer</p>
            <pre v-if="item.question.type === 'programming'" class="font-mono text-xs text-green-700 dark:text-green-400 whitespace-pre-wrap overflow-x-auto">{{ item.question.answer || '(none)' }}</pre>
            <div v-else class="text-sm text-green-700 dark:text-green-400 whitespace-pre-wrap">{{ item.question.answer || '(none)' }}</div>
            <div v-if="item.question.keywords?.length" class="mt-2 flex flex-wrap gap-1">
              <span v-for="kw in item.question.keywords" :key="kw" class="badge bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 text-xs">{{ kw }}</span>
            </div>
          </div>
        </div>

        <!-- Score input -->
        <div class="flex items-center gap-3">
          <label class="text-sm font-medium text-slate-600 dark:text-slate-300">Score:</label>
          <input v-model.number="scores[item.question.id]" type="number" min="0" :max="item.question.score"
            step="0.5" class="input !w-24" @focus="focusedIndex = i" />
          <span class="text-sm text-slate-400">/ {{ item.question.score }}</span>
          <div class="flex gap-1 ml-2">
            <button @click="setScore(item, 0)" class="text-xs px-2 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200">0</button>
            <button @click="setScore(item, item.question.score / 2)" class="text-xs px-2 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200">½</button>
            <button @click="setScore(item, item.question.score)" class="text-xs px-2 py-1 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200">Full</button>
          </div>
          <button @click="saveGrade(item)" class="btn-primary text-sm ml-auto flex items-center gap-1">
            <Save class="w-3.5 h-3.5" /> Save
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { toast } from 'vue-sonner'
import { ArrowLeft, Save } from 'lucide-vue-next'
import api from '../../composables/useApi'

const route = useRoute()
const record = ref(null)
const items = ref([])
const scores = reactive({})
const focusedIndex = ref(0)

const typeLabels = {
  single_choice: 'Single Choice', multiple_choice: 'Multiple Choice', true_false: 'True/False',
  fill_blank: 'Fill Blank', short_answer: 'Short Answer', programming: 'Programming',
}
function typeLabel(t) { return typeLabels[t] || t }
function isSubjective(t) { return ['short_answer', 'programming'].includes(t) }

function setScore(item, val) {
  scores[item.question.id] = val
}

async function saveGrade(item) {
  const score = scores[item.question.id] ?? 0
  try {
    const { data } = await api.post('/api/grading/manual', {
      record_id: record.value.id,
      question_id: item.question.id,
      score,
    })
    record.value.objective_score = data.data.objective_score
    record.value.subjective_score = data.data.subjective_score
    record.value.total_score = data.data.total_score
    toast.success('Score saved')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Failed to save')
  }
}

function onKeydown(e) {
  const subjectiveItems = items.value.filter(it => isSubjective(it.question.type))
  if (!subjectiveItems.length) return
  if (e.key === 'Enter' && document.activeElement.tagName === 'INPUT') {
    const item = items.value[focusedIndex.value]
    if (item && isSubjective(item.question.type)) saveGrade(item)
  }
}

onMounted(async () => {
  const { data } = await api.get(`/api/grading/record/${route.params.recordId}`)
  record.value = data.data.record
  items.value = data.data.items
  items.value.forEach(it => {
    scores[it.question.id] = it.answer?.score_obtained || 0
  })
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>
