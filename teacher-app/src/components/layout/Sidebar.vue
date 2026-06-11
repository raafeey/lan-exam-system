<template>
  <aside :class="[
    'flex flex-col bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-800 transition-all duration-300 shrink-0',
    collapsed ? 'w-20' : 'w-64'
  ]">
    <!-- Logo -->
    <div class="flex items-center gap-3 h-16 px-5 border-b border-slate-200 dark:border-slate-800">
      <div class="flex items-center justify-center w-9 h-9 bg-gradient-to-br from-primary-500 to-indigo-600 rounded-xl shadow-lg shrink-0">
        <GraduationCap class="w-5 h-5 text-white" />
      </div>
      <span v-if="!collapsed" class="font-bold text-slate-800 dark:text-white truncate">LAN Exam</span>
    </div>

    <!-- Nav -->
    <nav class="flex-1 overflow-y-auto py-4 px-3 space-y-1">
      <template v-for="item in navItems" :key="item.path">
        <router-link
          v-if="!item.adminOnly || isAdmin"
          :to="item.path"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 group"
          :class="isActive(item.path)
            ? 'bg-primary-500 text-white shadow-md shadow-primary-500/30'
            : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800'"
        >
          <component :is="item.icon" class="w-5 h-5 shrink-0" />
          <span v-if="!collapsed" class="truncate">{{ item.label }}</span>
        </router-link>
      </template>
    </nav>

    <!-- Collapse toggle -->
    <button @click="ui.toggleSidebar()"
      class="flex items-center justify-center h-12 border-t border-slate-200 dark:border-slate-800 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition-colors">
      <PanelLeftClose v-if="!collapsed" class="w-5 h-5" />
      <PanelLeftOpen v-else class="w-5 h-5" />
    </button>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  GraduationCap, LayoutDashboard, FileText, ClipboardList, MonitorCheck,
  CheckSquare, BarChart3, Users, UserCog, PanelLeftClose, PanelLeftOpen
} from 'lucide-vue-next'
import { useUiStore } from '../../stores/ui'
import { useAuthStore } from '../../stores/auth'

const ui = useUiStore()
const auth = useAuthStore()
const route = useRoute()
const collapsed = computed(() => ui.sidebarCollapsed)
const isAdmin = computed(() => auth.isAdmin)

const navItems = [
  { path: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/students', label: 'Students', icon: Users },
  { path: '/papers', label: 'Papers', icon: FileText },
  { path: '/exams', label: 'Exams', icon: ClipboardList },
  { path: '/monitor', label: 'Monitor', icon: MonitorCheck },
  { path: '/grading', label: 'Grading', icon: CheckSquare },
  { path: '/results', label: 'Results', icon: BarChart3 },
  { path: '/teachers', label: 'Teachers', icon: UserCog, adminOnly: true },
]

function isActive(path) {
  return route.path === path || route.path.startsWith(path + '/')
}
</script>
