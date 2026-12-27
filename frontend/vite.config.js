import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:1313',
      '/uploads': 'http://localhost:1313',
    }
  },
  build: {
    outDir: 'dist',
  }
})
