<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-500 to-indigo-700 p-4">
    <div class="w-full max-w-lg">
      <div class="card p-8">
        <div class="text-center mb-6">
          <h1 class="text-2xl font-bold text-slate-800">{{ exam?.exam_name || 'Exam Instructions' }}</h1>
          <p class="text-slate-500 mt-1">Please read carefully before starting</p>
        </div>

        <div class="space-y-3 mb-6">
          <div class="flex items-center gap-3 p-3 bg-slate-50 rounded-xl">
            <Clock class="w-5 h-5 text-primary-500" />
            <div>
              <p class="text-sm font-medium text-slate-700">Duration</p>
              <p class="text-xs text-slate-500">{{ exam?.duration_minutes || 90 }} minutes</p>
            </div>
          </div>
          <div class="flex items-center gap-3 p-3 bg-slate-50 rounded-xl">
            <ListChecks class="w-5 h-5 text-primary-500" />
            <div>
              <p class="text-sm font-medium text-slate-700">Auto-save</p>
              <p class="text-xs text-slate-500">Your answers are saved every 30 seconds automatically</p>
            </div>
          </div>
          <div class="flex items-center gap-3 p-3 bg-red-50 rounded-xl">
            <ShieldAlert class="w-5 h-5 text-red-500" />
            <div>
              <p class="text-sm font-medium text-red-700">Anti-Cheating Active</p>
              <p class="text-xs text-red-600">Switching tabs or leaving the exam window is recorded and reported</p>
            </div>
          </div>
        </div>

        <label class="flex items-center gap-3 p-3 bg-primary-50 rounded-xl cursor-pointer mb-5">
          <input v-model="agreed" type="checkbox" class="w-5 h-5 accent-primary-500" />
          <span class="text-sm text-slate-700">I have read and understand the exam instructions</span>
        </label>

        <button @click="startExam" :disabled="!agreed || loading" class="btn-primary w-full text-lg">
          {{ loading ? 'Loading...' : 'Start Exam' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Clock, ListChecks, ShieldAlert } from 'lucide-vue-next'
import api from '../composables/useApi'

const router = useRouter()
const exam = ref(null)
const agreed = ref(false)
const loading = ref(false)

async function startExam() {
  loading.value = true
  // Try to request fullscreen for anti-cheat
  try { await document.documentElement.requestFullscreen?.() } catch (e) { /* ignore */ }
  router.push('/exam')
}

onMounted(async () => {
  try {
    const { data } = await api.get('/api/exam/current')
    exam.value = data.data.exam
  } catch (e) { /* ignore */ }
})
</script>
