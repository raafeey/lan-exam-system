<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-green-500 to-emerald-600 p-4">
    <div class="w-full max-w-md text-center">
      <div class="card p-10">
        <div class="inline-flex items-center justify-center w-20 h-20 bg-green-100 rounded-full mb-5">
          <CheckCircle2 class="w-12 h-12 text-green-500" />
        </div>
        <h1 class="text-2xl font-bold text-slate-800 mb-2">Submitted Successfully!</h1>
        <p class="text-slate-500 mb-6">Your exam has been submitted. Please leave quietly.</p>

        <div v-if="result" class="grid grid-cols-2 gap-3 mb-6">
          <div class="p-4 bg-slate-50 rounded-xl">
            <p class="text-2xl font-bold text-green-600">{{ result.answered_count }}</p>
            <p class="text-xs text-slate-400">Answered</p>
          </div>
          <div class="p-4 bg-slate-50 rounded-xl">
            <p class="text-2xl font-bold text-slate-700">{{ result.total_count }}</p>
            <p class="text-xs text-slate-400">Total Questions</p>
          </div>
        </div>

        <p v-if="result?.submit_time" class="text-xs text-slate-400 mb-6">
          Submitted at {{ formatTime(result.submit_time) }}
        </p>

        <button @click="logout" class="btn-secondary w-full">Exit</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { CheckCircle2 } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const result = ref(null)

function formatTime(iso) {
  try { return new Date(iso).toLocaleString() } catch { return iso }
}

function logout() {
  auth.logout()
  router.push('/login')
}

onMounted(() => {
  const stored = sessionStorage.getItem('submit_result')
  if (stored) {
    result.value = JSON.parse(stored)
    sessionStorage.removeItem('submit_result')
  }
})
</script>
