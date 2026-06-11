<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Student Management</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">{{ students.length }} students registered</p>
      </div>
      <div class="flex items-center gap-2">
        <label class="btn-secondary cursor-pointer flex items-center gap-2">
          <Upload class="w-4 h-4" /> Import Excel
          <input type="file" accept=".xlsx,.xls" class="hidden" @change="handleImport" />
        </label>
        <button @click="showAdd = true" class="btn-primary flex items-center gap-2">
          <Plus class="w-4 h-4" /> Add Student
        </button>
      </div>
    </div>

    <!-- Search -->
    <div class="card p-4">
      <div class="relative max-w-md">
        <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
        <input v-model="search" @input="debouncedFetch" placeholder="Search by ID or name..." class="input pl-10" />
      </div>
    </div>

    <!-- Table -->
    <div class="card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-slate-200 dark:border-slate-800 text-left text-slate-500 dark:text-slate-400">
              <th class="px-5 py-3 font-medium">Student ID</th>
              <th class="px-5 py-3 font-medium">Name</th>
              <th class="px-5 py-3 font-medium">Class</th>
              <th class="px-5 py-3 font-medium">Created</th>
              <th class="px-5 py-3 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in students" :key="s.student_no"
              class="border-b border-slate-100 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/30 transition-colors">
              <td class="px-5 py-3 font-mono text-slate-700 dark:text-slate-300">{{ s.student_no }}</td>
              <td class="px-5 py-3 font-medium text-slate-800 dark:text-white">{{ s.name || '—' }}</td>
              <td class="px-5 py-3 text-slate-600 dark:text-slate-400">{{ s.class_name || '—' }}</td>
              <td class="px-5 py-3 text-slate-500 dark:text-slate-500">{{ formatDate(s.created_at) }}</td>
              <td class="px-5 py-3">
                <div class="flex items-center justify-end gap-1">
                  <button @click="resetPw(s)" title="Reset password"
                    class="p-2 rounded-lg text-slate-400 hover:text-amber-500 hover:bg-amber-50 dark:hover:bg-amber-900/20 transition-colors">
                    <KeyRound class="w-4 h-4" />
                  </button>
                  <button @click="removeStudent(s)" title="Delete"
                    class="p-2 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors">
                    <Trash2 class="w-4 h-4" />
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="!students.length">
              <td colspan="5" class="px-5 py-12 text-center text-slate-400">
                <Users class="w-10 h-10 mx-auto mb-2 opacity-40" />
                No students found. Import an Excel file or add manually.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add modal -->
    <n-modal v-model:show="showAdd" preset="card" title="Add Student" style="max-width: 420px">
      <div class="space-y-4">
        <div>
          <label class="label">Student ID *</label>
          <input v-model="newStudent.student_no" class="input" placeholder="e.g. 2024100104" />
          <p class="text-xs text-slate-400 mt-1">Password = last 5 digits of student ID</p>
        </div>
        <div>
          <label class="label">Name</label>
          <input v-model="newStudent.name" class="input" placeholder="Full name" />
        </div>
        <div>
          <label class="label">Class</label>
          <input v-model="newStudent.class_name" class="input" placeholder="Class name" />
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button @click="showAdd = false" class="btn-secondary">Cancel</button>
          <button @click="addStudent" class="btn-primary">Create</button>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { NModal } from 'naive-ui'
import { toast } from 'vue-sonner'
import { Upload, Plus, Search, KeyRound, Trash2, Users } from 'lucide-vue-next'
import api from '../composables/useApi'
import { format } from 'date-fns'

const students = ref([])
const search = ref('')
const showAdd = ref(false)
const newStudent = ref({ student_no: '', name: '', class_name: '' })
let debounceTimer = null

async function fetchStudents() {
  const { data } = await api.get('/api/students', { params: { q: search.value } })
  students.value = data.data
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchStudents, 300)
}

async function addStudent() {
  if (!newStudent.value.student_no) { toast.error('Student ID is required'); return }
  try {
    await api.post('/api/students', newStudent.value)
    toast.success('Student created')
    showAdd.value = false
    newStudent.value = { student_no: '', name: '', class_name: '' }
    fetchStudents()
  } catch (e) {
    toast.error(e.response?.data?.message || 'Failed to create')
  }
}

async function handleImport(e) {
  const file = e.target.files[0]
  if (!file) return
  const formData = new FormData()
  formData.append('file', file)
  try {
    const { data } = await api.post('/api/students/import', formData)
    toast.success(data.message)
    fetchStudents()
  } catch (err) {
    toast.error(err.response?.data?.message || 'Import failed')
  }
  e.target.value = ''
}

async function resetPw(s) {
  await api.post(`/api/students/${s.student_no}/reset-password`)
  toast.success(`Password reset for ${s.student_no}`)
}

async function removeStudent(s) {
  if (!confirm(`Delete student ${s.student_no}?`)) return
  await api.delete(`/api/students/${s.student_no}`)
  toast.success('Student deleted')
  fetchStudents()
}

function formatDate(d) {
  return d ? format(new Date(d), 'MMM d, yyyy') : '—'
}

onMounted(fetchStudents)
</script>
