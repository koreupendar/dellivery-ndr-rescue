import { defineConfig } from "@playwright/test";
import { resolve } from "node:path";
const isWindows = process.platform === "win32";
const py = isWindows ? "..\\.venv\\Scripts\\python.exe" : "python";
const baseURL = process.env.TEST_URL || "http://127.0.0.1:4173";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 60000,
  expect: { timeout: 12000 },
  reporter: "list",
  use: { baseURL, viewport: { width: 1440, height: 995 }, trace: "off" },
  webServer: process.env.TEST_URL
    ? undefined
    : [
        {
          command: py + " -m uvicorn app.main:app --port 8000 --no-access-log",
          cwd: "../backend",
          url: "http://127.0.0.1:8000/health",
          timeout: 45000,
          env: {
            APP_MODE: "test",
            DATABASE_URL:
              "sqlite:///" +
              resolve("../e2e-" + Date.now() + ".db").replaceAll("\\", "/"),
            ENABLE_EVAL_HOOKS: "false",
            LLM_APPROVED: "",
            WORKER: "false",
          },
        },
        {
          command: "npm run preview -- --host 127.0.0.1",
          url: baseURL,
          timeout: 30000,
        },
      ],
});
