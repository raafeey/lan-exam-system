<template>
  <div class="max-w-2xl mx-auto space-y-6">
    <div class="flex items-center gap-3">
      <button @click="$router.back()" class="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800">
        <ArrowLeft class="w-5 h-5" />
      </button>
      <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Create Exam</h1>
    </div>

    <div class="card p-6 space-y-5">
      <div>
        <label class="label">Exam Name *</label>
        <input v-model="form.exam_name" class="input" placeholder="e.g. Midterm Exam — Spring 2026" />
      </div>

      <div>
        <label class="label">Select Paper *</label>
        <select v-model="form.paper_id" class="input" @change="onPaperChange">
          <option value="" disabled>Choose a paper...</option>
          <option v-for="p in papers" :key="p.paper_id" :value="p.paper_id">
            {{ p.title }} ({{ p.question_count }} Q · {{ p.total_score }} pts)
          </option>
        </select>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="label">Duration (minutes)</label>
          <input v-model.number="form.duration_minutes" type="number" min="1" class="input" />
        </div>
        <div>
          <label class="label">Login Deadline (minutes)</label>
          <input v-model.number="form.login_deadline" type="number" min="0" class="input" />
        </div>
      </div>

      <label class="flex items-center gap-2 cursor-pointer">
        <input v-model="form.allow_late_login" type="checkbox" class="accent-primary-500 w-4 h-4" />
        <span class="text-sm text-slate-600 dark:text-slate-300">Allow late login (after deadline)</span>
      </label>

      <div class="flex justify-end gap-2 pt-2">
        <button @click="$router.back()" class="btn-secondary">Cancel</button>
        <button @click="create" :disabled="saving" class="btn-primary">{{ saving ? 'Creating...' : 'Create Exam' }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { ArrowLeft } from 'lucide-vue-next'
import api from '../../composables/useApi'

const router = useRouter()
const papers = ref([])
const saving = ref(false)
const form = ref({ exam_name: '', paper_id: '', duration_minutes: 90, login_deadline: 10, allow_late_login: false })

function onPaperChange() {
  const p = papers.value.find(x => x.paper_id === form.value.paper_id)
  if (p) form.value.duration_minutes = p.duration_minutes
}

async function create() {
  if (!form.value.exam_name || !form.value.paper_id) { toast.error('Name and paper are required'); return }
  saving.value = true
  try {
    await api.post('/api/exams', form.value)
    toast.success('Exam created')
    router.push('/exams')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Failed')
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  const { data } = await api.get('/api/papers')
  papers.value = data.data
})
</script>
