<template>
  <header class="flex items-center justify-between h-16 px-6 bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 shrink-0">
    <!-- Breadcrumb -->
    <div class="flex items-center gap-2 text-sm">
      <span class="font-semibold text-slate-800 dark:text-white capitalize">{{ pageTitle }}</span>
      <span v-if="serverStatus" class="badge bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400 ml-3">
        <span class="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse"></span>
        Server Online
      </span>
    </div>

    <!-- Right actions -->
    <div class="flex items-center gap-2">
      <!-- Server IP -->
      <div v-if="localIp" class="hidden md:flex items-center gap-2 px-3 py-1.5 bg-slate-100 dark:bg-slate-800 rounded-xl text-xs text-slate-600 dark:text-slate-400">
        <Wifi class="w-3.5 h-3.5" />
        <span class="font-mono">{{ localIp }}:5000</span>
      </div>

      <!-- Theme toggle -->
      <button @click="ui.toggleDark()"
        class="flex items-center justify-center w-10 h-10 rounded-xl text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
        <Sun v-if="ui.isDark" class="w-5 h-5" />
        <Moon v-else class="w-5 h-5" />
      </button>

      <!-- User menu -->
      <n-dropdown :options="userMenuOptions" @select="handleUserMenu" trigger="click">
        <button class="flex items-center gap-2 pl-2 pr-3 py-1.5 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
          <div class="flex items-center justify-center w-8 h-8 bg-gradient-to-br from-primary-500 to-indigo-600 rounded-full text-white text-sm font-semibold">
            {{ initials }}
          </div>
          <span class="hidden sm:block text-sm font-medium text-slate-700 dark:text-slate-200">{{ auth.teacher?.name }}</span>
          <ChevronDown class="w-4 h-4 text-slate-400" />
        </button>
      </n-dropdown>
    </div>
  </header>
</template>

<script setup>
import { computed, ref, onMounted, h } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { NDropdown } from 'naive-ui'
import { Sun, Moon, ChevronDown, Wifi, LogOut, KeyRound } from 'lucide-vue-next'
import { useUiStore } from '../../stores/ui'
import { useAuthStore } from '../../stores/auth'
import api from '../../composables/useApi'

const ui = useUiStore()
const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const localIp = ref('')
const serverStatus = ref(true)

const pageTitle = computed(() => {
  const seg = route.path.split('/')[1] || 'dashboard'
  return seg
})

const initials = computed(() => {
  const name = auth.teacher?.name || 'User'
  return name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
})

const renderIcon = (icon) => () => h(icon, { class: 'w-4 h-4' })
const userMenuOptions = [
  { label: 'Change Password', key: 'password', icon: renderIcon(KeyRound) },
  { type: 'divider', key: 'd1' },
  { label: 'Logout', key: 'logout', icon: renderIcon(LogOut) },
]

function handleUserMenu(key) {
  if (key === 'logout') {
    auth.logout()
    router.push('/login')
  } else if (key === 'password') {
    router.push('/teachers')
  }
}

onMounted(async () => {
  try {
    const { data } = await api.get('/api/status')
    localIp.value = data.data.local_ip
    serverStatus.value = true
  } catch {
    serverStatus.value = false
  }
})
</script>
