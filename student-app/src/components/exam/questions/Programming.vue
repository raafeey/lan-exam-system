<template>
  <div>
    <div class="flex items-center justify-between mb-2">
      <select v-model="language" class="input !w-auto !py-1.5 text-sm">
        <option value="python">Python</option>
        <option value="javascript">JavaScript</option>
        <option value="java">Java</option>
        <option value="cpp">C++</option>
        <option value="c">C</option>
        <option value="csharp">C#</option>
        <option value="sql">SQL</option>
      </select>
      <span class="text-xs text-slate-400">Syntax highlighting enabled</span>
    </div>
    <div ref="editorEl" class="border-2 border-slate-200 rounded-xl overflow-hidden" style="height: 320px"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import * as monaco from 'monaco-editor'
import api from '../../../composables/useApi'

const props = defineProps({ question: Object, modelValue: String })
const emit = defineEmits(['update:modelValue'])

const editorEl = ref(null)
const language = ref('python')
let editor = null

onMounted(() => {
  editor = monaco.editor.create(editorEl.value, {
    value: props.modelValue || '',
    language: language.value,
    theme: 'vs',
    fontSize: 14,
    minimap: { enabled: false },
    scrollBeyondLastLine: false,
    automaticLayout: true,
    tabSize: 4,
  })

  editor.onDidChangeModelContent(() => {
    emit('update:modelValue', editor.getValue())
  })

  // Detect paste for anti-cheat
  editor.onDidPaste(() => {
    api.post('/api/exam/paste-detected').catch(() => {})
  })
})

watch(language, (lang) => {
  if (editor) monaco.editor.setModelLanguage(editor.getModel(), lang)
})

watch(() => props.modelValue, (val) => {
  if (editor && val !== editor.getValue()) editor.setValue(val || '')
})

onBeforeUnmount(() => editor?.dispose())
</script>
