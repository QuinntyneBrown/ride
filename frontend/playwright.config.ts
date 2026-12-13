import { availableParallelism } from 'node:os';
import { defineConfig, devices } from '@playwright/test';

// E2E_PORT moves the spec servers when another checkout already serves 4300 (and 4301).
// Only verify supplies both builds. Always start our own servers for those
// bytes, even when a different checkout already owns the default ports.
const prebuilt = process.env['VERIFY_PREBUILT'] === '1';
const filter = prebuilt && process.env['VERIFY_GREP'];
const port = Number(process.env['E2E_PORT'] ?? 4300);
const developmentPort = port + 1;

// Behaviour specs only, Chromium only, never retried (AGENTS.md). e2e/fixtures/test.ts fails a spec on a page error,
// a request off localhost, an unanswered backend or hub request, or an unexpected Bluetooth call.
// On macOS the headless shell defaults to SwiftShader. Select ANGLE’s native Metal
// backend for real race renders and keep all tests on the same Chromium shell.
const metal = !process.env['CI'] && process.platform === 'darwin';
const worldSpecs = [
  '**/race-world*.spec.ts',
  '**/race-course.spec.ts',
  '**/class-world-start.spec.ts',
  '**/race-scenery.spec.ts',
  '**/blue-mountains-sound.spec.ts',
  '**/lee-valley-sound.spec.ts',
  '**/valais-pasture-sound.spec.ts',
  '**/race-effort.spec.ts',
  '**/pursuit-timing.spec.ts',
  '**/coastal-boats.spec.ts',
];

export default defineConfig({
  testDir: './e2e',
  testMatch: '**/*.spec.ts',
  fullyParallel: true,
  grep: filter ? new RegExp(filter) : undefined,
  forbidOnly: !!process.env['CI'],
  retries: 0,
  // Eight concurrent course loads can stall GPU submission even on Metal.
  // Bound local verification while leaving the Linux CI runner unchanged.
  workers: process.env['CI'] ? '100%' : metal && prebuilt ? Math.min(4, availableParallelism()) : 2,
  reporter: process.env['CI'] ? 'github' : 'list',
  use: {
    ...devices['Desktop Chrome'],
    // Select the tablet benchmark's native GPU while retaining the headless
    // shell's installability checks. Windows ARM64 otherwise uses SwiftShader.
    ...(process.platform === 'win32' && process.arch === 'arm64'
      ? { launchOptions: { args: ['--use-gl=angle', '--use-angle=d3d11', '--enable-gpu'] } }
      : {}),
    baseURL: `http://localhost:${port}`,
    locale: 'en-US',
    timezoneId: 'UTC',
    // The app follows the device's colour scheme (L2-164 AC3) and Playwright's default asks for light; the design is dark.
    colorScheme: 'dark',
    trace: 'retain-on-failure',
    // A service worker would answer the page's requests before the fixtures could; only the app cache's spec allows it.
    serviceWorkers: 'block',
  },
  projects: [
    // The production build, as riders get it.
    { name: 'chromium', testIgnore: ['**/*.development.spec.ts', ...(metal ? worldSpecs : [])] },
    ...(metal
      ? [
          {
            name: 'chromium-metal',
            testMatch: worldSpecs,
            use: {
              launchOptions: { args: ['--use-gl=angle', '--use-angle=metal'] },
            },
          },
        ]
      : []),
    // The development build, the only one that honours ?simulate (L2-024).
    {
      name: 'development',
      testMatch: '**/*.development.spec.ts',
      use: { baseURL: `http://localhost:${developmentPort}` },
    },
  ],
  // Each build served statically, as the API serves it in production (ADR 0026).
  webServer: [
    {
      command: `${prebuilt ? '' : 'npx ng build ride && '}node scripts/serve-dist.mjs ${port}`,
      url: `http://localhost:${port}`,
      reuseExistingServer: !prebuilt && !process.env['CI'],
      timeout: 180_000,
    },
    {
      command: `${prebuilt ? '' : 'npx ng build ride --configuration development --output-path dist/ride-development && '}node scripts/serve-dist.mjs ${developmentPort} dist/ride-development/browser`,
      url: `http://localhost:${developmentPort}`,
      reuseExistingServer: !prebuilt && !process.env['CI'],
      timeout: 180_000,
    },
  ],
});
