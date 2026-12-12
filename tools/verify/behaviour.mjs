// Cache only successful local Playwright runs. CI and --fresh always run without a hit.
// Both app builds are served statically. Include their bytes, the server and its
// headers, the browser toolchain, and everything shared by the specs.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { release } from 'node:os';
import { join } from 'node:path';

const digest = (data) => createHash('sha256').update(data).digest('hex');

function snapshot(frontend) {
  const files = {};
  const specs = {};
  for (const dir of [
    'dist/ride/browser',
    'dist/ride-development/browser',
    'e2e',
    'scripts',
    '../tools/verify',
  ]) {
    for (const entry of readdirSync(join(frontend, dir), {
      recursive: true,
      withFileTypes: true,
    })) {
      if (entry.isDirectory()) continue;
      const path = join(entry.parentPath, entry.name);
      let bytes = readFileSync(path);
      // Angular puts the build time in the service worker manifest on every build.
      // The offline and update acceptance tests still run on every invocation.
      if (path === join(frontend, 'dist/ride/browser/ngsw.json')) {
        const manifest = JSON.parse(bytes);
        delete manifest.timestamp;
        bytes = JSON.stringify(manifest);
      }
      if (
        entry.parentPath === join(frontend, 'e2e') &&
        /^[\w-]+(?:\.development)?\.spec\.ts$/.test(entry.name)
      ) {
        specs[entry.name] = digest(bytes);
      } else {
        files[path] = digest(bytes);
      }
    }
  }
  for (const file of [
    'package.json',
    'package-lock.json',
    'playwright.config.ts',
    'tsconfig.json',
    'e2e/tsconfig.json',
    '../backend/src/Telo.Ride.Api/Hosting/security-headers.json',
  ])
    files[file] = digest(readFileSync(join(frontend, file)));
  const shared = digest(
    JSON.stringify([
      process.version,
      process.platform,
      process.arch,
      release(),
      process.env.E2E_PORT,
      process.env.PLAYWRIGHT_BROWSERS_PATH,
      Object.entries(files).sort(),
    ]),
  );
  return { shared, specs };
}

export async function behaviour(frontend, step) {
  const stamp = join(frontend, 'node_modules', '.verify-behaviour.json');
  const current = snapshot(frontend);
  let grep;
  if (!process.env.CI && !process.argv.includes('--fresh') && existsSync(stamp)) {
    const previous = JSON.parse(readFileSync(stamp, 'utf8'));
    if (previous.shared === current.shared) {
      const changed = Object.keys(current.specs).filter(
        (name) => previous.specs[name] !== current.specs[name],
      );
      // Playwright matches grep against project, file, title and tags together.
      grep = ['@critical', ...changed.map((name) => name.replaceAll('.', '\\.'))].join('|');
      console.log(
        `         Reusing unchanged behaviour results. Running @critical and ${changed.length} changed spec files.`,
      );
    }
  }
  rmSync(stamp, { force: true });
  await step('behaviour specs', 'npm run e2e -- --forbid-only', frontend, {
    VERIFY_PREBUILT: '1',
    VERIFY_GREP: grep ?? '',
  });
  const after = snapshot(frontend);
  if (JSON.stringify(current) !== JSON.stringify(after))
    throw new Error('Playwright inputs changed during verification');
  writeFileSync(stamp, JSON.stringify(current));
}
