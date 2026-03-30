import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3001,      // 使用3001端口，避免与其他前端项目冲突
    host: '0.0.0.0', // 允许外部访问
    proxy: {
      // 代理所有API请求到后端Flask服务器（端口8000）
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/youxuan-shopping': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/market-trade': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/config': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/agents': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      }
    }
  }
})

