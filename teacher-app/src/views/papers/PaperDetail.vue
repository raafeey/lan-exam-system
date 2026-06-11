<template>
  <div class="max-w-3xl mx-auto space-y-6" v-if="paper">
    <div class="flex items-center gap-3">
      <button @click="$router.back()" class="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800">
        <ArrowLeft class="w-5 h-5" />
      </button>
      <div class="flex-1">
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">{{ paper.title }}</h1>
        <p class="text-sm text-slate-500 font-mono">{{ paper.paper_id }}</p>
      </div>
      <router-link :to="`/papers/${paper.paper_id}/edit`" class="btn-secondary flex items-center gap-2">
        <Pencil class="w-4 h-4" /> Edit
      </router-link>
    </div>

    <div class="card p-5 flex flex-wrap gap-6 text-sm">
      <div><span class="text-slate-400">Questions:</span> <b class="text-slate-700 dark:text-white">{{ paper.question_count }}</b></div>
      <div><span class="text-slate-400">Total Score:</span> <b class="text-slate-700 dark:text-white">{{ paper.total_score }}</b></div>
      <div><span class="text-slate-400">Duration:</span> <b class="text-slate-700 dark:text-white">{{ paper.duration_minutes }} min</b></div>
    </div>

    <div v-for="(q, i) in paper.questions" :key="q.id" class="card p-5">
      <div class="flex items-start gap-3">
        <span class="flex items-center justify-center w-7 h-7 bg-primary-50 dark:bg-primary-900/30 text-primary-600 rounded-lg text-sm font-bold shrink-0">{{ i + 1 }}</span>
        <div class="flex-1">
          <div class="flex items-center gap-2 mb-2">
            <span class="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{{ typeLabel(q.type) }}</span>
            <span class="text-xs text-slate-400">{{ q.score }} pts</span>
          </div>
          <p class="text-slate-800 dark:text-slate-100 mb-3">{{ q.content }}</p>
          <div v-if="q.options?.length" class="space-y-1.5 mb-3">
            <div v-for="opt in q.options" :key="opt.key"
              class="flex items-center gap-2 text-sm"
              :class="isCorrect(q, opt.key) ? 'text-green-600 dark:text-green-400 font-medium' : 'text-slate-600 dark:text-slate-400'">
              <span class="flex items-center justify-center w-6 h-6 rounded-lg text-xs"
                :class="isCorrect(q, opt.key) ? 'bg-green-100 dark:bg-green-900/30' : 'bg-slate-100 dark:bg-slate-800'">{{ opt.key }}</span>
              {{ opt.value }}
              <Check v-if="isCorrect(q, opt.key)" class="w-3.5 h-3.5" />
            </div>
          </div>
          <div v-if="q.answer && !q.options?.length" class="text-sm">
            <span class="text-slate-400">Answer:</span>
            <span class="text-green-600 dark:text-green-400 font-medium ml-1">{{ q.answer }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, Pencil, Check } from 'lucide-vue-next'
import api from '../../composables/useApi'

const route = useRoute()
const paper = ref(null)

const typeLabels = {
  single_choice: 'Single Choice', multiple_choice: 'Multiple Choice', true_false: 'True/False',
  fill_blank: 'Fill Blank', short_answer: 'Short Answer', programming: 'Programming',
}
function typeLabel(t) { return typeLabels[t] || t }

function isCorrect(q, key) {
  if (q.type === 'single_choice') return q.answer === key
  if (q.type === 'multiple_choice') return (q.answer || '').includes(key)
  return false
}

onMounted(async () => {
  const { data } = await api.get(`/api/papers/${route.params.id}`)
  paper.value = data.data
})
</script>
