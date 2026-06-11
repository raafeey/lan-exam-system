<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Exam Management</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">{{ exams.length }} exams</p>
      </div>
      <router-link to="/exams/create" class="btn-primary flex items-center gap-2">
        <Plus class="w-4 h-4" /> Create Exam
      </router-link>
    </div>

    <div class="space-y-3">
      <div v-for="exam in exams" :key="exam.id" class="card p-5 hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between flex-wrap gap-4">
          <div class="flex items-center gap-4">
            <div class="flex items-center justify-center w-12 h-12 rounded-2xl shrink-0"
              :class="statusBg(exam.status)">
              <component :is="statusIcon(exam.status)" class="w-6 h-6 text-white" />
            </div>
            <div>
              <h3 class="font-semibold text-slate-800 dark:text-white">{{ exam.exam_name }}</h3>
              <div class="flex items-center gap-3 text-sm text-slate-500 mt-0.5">
                <span class="font-mono">{{ exam.paper_id }}</span>
                <span>·</span>
                <span>{{ exam.duration_minutes }} min</span>
                <span>·</span>
                <span>{{ exam.submitted_count }}/{{ exam.record_count }} submitted</span>
              </div>
            </div>
          </div>

          <div class="flex items-center gap-2">
            <span class="badge" :class="statusBadge(exam.status)">{{ statusLabel(exam.status) }}</span>
            <button v-if="exam.status === 'pending'" @click="startExam(exam)" class="btn-primary text-sm">
              <Play class="w-3.5 h-3.5 inline" /> Start
            </button>
            <router-link v-if="exam.status === 'running'" to="/monitor" class="btn-primary text-sm">
              <MonitorCheck class="w-3.5 h-3.5 inline" /> Monitor
            </router-link>
            <button v-if="exam.status === 'running'" @click="endExam(exam)" class="btn-danger text-sm">
              <Square class="w-3.5 h-3.5 inline" /> End
            </button>
            <router-link v-if="exam.status === 'ended'" to="/results" class="btn-secondary text-sm">
              <BarChart3 class="w-3.5 h-3.5 inline" /> Results
            </router-link>
          </div>
        </div>
      </div>

      <div v-if="!exams.length" class="card p-12 text-center text-slate-400">
        <ClipboardList class="w-12 h-12 mx-auto mb-3 opacity-40" />
        <p>No exams yet. Create one to begin.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import { Plus, Play, Square, MonitorCheck, BarChart3, ClipboardList, Clock, Activity, CheckCircle2 } from 'lucide-vue-next'
import api from '../../composables/useApi'

const exams = ref([])

const statusMeta = {
  pending: { label: 'Pending', bg: 'bg-gradient-to-br from-slate-400 to-slate-500', icon: Clock, badge: 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300' },
  running: { label: 'Running', bg: 'bg-gradient-to-br from-green-500 to-emerald-600', icon: Activity, badge: 'bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400' },
  ended: { label: 'Ended', bg: 'bg-gradient-to-br from-blue-500 to-indigo-600', icon: CheckCircle2, badge: 'bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-400' },
}
function statusBg(s) { return statusMeta[s]?.bg || statusMeta.pending.bg }
function statusIcon(s) { return statusMeta[s]?.icon || Clock }
function statusBadge(s) { return statusMeta[s]?.badge || statusMeta.pending.badge }
function statusLabel(s) { return statusMeta[s]?.label || s }

async function fetchExams() {
  const { data } = await api.get('/api/exams')
  exams.value = data.data
}

async function startExam(exam) {
  if (!confirm(`Start "${exam.exam_name}"? Students will be able to log in.`)) return
  try {
    await api.post(`/api/exams/${exam.id}/start`)
    toast.success('Exam started')
    fetchExams()
  } catch (e) { toast.error(e.response?.data?.message || 'Failed') }
}

async function endExam(exam) {
  if (!confirm(`End "${exam.exam_name}"? This triggers auto-grading and forces submission.`)) return
  try {
    await api.post(`/api/exams/${exam.id}/end`)
    toast.success('Exam ended, auto-grading complete')
    fetchExams()
  } catch (e) { toast.error(e.response?.data?.message || 'Failed') }
}

onMounted(fetchExams)
</script>
