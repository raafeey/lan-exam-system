import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useExamStore = defineStore('exam', () => {
  const currentExam = ref(null)
  const monitorData = ref(null)

  function setCurrentExam(exam) { currentExam.value = exam }
  function setMonitorData(data) { monitorData.value = data }

  return { currentExam, monitorData, setCurrentExam, setMonitorData }
})
