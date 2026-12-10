import {defineConfig} from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  testMatch: '**/*.pw.ts',
  workers: 1,
  outputDir: '.evidence/results',
  reporter: [['list'], ['html', {outputFolder: '.evidence/report', open: 'never'}]],
  snapshotPathTemplate: '{testDir}/reference/{arg}{ext}',
  use: {
    baseURL: 'http://127.0.0.1:4174',
    locale: 'zh-TW',
    timezoneId: 'Asia/Taipei',
    reducedMotion: 'reduce',
    trace: 'retain-on-failure',
    // Same software text rasterization for both paired checkouts; no pixel tolerance change.
    launchOptions: {executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE,
      args: ['--disable-lcd-text','--disable-font-subpixel-positioning','--font-render-hinting=none']},
  },
  webServer: {
    command: 'node node_modules/vite/bin/vite.js --port 4174 --strictPort',
    cwd: process.env.SHELTER_VISUAL_FRONTEND || process.cwd(),
    env: {VITE_SHELTER_DEMO: 'false', VITE_API_URL: ''},
    url: 'http://127.0.0.1:4174',
    reuseExistingServer: false,
  },
});
