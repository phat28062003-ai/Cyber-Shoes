import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/graphql': {
        target: 'http://sdsp-api.simone.vn:8000',
        changeOrigin: true,
      },
    },
  },
});