const {defineConfig, devices} = require('@playwright/test');
module.exports = defineConfig({
  testDir: './tests', timeout: 30000, retries: 0, workers: 1,
  reporter: 'list',
  use: {baseURL: 'http://127.0.0.1:18765', trace: 'off', screenshot: 'off', video: 'off'},
  projects: process.platform === 'win32' ? [
    {name: 'chrome', use: {...devices['Desktop Chrome'], channel: 'chrome'}},
    {name: 'edge', use: {...devices['Desktop Edge'], channel: 'msedge'}}
  ] : [
    {name: 'chromium', use: {...devices['Desktop Chrome']}},
    {name: 'firefox', use: {...devices['Desktop Firefox']}}
  ],
  webServer: {command: 'node server.cjs', url: 'http://127.0.0.1:18765/', reuseExistingServer: false, timeout: 15000}
});
