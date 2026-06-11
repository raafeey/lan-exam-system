<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-500 to-indigo-700 p-4">
    <div class="w-full max-w-md">
      <div class="card p-8">
        <div class="text-center mb-6">
          <div class="inline-flex items-center justify-center w-14 h-14 bg-primary-50 rounded-2xl mb-3">
            <UserCheck class="w-7 h-7 text-primary-500" />
          </div>
          <h1 class="text-2xl font-bold text-slate-800">Confirm Your Name</h1>
          <p class="text-slate-500 text-sm mt-1">Please enter your real name to continue</p>
        </div>

        <form @submit.prevent="handleConfirm" class="space-y-5">
          <div>
            <label class="text-sm font-medium text-slate-600 mb-1.5 block">Full Name</label>
            <input v-model="name" placeholder="Enter your real name" class="input text-lg" required autofocus />
          </div>
          <div class="p-3 bg-amber-50 rounded-xl text-amber-700 text-sm flex items-start gap-2">
            <AlertTriangle class="w-4 h-4 shrink-0 mt-0.5" />
            Your name cannot be changed once confirmed. The exam timer starts after this step.
          </div>
          <button type="submit" :disabled="loading || !name.trim()" class="btn-primary w-full text-lg">
            {{ loading ? 'Confirming...' : 'Confirm & Continue' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { UserCheck, AlertTriangle } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const name = ref(auth.name || '')
const loading = ref(false)

async function handleConfirm() {
  if (!name.value.trim()) return
  loading.value = true
  try {
    await auth.confirmName(name.value.trim())
    router.push('/instructions')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Failed to confirm name')
  } finally {
    loading.value = false
  }
}
</script>
