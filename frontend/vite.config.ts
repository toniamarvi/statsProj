import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Requests to /api and /media go to the FastAPI backend on port 8000.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://localhost:8000", "/media": "http://localhost:8000" } },
});
