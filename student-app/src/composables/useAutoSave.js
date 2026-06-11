import { onUnmounted } from 'vue'
import api from './useApi'

export function useAutoSave(getPayload, intervalMs = 30000) {
  let timer = null
  let lastSaved = ''

  async function save(silent = true) {
    const payload = getPayload()
    const serialized = JSON.stringify(payload)
    if (silent && serialized === lastSaved) return  // no change since last save
    try {
      await api.post('/api/exam/auto-save', payload)
      lastSaved = serialized
      return true
    } catch (e) {
      return false
    }
  }

  function start() {
    stop()
    timer = setInterval(() => save(true), intervalMs)
  }

  function stop() {
    if (timer) { clearInterval(timer); timer = null }
  }

  onUnmounted(stop)

  return { save, start, stop }
}
