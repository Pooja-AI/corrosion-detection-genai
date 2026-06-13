import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// All dynamic settings (dev server port, API proxy target, etc.) come from
// environment variables so nothing is hardcoded. See `.env.example`.
//   VITE_PORT     - dev server port (default 5173)
//   VITE_API_URL  - backend API base URL (default http://localhost:8000)
export default defineConfig({
  plugins: [react()],
  server: {
    port: Number(process.env.VITE_PORT) || 5173,
    host: true,
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/setupTests.js",
  },
});
