import { cpus } from 'node:os';
import { newRiderProgress } from '../fixtures/api';
import { ECHELON_NOTIFY, echelonBike, resistanceFrame, workoutFrame } from '../fixtures/echelon';
import { expect, test } from '../fixtures/test';
import { MapSelectPage } from '../pages/map-select.page';
import { RaceSetupPage } from '../pages/race-setup.page';
import { RacePage } from '../pages/race.page';
import { frameRun } from './frames';

/** Sample actual submissions and rendered distance, including stalls at the window edges. */
export function courseTablet(
  map: { id: string; name: string; world: string },
  sections: readonly [section: string, offsetMetres: number][],
  courseTextures?: readonly string[],
  minimumKm = 0.25,
) {
  test.use({
    viewport: { width: 1024, height: 768 },
    deviceScaleFactor: 1,
    isMobile: true,
    hasTouch: true,
  });

  for (const [section, offsetMetres] of sections) {
    test(
      map.name + ' sustains 60 FPS through the ' + section,
      async ({ page, browser, bluetooth, api, worldRide }, info) => {
        api.answer('GET', '/api/maps', [map]);
        api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [map.id] });
        const cdp = await page.context().newCDPSession(page);
        await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
        await worldRide.pin('low', 'webgl2');
        await bluetooth.remember(echelonBike);
        const race = new RacePage(page);
        const assets = Promise.all(
          [
            map.world + '.glb',
            map.world + '.course.json',
            'rider.glb',
            ...(courseTextures ?? []),
          ].map((file) => page.waitForResponse((r) => r.url().endsWith('/' + file) && r.ok())),
        );
        if (courseTextures) {
          const maps = new MapSelectPage(page);
          const setup = new RaceSetupPage(page);
          await maps.open();
          await maps.row(map.name).root.click();
          await setup.mode('Your best time').click();
          await setup.start.click();
        } else await race.open(map.id, 'mode=solo');
        await assets;
        await worldRide.startAt(offsetMetres);
        // Loading and shader compilation under CPU throttle precede the warm-up.
        await expect(race.backend).toBeVisible({ timeout: 90_000 });
        let active = true;
        const pedal = (async () => {
          while (active) {
            await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
            await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
            await page.waitForTimeout(500);
          }
        })();
        try {
          await expect
            .poll(() => worldRide.courseMetres(), { timeout: 90_000 })
            .toBeGreaterThan(offsetMetres);
          await page.waitForTimeout(9000);
          const before = await race.distance.textContent();
          // CourseRenderer publishes the pinned course report immediately after each render.
          // Sample that publication so skipping a world draw cannot appear as a successful frame.
          const {
            intervals,
            displayIntervals,
            maxDrawCalls,
            longestStationaryMs,
            fromMetres,
            toMetres,
            backend,
          } = await page.evaluate(async () => {
            interface Report {
              metres: number;
              drawCalls: number;
              backend: string;
            }
            const hook = (window as unknown as { __wzWorldRide: { course: Report } }).__wzWorldRide;
            let latest = hook.course;
            const start = performance.now();
            let previous = start;
            let lastMove = start;
            const fromMetres = latest.metres;
            let lastMetres = fromMetres;
            let longestStationaryMs = 0;
            let maxDrawCalls = 0;
            const intervals: number[] = [];
            Object.defineProperty(hook, 'course', {
              configurable: true,
              get: () => latest,
              set(value: Report) {
                latest = value;
                const now = performance.now();
                if (value.metres > lastMetres) {
                  longestStationaryMs = Math.max(longestStationaryMs, now - lastMove);
                  lastMove = now;
                  lastMetres = value.metres;
                }
                intervals.push(now - previous);
                previous = now;
                maxDrawCalls = Math.max(maxDrawCalls, value.drawCalls);
              },
            });
            const displayIntervals: number[] = [];
            let previousTick = 0;
            try {
              await new Promise<void>((resolve) => {
                function tick(now: number) {
                  if (previousTick) displayIntervals.push(now - previousTick);
                  previousTick = now;
                  if (now - start >= 60000) resolve();
                  else requestAnimationFrame(tick);
                }
                requestAnimationFrame(tick);
              });
              const end = performance.now();
              intervals.push(end - previous);
              longestStationaryMs = Math.max(longestStationaryMs, end - lastMove);
            } finally {
              Object.defineProperty(hook, 'course', {
                configurable: true,
                writable: true,
                value: latest,
              });
            }
            return {
              intervals,
              displayIntervals,
              maxDrawCalls,
              longestStationaryMs,
              fromMetres,
              toMetres: latest.metres,
              backend: latest.backend,
            };
          });
          // Include any stall at either end. The two partial intervals span one frame interval together.
          intervals[0] += intervals.pop()!;
          const { averageFps, longestBelow30Ms } = frameRun(intervals);
          // Track sustained dips before sorting intervals for percentiles.
          let windowMs = 0;
          let first = 0;
          let slowestFiveSecondsFps = Infinity;
          for (const [last, ms] of intervals.entries()) {
            windowMs += ms;
            while (windowMs - intervals[first] >= 5000) windowMs -= intervals[first++];
            if (windowMs >= 5000) {
              slowestFiveSecondsFps = Math.min(
                slowestFiveSecondsFps,
                ((last - first + 1) * 1000) / windowMs,
              );
            }
          }
          const sorted = intervals.sort((a, b) => a - b);
          const result = {
            world: map.world,
            section,
            fromMetres,
            toMetres,
            offsetMetres,
            averageFps,
            slowestFiveSecondsFps,
            longestBelow30Ms,
            submittedFrames: intervals.length,
            displayFps: frameRun(displayIntervals).averageFps,
            p95Ms: sorted[Math.floor(sorted.length * 0.95)],
            longestMs: sorted.at(-1),
            maxDrawCalls,
            longestStationaryMs,
            backend,
            browser: browser.version(),
            platform: process.platform,
            arch: process.arch,
            cpu: cpus()[0]?.model,
            fromKm: before,
            toKm: await race.distance.textContent(),
          };
          await info.attach('tablet-frames', {
            body: JSON.stringify(result, null, 2),
            contentType: 'application/json',
          });
          console.log(JSON.stringify(result));
          expect(parseFloat(result.toKm!) - parseFloat(before!)).toBeGreaterThan(minimumKm);
          expect(toMetres - fromMetres).toBeGreaterThan(minimumKm * 1000);
          expect(backend).toBe('webgl2');
          expect(maxDrawCalls).toBeGreaterThan(0);
          // Two fake-bike notifications must never pass without the scene advancing.
          expect(longestStationaryMs).toBeLessThan(1000);
          expect(Math.round(result.displayFps)).toBeGreaterThanOrEqual(60);
          expect(Math.round(averageFps)).toBeGreaterThanOrEqual(60);
        } finally {
          active = false;
          await pedal;
          await cdp.detach();
        }
      },
    );
  }
}
