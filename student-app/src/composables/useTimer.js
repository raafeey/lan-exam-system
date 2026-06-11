import { ref, computed, onUnmounted } from 'vue'

export function useTimer(initialSeconds, onExpire) {
  const remaining = ref(initialSeconds)
  let interval = null

  const formatted = computed(() => {
    const sec = Math.max(0, remaining.value)
    const h = Math.floor(sec / 3600)
    const m = Math.floor((sec % 3600) / 60)
    const s = sec % 60
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  })

  const isWarning = computed(() => remaining.value <= 300 && remaining.value > 0)

  function start() {
    stop()
    interval = setInterval(() => {
      remaining.value--
      if (remaining.value <= 0) {
        stop()
        onExpire?.()
      }
    }, 1000)
  }

  function stop() {
    if (interval) { clearInterval(interval); interval = null }
  }

  function setRemaining(sec) { remaining.value = sec }

  onUnmounted(stop)

  return { remaining, formatted, isWarning, start, stop, setRemaining }
}
