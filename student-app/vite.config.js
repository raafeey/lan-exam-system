import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import monacoEditorPluginModule from 'vite-plugin-monaco-editor'
import { fileURLToPath, URL } from 'node:url'

const monacoEditorPlugin = monacoEditorPluginModule.default || monacoEditorPluginModule

export default defineConfig({
  base: '/student/',
  plugins: [
    vue(),
    monacoEditorPlugin({ languageWorkers: ['editorWorkerService', 'typescript', 'json', 'html', 'css'] }),
  ],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 3001,
    proxy: {
      '/api': { target: 'http://localhost:5000', changeOrigin: true },
      '/socket.io': { target: 'http://localhost:5000', ws: true, changeOrigin: true },
    },
  },
  build: {
    outDir: 'dist',
    chunkSizeWarningLimit: 2000,
  },
})
