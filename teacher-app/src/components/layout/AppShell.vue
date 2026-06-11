<template>
  <div class="flex h-screen overflow-hidden bg-slate-50 dark:bg-slate-950">
    <Sidebar />
    <div class="flex flex-col flex-1 min-w-0 overflow-hidden">
      <TopBar />
      <main class="flex-1 overflow-y-auto p-6">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import Sidebar from './Sidebar.vue'
import TopBar from './TopBar.vue'
</script>
