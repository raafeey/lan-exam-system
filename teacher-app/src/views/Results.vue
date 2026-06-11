<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Results</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">View scores and statistics</p>
      </div>
      <div v-if="selectedExamId" class="flex gap-2">
        <button @click="exportFile('export')" class="btn-secondary flex items-center gap-2">
          <FileSpreadsheet class="w-4 h-4" /> Excel
        </button>
        <button @click="exportFile('export-pdf')" class="btn-secondary flex items-center gap-2">
          <FileText class="w-4 h-4" /> PDF
        </button>
      </div>
    </div>

    <div class="card p-5">
      <label class="label">Select Exam</label>
      <select v-model="selectedExamId" @change="fetchResults" class="input max-w-md">
        <option value="" disabled>Choose an exam...</option>
        <option v-for="e in exams" :key="e.id" :value="e.id">{{ e.exam_name }}</option>
      </select>
    </div>

    <template v-if="selectedExamId && records.length">
      <!-- Stats -->
      <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
        <div class="card p-4"><p class="text-sm text-slate-500">Submissions</p><p class="text-2xl font-bold text-slate-800 dark:text-white mt-1">{{ stats.count || 0 }}</p></div>
        <div class="card p-4"><p class="text-sm text-slate-500">Average</p><p class="text-2xl font-bold text-primary-500 mt-1">{{ stats.average || 0 }}</p></div>
        <div class="card p-4"><p class="text-sm text-slate-500">Highest</p><p class="text-2xl font-bold text-green-500 mt-1">{{ stats.highest || 0 }}</p></div>
        <div class="card p-4"><p class="text-sm text-slate-500">Lowest</p><p class="text-2xl font-bold text-red-500 mt-1">{{ stats.lowest || 0 }}</p></div>
        <div class="card p-4"><p class="text-sm text-slate-500">Pass Rate</p><p class="text-2xl font-bold text-blue-500 mt-1">{{ stats.pass_rate || 0 }}%</p></div>
      </div>

      <!-- Charts -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div class="card p-5">
          <h3 class="font-semibold text-slate-800 dark:text-white mb-2">Score Distribution</h3>
          <ScoreDistribution :scores="submittedScores" :max-score="Number(exam?.total_score || 100)" />
        </div>
        <div class="card p-5">
          <h3 class="font-semibold text-slate-800 dark:text-white mb-2">Pass Rate</h3>
          <PassRateDonut :passed="passedCount" :failed="failedCount" />
        </div>
      </div>

      <!-- Table -->
      <div class="card overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="border-b border-slate-200 dark:border-slate-800 text-left text-slate-500 dark:text-slate-400">
                <th class="px-5 py-3 font-medium cursor-pointer" @click="sortBy('student_no')">Student ID</th>
                <th class="px-5 py-3 font-medium">Name</th>
                <th class="px-5 py-3 font-medium">Class</th>
                <th class="px-5 py-3 font-medium cursor-pointer" @click="sortBy('objective_score')">Objective</th>
                <th class="px-5 py-3 font-medium">Subjective</th>
                <th class="px-5 py-3 font-medium cursor-pointer" @click="sortBy('total_score')">Total ↕</th>
                <th class="px-5 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in sortedRecords" :key="r.record_id"
                class="border-b border-slate-100 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/30 transition-colors">
                <td class="px-5 py-3 font-mono text-slate-700 dark:text-slate-300">{{ r.student_no }}</td>
                <td class="px-5 py-3 font-medium text-slate-800 dark:text-white">{{ r.student_name }}</td>
                <td class="px-5 py-3 text-slate-500">{{ r.class_name || '—' }}</td>
                <td class="px-5 py-3 text-slate-600 dark:text-slate-300">{{ r.objective_score }}</td>
                <td class="px-5 py-3 text-slate-600 dark:text-slate-300">{{ r.subjective_score }}</td>
                <td class="px-5 py-3 font-bold text-slate-800 dark:text-white">{{ r.total_score }}</td>
                <td class="px-5 py-3"><StatusBadge :status="r.status" /></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <div v-else-if="selectedExamId" class="card p-12 text-center text-slate-400">
      <BarChart3 class="w-12 h-12 mx-auto mb-3 opacity-40" />
      <p>No results for this exam yet.</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { toast } from 'vue-sonner'
import { FileSpreadsheet, FileText, BarChart3 } from 'lucide-vue-next'
import StatusBadge from '../components/common/StatusBadge.vue'
import ScoreDistribution from '../components/charts/ScoreDistribution.vue'
import PassRateDonut from '../components/charts/PassRateDonut.vue'
import api from '../composables/useApi'

const exams = ref([])
const selectedExamId = ref('')
const exam = ref(null)
const records = ref([])
const stats = ref({})
const sortKey = ref('total_score')
const sortAsc = ref(false)

const submittedRecords = computed(() => records.value.filter(r => ['submitted', 'force_submitted'].includes(r.status)))
const submittedScores = computed(() => submittedRecords.value.map(r => r.total_score))
const passThreshold = computed(() => Number(exam.value?.total_score || 100) * 0.6)
const passedCount = computed(() => submittedScores.value.filter(s => s >= passThreshold.value).length)
const failedCount = computed(() => submittedScores.value.length - passedCount.value)

const sortedRecords = computed(() => {
  return [...records.value].sort((a, b) => {
    const av = a[sortKey.value], bv = b[sortKey.value]
    const cmp = typeof av === 'string' ? av.localeCompare(bv) : av - bv
    return sortAsc.value ? cmp : -cmp
  })
})

function sortBy(key) {
  if (sortKey.value === key) sortAsc.value = !sortAsc.value
  else { sortKey.value = key; sortAsc.value = false }
}

async function fetchResults() {
  if (!selectedExamId.value) return
  const { data } = await api.get('/api/teacher/results', { params: { exam_id: selectedExamId.value } })
  exam.value = data.data.exam
  records.value = data.data.records
  stats.value = data.data.stats
}

async function exportFile(type) {
  try {
    const res = await api.get(`/api/teacher/results/${selectedExamId.value}/${type}`, { responseType: 'blob' })
    const ext = type === 'export-pdf' ? 'pdf' : 'xlsx'
    const url = URL.createObjectURL(res.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `results_${selectedExamId.value}.${ext}`
    a.click()
    URL.revokeObjectURL(url)
    toast.success(`Exported ${ext.toUpperCase()}`)
  } catch (e) {
    toast.error('Export failed')
  }
}

onMounted(async () => {
  const { data } = await api.get('/api/exams')
  exams.value = data.data
  const ended = exams.value.find(e => e.status === 'ended')
  if (ended) { selectedExamId.value = ended.id; fetchResults() }
})
</script>
