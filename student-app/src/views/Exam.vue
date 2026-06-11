<template>
  <div class="min-h-screen bg-slate-100">
    <ExamHeader v-if="loaded"
      :exam-name="store.exam?.exam_name"
      :student-name="auth.name"
      :formatted="timer.formatted.value"
      :is-warning="timer.isWarning.value"
      @submit="openSubmit" />

    <div v-if="loaded" class="max-w-6xl mx-auto px-4 py-6 grid grid-cols-1 lg:grid-cols-[1fr_240px] gap-6">
      <!-- Main column -->
      <div class="space-y-4">
        <QuestionDisplay v-if="currentQuestion"
          :question="currentQuestion"
          :index="store.currentIndex"
          :marked="store.marked.has(currentQuestion.id)"
          :model-value="store.answers[currentQuestion.id] || ''"
          @update:model-value="onAnswer"
          @toggle-mark="store.toggleMark(currentQuestion.id)" />

        <!-- Nav buttons -->
        <div class="flex items-center justify-between">
          <button @click="prev" :disabled="store.currentIndex === 0" class="btn-secondary disabled:opacity-40">
            <ChevronLeft class="w-4 h-4 inline" /> Previous
          </button>
          <span class="text-sm text-slate-400">{{ store.currentIndex + 1 }} / {{ store.totalCount }}</span>
          <button v-if="store.currentIndex < store.totalCount - 1" @click="next" class="btn-primary">
            Next <ChevronRight class="w-4 h-4 inline" />
          </button>
          <button v-else @click="openSubmit" class="btn-primary">
            Finish <Check class="w-4 h-4 inline" />
          </button>
        </div>
      </div>

      <!-- Sidebar -->
      <div class="space-y-4 order-first lg:order-last">
        <AnswerProgress :answered="store.answeredCount" :total="store.totalCount" />
        <QuestionNavigator
          :questions="store.questions"
          :current-index="store.currentIndex"
          :is-answered="(id) => store.isAnswered(id)"
          :is-marked="(id) => store.marked.has(id)"
          @jump="jump" />
      </div>
    </div>

    <div v-else class="min-h-screen flex items-center justify-center">
      <div class="text-center">
        <Loader2 class="w-10 h-10 animate-spin text-primary-500 mx-auto mb-3" />
        <p class="text-slate-500">Loading your exam...</p>
      </div>
    </div>

    <!-- Save indicator -->
    <transition name="fade">
      <div v-if="saveStatus" class="fixed bottom-4 left-4 z-30 flex items-center gap-2 px-3 py-2 bg-white rounded-xl shadow-lg text-sm">
        <Check class="w-4 h-4 text-green-500" />
        <span class="text-slate-600">{{ saveStatus }}</span>
      </div>
    </transition>

    <AntiCheatWarning :show="antiCheat.showWarning.value" :count="antiCheat.violationCount.value" @dismiss="antiCheat.dismissWarning()" />
    <SubmitConfirm :show="showSubmit" :answered="store.answeredCount" :unanswered="store.totalCount - store.answeredCount"
      :submitting="submitting" @confirm="doSubmit" @cancel="showSubmit = false" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { ChevronLeft, ChevronRight, Check, Loader2 } from 'lucide-vue-next'
import ExamHeader from '../components/exam/ExamHeader.vue'
import QuestionDisplay from '../components/exam/QuestionDisplay.vue'
import QuestionNavigator from '../components/exam/QuestionNavigator.vue'
import AnswerProgress from '../components/exam/AnswerProgress.vue'
import AntiCheatWarning from '../components/common/AntiCheatWarning.vue'
import SubmitConfirm from '../components/common/SubmitConfirm.vue'
import { useExamStore } from '../stores/exam'
import { useAuthStore } from '../stores/auth'
import { useTimer } from '../composables/useTimer'
import { useAutoSave } from '../composables/useAutoSave'
import { useAntiCheat } from '../composables/useAntiCheat'
import api from '../composables/useApi'

const router = useRouter()
const store = useExamStore()
const auth = useAuthStore()

const loaded = ref(false)
const showSubmit = ref(false)
const submitting = ref(false)
const saveStatus = ref('')

const currentQuestion = computed(() => store.questions[store.currentIndex])

const timer = useTimer(0, handleTimeExpired)
const antiCheat = useAntiCheat()
const autoSave = useAutoSave(() => ({
  answers: store.answersPayload(),
  last_question_index: store.currentIndex,
}))

function onAnswer(value) {
  store.setAnswer(currentQuestion.value.id, value)
}

function next() { if (store.currentIndex < store.totalCount - 1) store.currentIndex++ }
function prev() { if (store.currentIndex > 0) store.currentIndex-- }
function jump(i) { store.currentIndex = i }

watch(() => store.currentIndex, () => {
  // persist position passively
  autoSave.save(true)
})

function openSubmit() { showSubmit.value = true }

async function doSubmit() {
  submitting.value = true
  try {
    const { data } = await api.post('/api/exam/submit', { answers: store.answersPayload() })
    timer.stop()
    autoSave.stop()
    antiCheat.stop()
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {})
    sessionStorage.setItem('submit_result', JSON.stringify(data.data))
    router.push('/submitted')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Submission failed')
    submitting.value = false
  }
}

async function handleTimeExpired() {
  toast.warning('Time is up! Auto-submitting your exam...')
  await doSubmit()
}

async function manualSave() {
  const ok = await autoSave.save(false)
  if (ok) {
    saveStatus.value = 'Saved'
    setTimeout(() => { saveStatus.value = '' }, 2000)
  }
}

onMounted(async () => {
  try {
    const { data } = await api.get('/api/exam/paper')
    store.loadPaper(data.data)
    timer.setRemaining(data.data.record.remaining_seconds)
    timer.start()
    autoSave.start()
    antiCheat.start()
    loaded.value = true

    if (data.data.record.status === 'submitted' || data.data.record.status === 'force_submitted') {
      router.push('/submitted')
      return
    }
  } catch (e) {
    toast.error('Failed to load exam')
    router.push('/login')
  }

  // periodic save status indicator every 30s
  window.addEventListener('beforeunload', beforeUnload)
})

function beforeUnload(e) {
  autoSave.save(false)
}

onUnmounted(() => {
  window.removeEventListener('beforeunload', beforeUnload)
})
</script>

<style scoped>
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
