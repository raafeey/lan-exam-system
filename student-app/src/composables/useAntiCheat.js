import { ref, onMounted, onUnmounted } from 'vue'
import api from './useApi'

export function useAntiCheat() {
  const violationCount = ref(0)
  const showWarning = ref(false)
  let active = false

  function reportTabSwitch() {
    api.post('/api/exam/tab-switch').then(({ data }) => {
      violationCount.value = data.data?.tab_switch_count || violationCount.value + 1
    }).catch(() => { violationCount.value++ })
    showWarning.value = true
  }

  function handleVisibilityChange() {
    if (active && document.hidden) reportTabSwitch()
  }

  function handleBlur() {
    // window.blur fires when switching apps/windows
    if (active && document.hasFocus() === false) {
      // small debounce to avoid double-count with visibilitychange
      setTimeout(() => { if (!document.hasFocus() && active) reportTabSwitch() }, 100)
    }
  }

  function handleFullscreenExit() {
    if (active && !document.fullscreenElement) {
      api.post('/api/exam/fullscreen-exit').catch(() => {})
    }
  }

  function dismissWarning() { showWarning.value = false }

  function start() {
    active = true
    document.addEventListener('visibilitychange', handleVisibilityChange)
    window.addEventListener('blur', handleBlur)
    document.addEventListener('fullscreenchange', handleFullscreenExit)
  }

  function stop() {
    active = false
    document.removeEventListener('visibilitychange', handleVisibilityChange)
    window.removeEventListener('blur', handleBlur)
    document.removeEventListener('fullscreenchange', handleFullscreenExit)
  }

  onUnmounted(stop)

  return { violationCount, showWarning, start, stop, dismissWarning }
}
