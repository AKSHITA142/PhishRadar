import path from 'path'
import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  // Centralized .env directory at project root
  const rootDir = path.resolve(import.meta.dirname, '..')
  const env = loadEnv(mode, rootDir, '')
  const backendTarget = (env.VITE_API_URL || env.BACKEND_URL || 'http://127.0.0.1:8000').replace(/\/api\/?$/, '')

  return {
    envDir: rootDir,
    plugins: [react()],
    server: {
      port: 5173,
      proxy: {
        '/api': {
          target: backendTarget,
          changeOrigin: true,
        },
      },
    },
  }
})
