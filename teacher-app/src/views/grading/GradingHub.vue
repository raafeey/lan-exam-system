<template>
  <div class="max-w-6xl mx-auto space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Grading</h1>
      <p class="text-slate-500 dark:text-slate-400 mt-1">Select an exam, then grade students' subjective answers</p>
    </div>

    <!-- Exam selector -->
    <div class="card p-5">
      <label class="label">Select Exam</label>
      <select v-model="selectedExamId" @change="fetchRecords" class="input max-w-md">
        <option value="" disabled>Choose an exam...</option>
        <option v-for="e in exams" :key="e.id" :value="e.id">
          {{ e.exam_name }} ({{ statusLabel(e.status) }})
        </option>
      </select>
    </div>

    <!-- Student records -->
    <div v-if="selectedExamId" class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-slate-200 dark:border-slate-800 text-left text-slate-500 dark:text-slate-400">
              <th class="px-5 py-3 font-medium">Student</th>
              <th class="px-5 py-3 font-medium">Status</th>
              <th class="px-5 py-3 font-medium">Objective</th>
              <th class="px-5 py-3 font-medium">Subjective</th>
              <th class="px-5 py-3 font-medium">Total</th>
              <th class="px-5 py-3 font-medium">Graded</th>
              <th class="px-5 py-3 font-medium text-right">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in records" :key="r.record_id"
              class="border-b border-slate-100 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/30 transition-colors">
              <td class="px-5 py-3">
                <div class="font-medium text-slate-800 dark:text-white">{{ r.student_name }}</div>
                <div class="text-xs text-slate-400 font-mono">{{ r.student_no }}</div>
              </td>
              <td class="px-5 py-3"><StatusBadge :status="r.status" /></td>
              <td class="px-5 py-3 text-slate-600 dark:text-slate-300">{{ r.objective_score }}</td>
              <td class="px-5 py-3 text-slate-600 dark:text-slate-300">{{ r.subjective_score }}</td>
              <td class="px-5 py-3 font-bold text-slate-800 dark:text-white">{{ r.total_score }}</td>
              <td class="px-5 py-3">
                <span v-if="r.is_graded" class="badge bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400">
                  <Check class="w-3 h-3" /> Done
                </span>
                <span v-else class="badge bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400">Pending</span>
              </td>
              <td class="px-5 py-3 text-right">
                <router-link :to="`/grading/${r.record_id}`" class="btn-primary text-xs">
                  Grade
                </router-link>
              </td>
            </tr>
            <tr v-if="!records.length">
              <td colspan="7" class="px-5 py-12 text-center text-slate-400">No submissions to grade yet.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Check } from 'lucide-vue-next'
import StatusBadge from '../../components/common/StatusBadge.vue'
import api from '../../composables/useApi'

const exams = ref([])
const selectedExamId = ref('')
const records = ref([])

function statusLabel(s) { return { pending: 'Pending', running: 'Running', ended: 'Ended' }[s] || s }

async function fetchRecords() {
  if (!selectedExamId.value) return
  const { data } = await api.get('/api/teacher/results', { params: { exam_id: selectedExamId.value } })
  records.value = data.data.records.filter(r => ['submitted', 'force_submitted'].includes(r.status))
}

onMounted(async () => {
  const { data } = await api.get('/api/exams')
  exams.value = data.data
  const ended = exams.value.find(e => e.status === 'ended')
  if (ended) { selectedExamId.value = ended.id; fetchRecords() }
})
</script>
