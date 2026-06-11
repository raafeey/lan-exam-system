<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Live Monitor</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">
          {{ exam?.exam_name || 'No running exam' }}
          <span v-if="connected" class="badge bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400 ml-2">
            <span class="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></span> Live
          </span>
        </p>
      </div>
      <div v-if="exam" class="flex gap-2">
        <button @click="endExam" class="btn-danger flex items-center gap-2">
          <Square class="w-4 h-4" /> End Exam
        </button>
      </div>
    </div>

    <div v-if="!exam" class="card p-12 text-center text-slate-400">
      <MonitorOff class="w-12 h-12 mx-auto mb-3 opacity-40" />
      <p>No exam is currently running. Start an exam to monitor it here.</p>
    </div>

    <template v-else>
      <!-- Summary cards -->
      <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div v-for="card in summaryCards" :key="card.label" class="card p-4">
          <p class="text-sm text-slate-500 dark:text-slate-400">{{ card.label }}</p>
          <p class="text-2xl font-bold mt-1" :class="card.color">{{ card.value }}</p>
        </div>
      </div>

      <!-- Student table -->
      <div class="card overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-slate-200 dark:border-slate-800 text-left text-slate-500 dark:text-slate-400">
                <th class="px-4 py-3 font-medium">Student</th>
                <th class="px-4 py-3 font-medium">Status</th>
                <th class="px-4 py-3 font-medium">Progress</th>
                <th class="px-4 py-3 font-medium">Remaining</th>
                <th class="px-4 py-3 font-medium">Violations</th>
                <th class="px-4 py-3 font-medium text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in students" :key="s.student_no"
                class="border-b border-slate-100 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/30 transition-colors"
                :class="{ 'bg-red-50/50 dark:bg-red-900/10': s.tab_switch_count >= 3 }">
                <td class="px-4 py-3">
                  <div class="font-medium text-slate-800 dark:text-white">{{ s.student_name || '—' }}</div>
                  <div class="text-xs text-slate-400 font-mono">{{ s.student_no }}</div>
                </td>
                <td class="px-4 py-3">
                  <StatusBadge :status="s.status" />
                </td>
                <td class="px-4 py-3">
                  <div class="flex items-center gap-2">
                    <div class="w-24 h-2 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                      <div class="h-full bg-primary-500 transition-all duration-500"
                        :style="{ width: progressPct(s) + '%' }"></div>
                    </div>
                    <span class="text-xs text-slate-500">{{ s.answered_count }}/{{ s.total_questions }}</span>
                  </div>
                </td>
                <td class="px-4 py-3">
                  <span class="font-mono" :class="s.remaining_seconds < 300 && s.status === 'answering' ? 'text-red-500 font-bold' : 'text-slate-600 dark:text-slate-300'">
                    {{ formatTime(s.remaining_seconds) }}
                  </span>
                </td>
                <td class="px-4 py-3">
                  <ViolationBadge :count="s.tab_switch_count" />
                </td>
                <td class="px-4 py-3 text-right">
                  <button v-if="s.status === 'answering' || s.status === 'logged_in'"
                    @click="forceSubmit(s)"
                    class="text-xs px-3 py-1.5 rounded-lg bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 hover:bg-red-100 transition-colors font-medium">
                    Force Submit
                  </button>
                  <span v-else class="text-xs text-slate-400">—</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { toast } from 'vue-sonner'
import { Square, MonitorOff } from 'lucide-vue-next'
import StatusBadge from '../components/common/StatusBadge.vue'
import ViolationBadge from '../components/monitor/ViolationBadge.vue'
import { useSocket } from '../composables/useSocket'
import api from '../composables/useApi'

const exam = ref(null)
const summary = ref({})
const students = ref([])
const { connected, joinMonitor, leaveMonitor, on, off } = useSocket()
let pollTimer = null

const summaryCards = computed(() => [
  { label: 'Total', value: summary.value.total_students || 0, color: 'text-slate-800 dark:text-white' },
  { label: 'Logged In', value: summary.value.logged_in || 0, color: 'text-amber-500' },
  { label: 'Answering', value: summary.value.answering || 0, color: 'text-green-500' },
  { label: 'Submitted', value: summary.value.submitted || 0, color: 'text-blue-500' },
  { label: 'Not Logged In', value: summary.value.not_logged_in || 0, color: 'text-slate-400' },
])

function progressPct(s) {
  return s.total_questions ? Math.round((s.answered_count / s.total_questions) * 100) : 0
}

function formatTime(sec) {
  if (sec == null) return '—'
  const h = Math.floor(sec / 3600)
  const m = Math.floor((sec % 3600) / 60)
  const s = sec % 60
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

async function fetchMonitor() {
  try {
    const { data } = await api.get('/api/teacher/monitor')
    exam.value = data.data.exam
    summary.value = data.data.summary
    students.value = data.data.students
    if (exam.value) joinMonitor(exam.value.id)
  } catch (e) {
    if (e.response?.status === 404) { exam.value = null }
  }
}

function applyStudentUpdate(payload) {
  const idx = students.value.findIndex(s => s.student_no === payload.student_no)
  if (idx !== -1) {
    students.value[idx] = { ...students.value[idx], ...payload }
  }
  refreshSummary()
}

function refreshSummary() {
  const statuses = students.value.map(s => s.status)
  summary.value = {
    total_students: students.value.length,
    logged_in: statuses.filter(s => ['logged_in', 'answering'].includes(s)).length,
    answering: statuses.filter(s => s === 'answering').length,
    submitted: statuses.filter(s => ['submitted', 'force_submitted'].includes(s)).length,
    not_logged_in: statuses.filter(s => s === 'pending').length,
  }
}

async function forceSubmit(s) {
  if (!confirm(`Force submit ${s.student_name}'s paper?`)) return
  await api.post(`/api/exams/${exam.value.id}/force-submit`, { student_no: s.student_no })
  toast.success(`Force submitted ${s.student_name}`)
  fetchMonitor()
}

async function endExam() {
  if (!confirm('End the exam now? This triggers auto-grading.')) return
  await api.post(`/api/exams/${exam.value.id}/end`)
  toast.success('Exam ended')
  fetchMonitor()
}

onMounted(async () => {
  await fetchMonitor()

  on('student_submitted', (p) => {
    toast.info(`${p.name} submitted their paper`)
    fetchMonitor()
  })
  on('tab_switch_event', (p) => {
    applyStudentUpdate({ student_no: p.student_no, tab_switch_count: p.tab_switch_count })
    if (p.tab_switch_count >= 3) toast.warning(`${p.name} has ${p.tab_switch_count} tab switches!`)
  })
  on('exam_status_change', () => fetchMonitor())

  // Fallback poll every 5s to keep countdowns fresh
  pollTimer = setInterval(fetchMonitor, 5000)
})

onUnmounted(() => {
  clearInterval(pollTimer)
  if (exam.value) leaveMonitor(exam.value.id)
  off('student_submitted')
  off('tab_switch_event')
  off('exam_status_change')
})
</script>
