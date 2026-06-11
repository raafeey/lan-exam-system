<template>
  <div class="card p-4 sticky top-4">
    <h3 class="text-sm font-semibold text-slate-700 mb-3">Questions</h3>
    <div class="grid grid-cols-5 gap-2 mb-4">
      <button v-for="(q, i) in questions" :key="q.id" @click="$emit('jump', i)"
        class="aspect-square rounded-lg text-sm font-semibold flex items-center justify-center transition-all border-2"
        :class="cellClass(q, i)">
        {{ i + 1 }}
      </button>
    </div>

    <!-- Legend -->
    <div class="space-y-1.5 text-xs text-slate-500 border-t border-slate-100 pt-3">
      <div class="flex items-center gap-2"><span class="w-3 h-3 rounded bg-green-500"></span> Answered</div>
      <div class="flex items-center gap-2"><span class="w-3 h-3 rounded bg-slate-200"></span> Unanswered</div>
      <div class="flex items-center gap-2"><span class="w-3 h-3 rounded bg-amber-400"></span> Marked</div>
      <div class="flex items-center gap-2"><span class="w-3 h-3 rounded border-2 border-primary-500"></span> Current</div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  questions: Array, currentIndex: Number,
  isAnswered: Function, isMarked: Function,
})
defineEmits(['jump'])

function cellClass(q, i) {
  const current = i === props.currentIndex
  const answered = props.isAnswered(q.id)
  const marked = props.isMarked(q.id)
  let base = current ? 'border-primary-500 ' : 'border-transparent '
  if (marked) base += 'bg-amber-400 text-white'
  else if (answered) base += 'bg-green-500 text-white'
  else base += 'bg-slate-100 text-slate-500 hover:bg-slate-200'
  return base
}
</script>
