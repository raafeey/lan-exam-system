<template>
  <div class="max-w-7xl mx-auto space-y-6">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-bold text-slate-800 dark:text-white">Paper Management</h1>
        <p class="text-slate-500 dark:text-slate-400 mt-1">{{ papers.length }} papers</p>
      </div>
      <div class="flex gap-2">
        <router-link to="/papers/import" class="btn-secondary flex items-center gap-2">
          <Upload class="w-4 h-4" /> Import
        </router-link>
        <router-link to="/papers/create" class="btn-primary flex items-center gap-2">
          <Plus class="w-4 h-4" /> Create Paper
        </router-link>
      </div>
    </div>

    <div class="card p-4">
      <div class="relative max-w-md">
        <Search class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
        <input v-model="search" @input="debouncedFetch" placeholder="Search papers..." class="input pl-10" />
      </div>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-for="(p, i) in papers" :key="p.paper_id"
        v-motion :initial="{ opacity: 0, y: 16 }" :enter="{ opacity: 1, y: 0, transition: { delay: i * 50 } }"
        class="card p-5 hover:shadow-md transition-all flex flex-col">
        <div class="flex items-start justify-between mb-3">
          <div class="flex items-center justify-center w-10 h-10 bg-primary-50 dark:bg-primary-900/30 rounded-xl">
            <FileText class="w-5 h-5 text-primary-500" />
          </div>
          <n-dropdown :options="cardMenu" @select="(k) => handleMenu(k, p)" trigger="click">
            <button class="p-1.5 rounded-lg text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800">
              <MoreVertical class="w-4 h-4" />
            </button>
          </n-dropdown>
        </div>
        <h3 class="font-semibold text-slate-800 dark:text-white line-clamp-2 mb-1">{{ p.title }}</h3>
        <p class="text-xs text-slate-400 font-mono mb-3">{{ p.paper_id }}</p>
        <div class="flex items-center gap-3 text-sm text-slate-500 dark:text-slate-400 mt-auto pt-3 border-t border-slate-100 dark:border-slate-800">
          <span class="flex items-center gap-1"><ListChecks class="w-4 h-4" /> {{ p.question_count }} Q</span>
          <span class="flex items-center gap-1"><Award class="w-4 h-4" /> {{ p.total_score }} pts</span>
          <span class="flex items-center gap-1"><Clock class="w-4 h-4" /> {{ p.duration_minutes }}m</span>
        </div>
      </div>

      <div v-if="!papers.length" class="col-span-full card p-12 text-center text-slate-400">
        <FileText class="w-12 h-12 mx-auto mb-3 opacity-40" />
        <p>No papers yet. Create or import one to get started.</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, h } from 'vue'
import { useRouter } from 'vue-router'
import { NDropdown } from 'naive-ui'
import { toast } from 'vue-sonner'
import { FileText, Plus, Upload, Search, MoreVertical, ListChecks, Award, Clock, Eye, Pencil, Copy, Trash2 } from 'lucide-vue-next'
import api from '../../composables/useApi'

const router = useRouter()
const papers = ref([])
const search = ref('')
let debounceTimer = null

const renderIcon = (icon) => () => h(icon, { class: 'w-4 h-4' })
const cardMenu = [
  { label: 'Preview', key: 'preview', icon: renderIcon(Eye) },
  { label: 'Edit', key: 'edit', icon: renderIcon(Pencil) },
  { label: 'Clone', key: 'clone', icon: renderIcon(Copy) },
  { type: 'divider', key: 'd' },
  { label: 'Delete', key: 'delete', icon: renderIcon(Trash2) },
]

async function fetchPapers() {
  const { data } = await api.get('/api/papers', { params: { q: search.value } })
  papers.value = data.data
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchPapers, 300)
}

async function handleMenu(key, p) {
  if (key === 'preview') router.push(`/papers/${p.paper_id}`)
  else if (key === 'edit') router.push(`/papers/${p.paper_id}/edit`)
  else if (key === 'clone') {
    await api.post(`/api/papers/${p.paper_id}/clone`)
    toast.success('Paper cloned')
    fetchPapers()
  } else if (key === 'delete') {
    if (!confirm(`Delete "${p.title}"?`)) return
    await api.delete(`/api/papers/${p.paper_id}`)
    toast.success('Paper deleted')
    fetchPapers()
  }
}

onMounted(fetchPapers)
</script>
