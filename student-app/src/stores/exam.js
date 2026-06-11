import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useExamStore = defineStore('exam', () => {
  const exam = ref(null)
  const questions = ref([])
  const answers = ref({})        // { question_id: answer }
  const marked = ref(new Set())  // marked question ids
  const currentIndex = ref(0)
  const startTime = ref(null)
  const remainingSeconds = ref(0)

  const answeredCount = computed(() =>
    questions.value.filter(q => {
      const a = answers.value[q.id]
      return a !== undefined && a !== null && a !== ''
    }).length
  )
  const totalCount = computed(() => questions.value.length)

  function setAnswer(qid, value) { answers.value[qid] = value }
  function toggleMark(qid) {
    if (marked.value.has(qid)) marked.value.delete(qid)
    else marked.value.add(qid)
  }
  function isAnswered(qid) {
    const a = answers.value[qid]
    return a !== undefined && a !== null && a !== ''
  }

  function loadPaper(data) {
    exam.value = data.exam
    questions.value = data.questions
    startTime.value = data.record.start_time
    currentIndex.value = data.record.last_question_index || 0
    remainingSeconds.value = data.record.remaining_seconds
    // restore saved answers
    data.questions.forEach(q => {
      if (q.saved_answer != null) answers.value[q.id] = q.saved_answer
    })
  }

  function answersPayload() {
    return Object.entries(answers.value).map(([qid, ans]) => ({
      question_id: Number(qid), answer: ans,
    }))
  }

  function reset() {
    exam.value = null
    questions.value = []
    answers.value = {}
    marked.value = new Set()
    currentIndex.value = 0
  }

  return {
    exam, questions, answers, marked, currentIndex, startTime, remainingSeconds,
    answeredCount, totalCount, setAnswer, toggleMark, isAnswered, loadPaper, answersPayload, reset,
  }
})
