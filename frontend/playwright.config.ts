import { defineConfig, devices } from '@playwright/test'

const address = 'http://127.0.0.1:18082'
const browserPath = process.env.PLAYWRIGHT_EXECUTABLE_PATH

export default defineConfig({
  testDir: 'tests',
  workers: 1,
  timeout: 30_000,
  reporter: 'list',
  use: {
    baseURL: address,
    testIdAttribute: 'data-demo',
    trace: 'retain-on-failure',
    launchOptions: browserPath ? { executablePath: browserPath } : {},
  },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1440, height: 850 } } },
    {
      name: 'phone-360',
      use: { ...devices['Pixel 7'], viewport: { width: 360, height: 800 }, deviceScaleFactor: 1 },
    },
  ],
  webServer: {
    command: 'cd .. && env -u VIRTUAL_ENV SIGNALKEPT_DB=:memory: GEMINI_API_KEY= .venv/bin/python -m uvicorn signalkept.web.app:app --host 127.0.0.1 --port 18082 --no-access-log',
    url: `${address}/readyz`,
    reuseExistingServer: false,
    timeout: 30_000,
  },
})
