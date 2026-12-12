import type { Page } from '@playwright/test';
import { type ApiFixture, newRiderProgress } from './api';
import { echelonBike } from './echelon';
import type { FakeBluetooth } from './fake-bluetooth';
import { expect, test } from './test';
import type { WorldRideProbe } from './world-ride-probe';
import { MapSelectPage } from '../pages/map-select.page';
import { RaceSetupPage } from '../pages/race-setup.page';
import { RacePage } from '../pages/race.page';

interface RaceFixtures {
  page: Page;
  api: ApiFixture;
  bluetooth: FakeBluetooth;
  worldRide: WorldRideProbe;
}

interface Course {
  id: string;
  name: string;
}
type Landmark = [actor: string, metres: number, part: string];

export async function enterCourse(
  map: Course,
  metres: number,
  { api, bluetooth, page, worldRide }: RaceFixtures,
) {
  api.answer('GET', '/api/maps', [map]);
  api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [map.id] });
  await worldRide.pin('low', 'webgl2');
  await bluetooth.remember(echelonBike);
  const race = new RacePage(page);
  const maps = new MapSelectPage(page);
  await maps.open();
  await worldRide.startAt(metres);
  await maps.row(map.name).root.click();
  const setup = new RaceSetupPage(page);
  await setup.mode('Your best time').click();
  await setup.start.click();
  // Loading the GLB, compiling shaders and measuring the display precede
  // the first submitted frame. Only then should the HUD identify the backend.
  await expect.poll(() => worldRide.courseMetres(), { timeout: 20_000 }).toBeDefined();
  await expect(race.backend).toBeVisible();
  return race;
}

// Load the course and compile its shaders once. The pinned renderer reads the
// distance on every frame. Wait for that frame before sampling the new actor.
export function movingLandmarks(map: Course, landmarks: [Landmark, ...Landmark[]]) {
  return async ({ api, bluetooth, page, worldRide }: RaceFixtures) => {
    const race = await enterCourse(map, landmarks[0][1], { api, bluetooth, page, worldRide });
    for (const [actor, metres, part] of landmarks) {
      await test.step(`${actor} moves and holds still on pause at ${metres} m`, async () => {
        await worldRide.startAt(metres);
        const pose = () => worldRide.coursePose(part);
        const frames = { intervals: [16] };
        await expect.poll(() => worldRide.courseMetres(), frames).toBeCloseTo(metres, 0);
        await expect.poll(pose, frames).not.toBeNull();
        const first = await pose();
        expect(first).not.toBeNull();
        const moving = (from: number | null) =>
          expect
            .poll(async () => {
              const current = await pose();
              return current !== null && current !== from;
            }, frames)
            .toBe(true);
        await moving(first);
        await race.pause.click();
        await expect(race.resume).toBeVisible();
        const held = await pose();
        expect(held).not.toBeNull();
        await page.evaluate(
          () =>
            new Promise<void>((resolve) =>
              requestAnimationFrame(() =>
                requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
              ),
            ),
        );
        expect(await pose()).toBe(held);
        await race.resume.click();
        await moving(held);
      });
    }
  };
}
