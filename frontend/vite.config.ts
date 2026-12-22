import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig(({ command }) => ({
  plugins: [react()],
  // Django serves the built files from /static/.
  base: command === "build" ? "/static/" : "/",
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
}));
