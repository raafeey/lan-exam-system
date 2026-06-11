<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <div class="flex items-center gap-3">
      <button @click="$router.back()" class="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800">
        <ArrowLeft class="w-5 h-5" />
      </button>
      <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Import Paper from Excel</h1>
    </div>

    <!-- Drop zone -->
    <div v-if="!preview" class="card p-8">
      <div @dragover.prevent @drop.prevent="onDrop"
        class="border-2 border-dashed border-slate-300 dark:border-slate-700 rounded-2xl p-12 text-center hover:border-primary-400 transition-colors">
        <div class="flex items-center justify-center w-16 h-16 bg-primary-50 dark:bg-primary-900/30 rounded-2xl mx-auto mb-4">
          <FileSpreadsheet class="w-8 h-8 text-primary-500" />
        </div>
        <p class="text-slate-700 dark:text-slate-200 font-medium mb-1">Drop your Excel file here</p>
        <p class="text-sm text-slate-400 mb-4">or click to browse (.xlsx)</p>
        <label class="btn-primary inline-flex items-center gap-2 cursor-pointer">
          <Upload class="w-4 h-4" /> Choose File
          <input type="file" accept=".xlsx,.xls" class="hidden" @change="onFile" />
        </label>
      </div>

      <div class="mt-6 p-4 bg-slate-50 dark:bg-slate-800/50 rounded-xl text-sm text-slate-600 dark:text-slate-400">
        <p class="font-semibold mb-2 text-slate-700 dark:text-slate-300">Template Format:</p>
        <ul class="space-y-1 list-disc list-inside">
          <li>Row 1: Paper title</li>
          <li>Row 2: "Duration (minutes)" | value</li>
          <li>Row 3: Headers (No, Type, Content, Option A-D, Answer, Score, Keywords)</li>
          <li>Row 5+: Question data</li>
        </ul>
        <p class="mt-2">A sample is in <code class="font-mono bg-slate-200 dark:bg-slate-700 px-1 rounded">sample-data/paper_template.xlsx</code></p>
      </div>
    </div>

    <!-- Preview -->
    <div v-else class="space-y-4">
      <div class="card p-5">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="font-semibold text-lg text-slate-800 dark:text-white">{{ preview.title }}</h2>
            <p class="text-sm text-slate-500">{{ preview.questions.length }} questions · {{ preview.duration_minutes }} min</p>
          </div>
          <span class="badge bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400">
            <CheckCircle2 class="w-3.5 h-3.5" /> Parsed
          </span>
        </div>
      </div>

      <div class="card overflow-hidden">
        <div class="overflow-x-auto max-h-96">
          <table class="w-full text-sm">
            <thead class="sticky top-0 bg-slate-50 dark:bg-slate-800">
              <tr class="text-left text-slate-500">
                <th class="px-4 py-2 font-medium">#</th>
                <th class="px-4 py-2 font-medium">Type</th>
                <th class="px-4 py-2 font-medium">Content</th>
                <th class="px-4 py-2 font-medium">Answer</th>
                <th class="px-4 py-2 font-medium">Score</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(q, i) in preview.questions" :key="i" class="border-t border-slate-100 dark:border-slate-800">
                <td class="px-4 py-2 text-slate-400">{{ i + 1 }}</td>
                <td class="px-4 py-2"><span class="badge bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{{ typeLabel(q.type) }}</span></td>
                <td class="px-4 py-2 text-slate-700 dark:text-slate-300 max-w-xs truncate">{{ q.content }}</td>
                <td class="px-4 py-2 font-mono text-primary-600 dark:text-primary-400">{{ q.answer || '—' }}</td>
                <td class="px-4 py-2">{{ q.score }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="flex justify-end gap-2">
        <button @click="preview = null" class="btn-secondary">Choose Another</button>
        <button @click="confirmImport" :disabled="importing" class="btn-primary flex items-center gap-2">
          <Check class="w-4 h-4" /> {{ importing ? 'Importing...' : 'Confirm Import' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { toast } from 'vue-sonner'
import { ArrowLeft, FileSpreadsheet, Upload, CheckCircle2, Check } from 'lucide-vue-next'
import api from '../../composables/useApi'

const router = useRouter()
const preview = ref(null)
const importing = ref(false)
let selectedFile = null

const typeLabels = {
  single_choice: 'Single', multiple_choice: 'Multiple', true_false: 'T/F',
  fill_blank: 'Fill', short_answer: 'Short', programming: 'Code',
}
function typeLabel(t) { return typeLabels[t] || t }

function onFile(e) { handleFile(e.target.files[0]) }
function onDrop(e) { handleFile(e.dataTransfer.files[0]) }

async function handleFile(file) {
  if (!file) return
  selectedFile = file
  const formData = new FormData()
  formData.append('file', file)
  try {
    const { data } = await api.post('/api/papers/import/preview', formData)
    preview.value = data.data
  } catch (e) {
    toast.error(e.response?.data?.message || 'Failed to parse file')
  }
}

async function confirmImport() {
  importing.value = true
  const formData = new FormData()
  formData.append('file', selectedFile)
  try {
    const { data } = await api.post('/api/papers/import', formData)
    toast.success(data.message)
    router.push('/papers')
  } catch (e) {
    toast.error(e.response?.data?.message || 'Import failed')
  } finally {
    importing.value = false
  }
}
</script>
