<template>
  <div class="max-w-4xl mx-auto space-y-6 pb-24">
    <div class="flex items-center gap-3">
      <button @click="$router.back()" class="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800">
        <ArrowLeft class="w-5 h-5" />
      </button>
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">{{ isEdit ? 'Edit Paper' : 'Create Paper' }}</h1>
        <p class="text-slate-500 dark:text-slate-400 text-sm">{{ questions.length }} questions · {{ totalScore }} points total</p>
      </div>
    </div>

    <!-- Meta -->
    <div class="card p-5 space-y-4">
      <div>
        <label class="label">Paper Title *</label>
        <input v-model="meta.title" class="input" placeholder="e.g. Final Exam — Web Development" />
      </div>
      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="label">Duration (minutes)</label>
          <input v-model.number="meta.duration_minutes" type="number" min="1" class="input" />
        </div>
        <div>
          <label class="label">Total Score (auto)</label>
          <input :value="totalScore" disabled class="input opacity-60" />
        </div>
      </div>
      <div>
        <label class="label">Description</label>
        <textarea v-model="meta.description" rows="2" class="input resize-none" placeholder="Optional notes..."></textarea>
      </div>
    </div>

    <!-- Questions -->
    <div>
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-lg font-semibold text-slate-800 dark:text-white">Questions</h2>
      </div>
      <draggable v-model="questions" item-key="_id" handle=".drag-handle" :animation="200" class="space-y-4">
        <template #item="{ element, index }">
          <QuestionEditor :q="element" :index="index" @remove="removeQuestion(index)" />
        </template>
      </draggable>

      <button @click="addQuestion" class="w-full mt-4 py-4 border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl text-slate-500 dark:text-slate-400 hover:border-primary-400 hover:text-primary-500 transition-colors flex items-center justify-center gap-2 font-medium">
        <Plus class="w-5 h-5" /> Add Question
      </button>
    </div>

    <!-- Sticky save bar -->
    <div class="fixed bottom-0 left-0 right-0 bg-white/90 dark:bg-slate-900/90 backdrop-blur border-t border-slate-200 dark:border-slate-800 px-6 py-4 z-10">
      <div class="max-w-4xl mx-auto flex items-center justify-between">
        <span class="text-sm text-slate-500">{{ questions.length }} questions · {{ totalScore }} points</span>
        <div class="flex gap-2">
          <button @click="$router.back()" class="btn-secondary">Cancel</button>
          <button @click="save" :disabled="saving" class="btn-primary flex items-center gap-2">
            <Save class="w-4 h-4" /> {{ saving ? 'Saving...' : 'Save Paper' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import draggable from 'vuedraggable'
import { toast } from 'vue-sonner'
import { ArrowLeft, Plus, Save } from 'lucide-vue-next'
import QuestionEditor from '../../components/paper/QuestionEditor.vue'
import api from '../../composables/useApi'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)
const saving = ref(false)
let idCounter = 0

const meta = ref({ title: '', duration_minutes: 90, description: '' })
const questions = ref([])

const totalScore = computed(() => questions.value.reduce((sum, q) => sum + (Number(q.score) || 0), 0))

function blankQuestion() {
  return {
    _id: ++idCounter, type: 'single_choice', content: '', score: 5,
    options: [{ key: 'A', value: '' }, { key: 'B', value: '' }, { key: 'C', value: '' }, { key: 'D', value: '' }],
    answer: '', keywords: [],
  }
}

function addQuestion() { questions.value.push(blankQuestion()) }
function removeQuestion(i) { questions.value.splice(i, 1) }

async function save() {
  if (!meta.value.title) { toast.error('Title is required'); return }
  if (!questions.value.length) { toast.error('Add at least one question'); return }
  saving.value = true
  const payload = {
    ...meta.value,
    questions: questions.value.map(q => ({
      type: q.type, content: q.content, score: q.score,
      options: ['single_choice', 'multiple_choice'].includes(q.type) ? q.options.filter(o => o.value) : [],
      answer: q.answer, keywords: q.keywords || [],
    })),
  }
  try {
    if (isEdit.value) {
      await api.put(`/api/papers/${route.params.id}`, payload)
      toast.success('Paper updated')
    } else {
      await api.post('/api/papers', payload)
      toast.success('Paper created')
    }
    router.push('/papers')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Save failed')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  if (isEdit.value) {
    const { data } = await api.get(`/api/papers/${route.params.id}`)
    meta.value = { title: data.data.title, duration_minutes: data.data.duration_minutes, description: data.data.description || '' }
    questions.value = data.data.questions.map(q => ({
      _id: ++idCounter, type: q.type, content: q.content, score: q.score,
      options: q.options?.length ? q.options : [{ key: 'A', value: '' }, { key: 'B', value: '' }, { key: 'C', value: '' }, { key: 'D', value: '' }],
      answer: q.answer || '', keywords: q.keywords || [],
    }))
  } else {
    addQuestion()
  }
})
</script>
