<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <!-- Header -->
    <div v-motion-slide-visible-once-bottom>
      <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Welcome back, {{ auth.teacher?.name }} 👋</h1>
      <p class="text-slate-500 dark:text-slate-400 mt-1">Here's an overview of your exam system.</p>
    </div>

    <!-- Stat cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div v-for="(stat, i) in statCards" :key="stat.label"
        v-motion :initial="{ opacity: 0, y: 20 }" :enter="{ opacity: 1, y: 0, transition: { delay: i * 80 } }"
        class="card p-5 hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-slate-500 dark:text-slate-400">{{ stat.label }}</p>
            <p class="text-3xl font-bold text-slate-800 dark:text-white mt-1">{{ stat.value }}</p>
          </div>
          <div :class="['flex items-center justify-center w-12 h-12 rounded-2xl', stat.bg]">
            <component :is="stat.icon" class="w-6 h-6 text-white" />
          </div>
        </div>
      </div>
    </div>

    <!-- Running exam banner -->
    <div v-if="stats.running_exam" v-motion-fade
      class="card p-6 bg-gradient-to-r from-primary-500 to-indigo-600 border-0 text-white relative overflow-hidden">
      <div class="absolute top-0 right-0 w-40 h-40 bg-white/10 rounded-full blur-2xl -mr-10 -mt-10"></div>
      <div class="relative flex items-center justify-between flex-wrap gap-4">
        <div>
          <div class="flex items-center gap-2 text-white/80 text-sm mb-1">
            <span class="w-2 h-2 rounded-full bg-green-300 animate-pulse"></span> Exam in progress
          </div>
          <h2 class="text-xl font-bold">{{ stats.running_exam.exam_name }}</h2>
        </div>
        <router-link to="/monitor" class="bg-white text-primary-600 font-semibold px-5 py-2.5 rounded-xl hover:bg-white/90 transition-colors flex items-center gap-2">
          <MonitorCheck class="w-4 h-4" /> Open Monitor
        </router-link>
      </div>
    </div>

    <!-- Quick actions -->
    <div>
      <h2 class="text-lg font-semibold text-slate-800 dark:text-white mb-3">Quick Actions</h2>
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <router-link v-for="action in quickActions" :key="action.label" :to="action.path"
          class="card p-5 hover:shadow-md hover:-translate-y-0.5 transition-all group">
          <div :class="['flex items-center justify-center w-11 h-11 rounded-xl mb-3 transition-transform group-hover:scale-110', action.bg]">
            <component :is="action.icon" class="w-5 h-5 text-white" />
          </div>
          <p class="font-semibold text-slate-800 dark:text-white">{{ action.label }}</p>
          <p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{{ action.desc }}</p>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Users, FileText, ClipboardList, Activity, MonitorCheck, FilePlus, Upload, PlusCircle } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import api from '../composables/useApi'

const auth = useAuthStore()
const stats = ref({ total_students: 0, total_papers: 0, total_exams: 0, running_exam: null })

const statCards = computed(() => [
  { label: 'Total Students', value: stats.value.total_students, icon: Users, bg: 'bg-gradient-to-br from-blue-500 to-blue-600' },
  { label: 'Papers', value: stats.value.total_papers, icon: FileText, bg: 'bg-gradient-to-br from-purple-500 to-purple-600' },
  { label: 'Exams', value: stats.value.total_exams, icon: ClipboardList, bg: 'bg-gradient-to-br from-amber-500 to-orange-600' },
  { label: 'Status', value: stats.value.running_exam ? 'Live' : 'Idle', icon: Activity, bg: 'bg-gradient-to-br from-green-500 to-emerald-600' },
])

const quickActions = [
  { label: 'Create Paper', desc: 'Build a new exam paper', path: '/papers/create', icon: FilePlus, bg: 'bg-primary-500' },
  { label: 'Import Paper', desc: 'Upload from Excel', path: '/papers/import', icon: Upload, bg: 'bg-purple-500' },
  { label: 'New Exam', desc: 'Schedule an exam', path: '/exams/create', icon: PlusCircle, bg: 'bg-amber-500' },
  { label: 'Import Students', desc: 'Batch add accounts', path: '/students', icon: Users, bg: 'bg-blue-500' },
]

onMounted(async () => {
  try {
    const { data } = await api.get('/api/teacher/stats')
    stats.value = data.data
  } catch (e) { /* ignore */ }
})
</script>
