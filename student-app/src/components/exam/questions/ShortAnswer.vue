<template>
  <div class="border-2 border-slate-200 rounded-xl overflow-hidden focus-within:border-primary-500 transition-colors">
    <!-- Toolbar -->
    <div v-if="editor" class="flex items-center gap-1 p-2 border-b border-slate-200 bg-slate-50">
      <button @click="editor.chain().focus().toggleBold().run()" type="button"
        class="toolbar-btn" :class="{ 'is-active': editor.isActive('bold') }"><Bold class="w-4 h-4" /></button>
      <button @click="editor.chain().focus().toggleItalic().run()" type="button"
        class="toolbar-btn" :class="{ 'is-active': editor.isActive('italic') }"><Italic class="w-4 h-4" /></button>
      <button @click="editor.chain().focus().toggleBulletList().run()" type="button"
        class="toolbar-btn" :class="{ 'is-active': editor.isActive('bulletList') }"><List class="w-4 h-4" /></button>
      <button @click="editor.chain().focus().toggleOrderedList().run()" type="button"
        class="toolbar-btn" :class="{ 'is-active': editor.isActive('orderedList') }"><ListOrdered class="w-4 h-4" /></button>
      <button @click="editor.chain().focus().toggleCode().run()" type="button"
        class="toolbar-btn" :class="{ 'is-active': editor.isActive('code') }"><Code class="w-4 h-4" /></button>
    </div>
    <editor-content :editor="editor" class="prose-editor" />
  </div>
</template>

<script setup>
import { watch, onBeforeUnmount } from 'vue'
import { useEditor, EditorContent } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import Placeholder from '@tiptap/extension-placeholder'
import { Bold, Italic, List, ListOrdered, Code } from 'lucide-vue-next'

const props = defineProps({ question: Object, modelValue: String })
const emit = defineEmits(['update:modelValue'])

const editor = useEditor({
  content: props.modelValue || '',
  extensions: [StarterKit, Placeholder.configure({ placeholder: 'Write your answer...' })],
  onUpdate: ({ editor }) => emit('update:modelValue', editor.getHTML()),
})

watch(() => props.modelValue, (val) => {
  if (editor.value && val !== editor.value.getHTML()) {
    editor.value.commands.setContent(val || '', false)
  }
})

onBeforeUnmount(() => editor.value?.destroy())
</script>

<style>
.prose-editor .ProseMirror {
  min-height: 160px; padding: 1rem; outline: none; color: #334155;
}
.prose-editor .ProseMirror p.is-editor-empty:first-child::before {
  content: attr(data-placeholder); float: left; color: #94a3b8; pointer-events: none; height: 0;
}
.prose-editor .ProseMirror ul { list-style: disc; padding-left: 1.5rem; }
.prose-editor .ProseMirror ol { list-style: decimal; padding-left: 1.5rem; }
.prose-editor .ProseMirror code { background: #f1f5f9; padding: 0.1rem 0.3rem; border-radius: 4px; font-family: monospace; }
.toolbar-btn { padding: 0.4rem; border-radius: 0.5rem; color: #64748b; }
.toolbar-btn:hover { background: #e2e8f0; }
.toolbar-btn.is-active { background: #6366f1; color: white; }
</style>
