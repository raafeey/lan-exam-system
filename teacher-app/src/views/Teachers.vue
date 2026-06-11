<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Teacher Accounts</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">Manage teacher logins and roles</p>
      </div>
      <button v-if="auth.isAdmin" @click="showAdd = true" class="btn-primary flex items-center gap-2">
        <Plus class="w-4 h-4" /> Add Teacher
      </button>
    </div>

    <!-- My account -->
    <div class="card p-5">
      <h2 class="font-semibold text-slate-800 dark:text-white mb-4">Change My Password</h2>
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
        <input v-model="pw.old_password" type="password" placeholder="Current password" class="input" />
        <input v-model="pw.new_password" type="password" placeholder="New password" class="input" />
        <button @click="changePw" class="btn-secondary">Update Password</button>
      </div>
    </div>

    <!-- Teacher list (admin only) -->
    <div v-if="auth.isAdmin" class="card overflow-hidden">
      <table class="w-full text-sm">
        <thead>
          <tr class="border-b border-slate-200 dark:border-slate-800 text-left text-slate-500 dark:text-slate-400">
            <th class="px-5 py-3 font-medium">Username</th>
            <th class="px-5 py-3 font-medium">Name</th>
            <th class="px-5 py-3 font-medium">Role</th>
            <th class="px-5 py-3 font-medium text-right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="t in teachers" :key="t.id" class="border-b border-slate-100 dark:border-slate-800/50">
            <td class="px-5 py-3 font-mono text-slate-700 dark:text-slate-300">{{ t.username }}</td>
            <td class="px-5 py-3 font-medium text-slate-800 dark:text-white">{{ t.name }}</td>
            <td class="px-5 py-3">
              <span class="badge" :class="t.role === 'admin' ? 'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-400' : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'">
                {{ t.role }}
              </span>
            </td>
            <td class="px-5 py-3 text-right">
              <button @click="removeTeacher(t)" class="p-2 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20">
                <Trash2 class="w-4 h-4" />
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <n-modal v-model:show="showAdd" preset="card" title="Add Teacher" style="max-width: 420px">
      <div class="space-y-4">
        <div><label class="label">Username *</label><input v-model="newTeacher.username" class="input" /></div>
        <div><label class="label">Name</label><input v-model="newTeacher.name" class="input" /></div>
        <div><label class="label">Password</label><input v-model="newTeacher.password" type="password" class="input" placeholder="Default: teacher123" /></div>
        <div>
          <label class="label">Role</label>
          <select v-model="newTeacher.role" class="input">
            <option value="teacher">Teacher</option>
            <option value="admin">Admin</option>
          </select>
        </div>
        <div class="flex justify-end gap-2 pt-2">
          <button @click="showAdd = false" class="btn-secondary">Cancel</button>
          <button @click="addTeacher" class="btn-primary">Create</button>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { NModal } from 'naive-ui'
import { toast } from 'vue-sonner'
import { Plus, Trash2 } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import api from '../composables/useApi'

const auth = useAuthStore()
const teachers = ref([])
const showAdd = ref(false)
const newTeacher = ref({ username: '', name: '', password: '', role: 'teacher' })
const pw = ref({ old_password: '', new_password: '' })

async function fetchTeachers() {
  if (!auth.isAdmin) return
  const { data } = await api.get('/api/teachers')
  teachers.value = data.data
}

async function addTeacher() {
  if (!newTeacher.value.username) { toast.error('Username required'); return }
  try {
    await api.post('/api/teachers', newTeacher.value)
    toast.success('Teacher created')
    showAdd.value = false
    newTeacher.value = { username: '', name: '', password: '', role: 'teacher' }
    fetchTeachers()
  } catch (e) { toast.error(e.response?.data?.message || 'Failed') }
}

async function removeTeacher(t) {
  if (!confirm(`Delete teacher ${t.username}?`)) return
  try {
    await api.delete(`/api/teachers/${t.id}`)
    toast.success('Teacher deleted')
    fetchTeachers()
  } catch (e) { toast.error(e.response?.data?.message || 'Failed') }
}

async function changePw() {
  if (!pw.value.old_password || !pw.value.new_password) { toast.error('Fill both fields'); return }
  try {
    await api.post('/api/teacher/change-password', pw.value)
    toast.success('Password changed')
    pw.value = { old_password: '', new_password: '' }
  } catch (e) { toast.error(e.response?.data?.message || 'Failed') }
}

onMounted(fetchTeachers)
</script>
