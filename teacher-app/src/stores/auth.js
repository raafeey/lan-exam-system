import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '../composables/useApi'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('teacher_token') || '')
  const teacher = ref(JSON.parse(localStorage.getItem('teacher_info') || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => teacher.value?.role === 'admin')

  async function login(username, password) {
    const { data } = await api.post('/api/teacher/login', { username, password })
    token.value = data.data.token
    teacher.value = data.data.teacher
    localStorage.setItem('teacher_token', token.value)
    localStorage.setItem('teacher_info', JSON.stringify(teacher.value))
    return data
  }

  function logout() {
    token.value = ''
    teacher.value = null
    localStorage.removeItem('teacher_token')
    localStorage.removeItem('teacher_info')
  }

  return { token, teacher, isLoggedIn, isAdmin, login, logout }
})
