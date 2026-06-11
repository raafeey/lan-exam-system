<template>
  <transition name="fade">
    <div v-if="show" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white rounded-2xl shadow-2xl max-w-md w-full p-6 text-center">
        <div class="inline-flex items-center justify-center w-16 h-16 bg-red-100 rounded-full mb-4">
          <ShieldAlert class="w-8 h-8 text-red-500" />
        </div>
        <h2 class="text-xl font-bold text-slate-800 mb-2">Warning: Tab Switch Detected</h2>
        <p class="text-slate-500 mb-1">You left the exam window. This action has been recorded.</p>
        <p class="text-red-500 font-semibold mb-5">Total violations: {{ count }}</p>
        <div class="p-3 bg-amber-50 rounded-xl text-amber-700 text-sm mb-5">
          Repeated violations are reported to your teacher and may affect your exam.
        </div>
        <button @click="$emit('dismiss')" class="btn-primary w-full">I Understand, Return to Exam</button>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ShieldAlert } from 'lucide-vue-next'
defineProps({ show: Boolean, count: Number })
defineEmits(['dismiss'])
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
