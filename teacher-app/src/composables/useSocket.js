import { ref, onUnmounted } from 'vue'
import { io } from 'socket.io-client'

let socket = null

export function useSocket() {
  const connected = ref(false)

  function connect() {
    if (socket?.connected) return
    socket = io(import.meta.env.VITE_SOCKET_URL || window.location.origin, {
      transports: ['websocket', 'polling'],
    })
    socket.on('connect', () => { connected.value = true })
    socket.on('disconnect', () => { connected.value = false })
  }

  function joinMonitor(examId) {
    if (!socket) connect()
    socket.emit('join_monitor', { exam_id: examId })
  }

  function leaveMonitor(examId) {
    socket?.emit('leave_monitor', { exam_id: examId })
  }

  function on(event, handler) {
    if (!socket) connect()
    socket.on(event, handler)
  }

  function off(event, handler) {
    socket?.off(event, handler)
  }

  onUnmounted(() => {
    // Don't disconnect on unmount — keep socket alive
  })

  return { connected, connect, joinMonitor, leaveMonitor, on, off }
}
