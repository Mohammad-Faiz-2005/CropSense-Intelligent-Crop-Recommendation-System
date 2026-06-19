// 
// CropSense  Vite Configuration
// Enables React plugin with automatic JSX runtime
// 

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  server: {
    port: 5173,
    open: false,
    proxy: {
      // Optional: avoids CORS issues in dev by proxying /api calls to backend
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },

  build: {
    outDir: "dist",
    sourcemap: false,
  },

  resolve: {
    alias: {
      "@": "/src",
    },
  },
});