import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../composables/useApi'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('student_token') || '')
  const studentNo = ref(localStorage.getItem('student_no') || '')
  const name = ref(localStorage.getItem('student_name') || '')
  const examRecordId = ref(Number(localStorage.getItem('exam_record_id')) || null)
  const examStatus = ref('')

  async function login(student_no, password) {
    const { data } = await api.post('/api/student/login', { student_no, password })
    const d = data.data
    token.value = d.token
    studentNo.value = d.student_no
    name.value = d.name || ''
    examRecordId.value = d.exam_record_id
    examStatus.value = d.exam_status
    localStorage.setItem('student_token', d.token)
    localStorage.setItem('student_no', d.student_no)
    localStorage.setItem('student_name', d.name || '')
    if (d.exam_record_id) localStorage.setItem('exam_record_id', d.exam_record_id)
    return d
  }

  async function confirmName(newName) {
    const { data } = await api.post('/api/student/confirm-name', {
      student_no: studentNo.value, name: newName, exam_record_id: examRecordId.value,
    })
    name.value = newName
    localStorage.setItem('student_name', newName)
    return data.data
  }

  function logout() {
    token.value = ''
    studentNo.value = ''
    name.value = ''
    examRecordId.value = null
    localStorage.clear()
  }

  return { token, studentNo, name, examRecordId, examStatus, login, confirmName, logout }
})
