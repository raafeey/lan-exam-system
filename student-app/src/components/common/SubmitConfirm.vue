<template>
  <transition name="fade">
    <div v-if="show" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6">
        <div class="text-center mb-5">
          <div class="inline-flex items-center justify-center w-16 h-16 rounded-full mb-4"
            :class="unanswered > 0 ? 'bg-amber-100' : 'bg-green-100'">
            <AlertTriangle v-if="unanswered > 0" class="w-8 h-8 text-amber-500" />
            <CheckCircle2 v-else class="w-8 h-8 text-green-500" />
          </div>
          <h2 class="text-xl font-bold text-slate-800">Submit Your Exam?</h2>
        </div>

        <div class="space-y-2 mb-6">
          <div class="flex justify-between p-3 bg-slate-50 rounded-xl text-sm">
            <span class="text-slate-500">Answered</span>
            <span class="font-semibold text-green-600">{{ answered }} questions</span>
          </div>
          <div v-if="unanswered > 0" class="flex justify-between p-3 bg-amber-50 rounded-xl text-sm">
            <span class="text-amber-600">Unanswered</span>
            <span class="font-semibold text-amber-600">{{ unanswered }} questions</span>
          </div>
        </div>

        <p v-if="unanswered > 0" class="text-sm text-slate-500 text-center mb-5">
          You still have {{ unanswered }} unanswered question{{ unanswered > 1 ? 's' : '' }}.
          Once submitted, you cannot make changes.
        </p>
        <p v-else class="text-sm text-slate-500 text-center mb-5">
          Once submitted, you cannot make any changes.
        </p>

        <div class="flex gap-3">
          <button @click="$emit('cancel')" class="btn-secondary flex-1">Keep Working</button>
          <button @click="$emit('confirm')" :disabled="submitting" class="btn-primary flex-1">
            {{ submitting ? 'Submitting...' : 'Confirm Submit' }}
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { AlertTriangle, CheckCircle2 } from 'lucide-vue-next'
defineProps({ show: Boolean, answered: Number, unanswered: Number, submitting: Boolean })
defineEmits(['confirm', 'cancel'])
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
