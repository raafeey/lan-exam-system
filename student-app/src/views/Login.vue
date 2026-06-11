<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-500 via-primary-600 to-indigo-700 p-4">
    <div class="w-full max-w-md">
      <div class="text-center mb-8">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-white/20 backdrop-blur rounded-2xl mb-4 shadow-xl">
          <BookOpenCheck class="w-8 h-8 text-white" />
        </div>
        <h1 class="text-3xl font-bold text-white">Exam Login</h1>
        <p class="text-white/70 mt-1">Enter your credentials to begin</p>
      </div>

      <div class="card p-8">
        <form @submit.prevent="handleLogin" class="space-y-5">
          <div>
            <label class="text-sm font-medium text-slate-600 mb-1.5 block">Student ID</label>
            <div class="relative">
              <User class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
              <input v-model="form.student_no" inputmode="numeric" placeholder="e.g. 2024100101"
                class="input pl-11 text-lg" required />
            </div>
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600 mb-1.5 block">Password</label>
            <div class="relative">
              <Lock class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
              <input v-model="form.password" :type="showPw ? 'text' : 'password'"
                placeholder="Last 5 digits of ID" class="input pl-11 pr-11 text-lg" required />
              <button type="button" @click="showPw = !showPw" class="absolute right-4 top-1/2 -translate-y-1/2 text-slate-400">
                <Eye v-if="!showPw" class="w-5 h-5" /><EyeOff v-else class="w-5 h-5" />
              </button>
            </div>
          </div>

          <div v-if="error" class="flex items-center gap-2 p-3 bg-red-50 rounded-xl text-red-600 text-sm">
            <AlertCircle class="w-4 h-4 shrink-0" />{{ error }}
          </div>

          <button type="submit" :disabled="loading" class="btn-primary w-full text-lg">
            <span v-if="!loading">Login</span>
            <span v-else class="flex items-center justify-center gap-2"><Loader2 class="w-5 h-5 animate-spin" /> Logging in...</span>
          </button>
        </form>
      </div>

      <p class="text-center text-white/60 text-xs mt-6">Password is the last 5 digits of your Student ID</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { BookOpenCheck, User, Lock, Eye, EyeOff, AlertCircle, Loader2 } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const form = ref({ student_no: '', password: '' })
const error = ref('')
const loading = ref(false)
const showPw = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const d = await auth.login(form.value.student_no, form.value.password)
    if (d.exam_status === 'none') {
      error.value = 'No exam is currently available. Please wait for your teacher.'
      loading.value = false
      return
    }
    if (d.name_required || !d.name) {
      router.push('/confirm-name')
    } else {
      router.push('/instructions')
    }
  } catch (e) {
    error.value = e.response?.data?.message || 'Login failed. Check your credentials.'
  } finally {
    loading.value = false
  }
}
</script>
