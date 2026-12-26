import { defineConfig } from 'vite'

export default defineConfig({
  // The CSP has no data: font source, so emit every asset as a file.
  build: { assetsInlineLimit: 0 },
  server: {
    proxy: { '/api': 'http://127.0.0.1:8000', '/demo': 'http://127.0.0.1:8000' },
  },
})
