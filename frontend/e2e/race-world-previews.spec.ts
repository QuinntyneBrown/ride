// L2-064, L2-071 and L2-135. The public previews and the ride use the same catalogue entry.
import type { Locator } from '@playwright/test';
import { newRiderProgress } from './fixtures/api';
import { appCached } from './fixtures/app-cache';
import { brickyardCourseMap, caribanaCourseMap as map, ibizaCourseMap } from './fixtures/course';
import { ECHELON_NOTIFY, echelonBike, resistanceFrame, workoutFrame } from './fixtures/echelon';
import { startRace, stepUntil } from './fixtures/race';
import { expect, test } from './fixtures/test';
import { HomePage } from './pages/home.page';
import { MapSelectPage } from './pages/map-select.page';
import { RaceSetupPage } from './pages/race-setup.page';
import { ResultsPage } from './pages/results.page';

async function preview(image: Locator, src: string) {
  await expect(image).toBeVisible();
  await expect
    .poll(() =>
      image.evaluate((img: HTMLImageElement) =>
        img.complete && img.naturalWidth > 0 ? new URL(img.currentSrc).pathname : '',
      ),
    )
    .toBe('/' + src);
}

test('the Home tile and map row load the chase thumbnail and setup loads the full photo', async ({
  api,
  bluetooth,
  page,
}) => {
  await bluetooth.remember(echelonBike);
  api.answer('GET', '/api/maps', [map]);
  api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [map.id] });
  const home = new HomePage(page);
  await home.open();
  await preview(home.tileImage(map.name), map.thumbnailUrl);
  await home.allMaps.click();
  const row = new MapSelectPage(page).row(map.name);
  await preview(row.thumbnail, map.thumbnailUrl);
  await row.root.click();
  await preview(new RaceSetupPage(page).photo, map.photoUrl);
});

test.describe('cached race', () => {
  test.use({ serviceWorkers: 'allow' });
  for (const course of [ibizaCourseMap, brickyardCourseMap]) {
    test(`${course.name} loads course textures on demand and finishes offline`, async ({
      api,
      bluetooth,
      page,
      context,
      worldRide,
    }) => {
      test.setTimeout(90000);
      await bluetooth.remember(echelonBike);
      await new MapSelectPage(page).open();
      await appCached(page);
      const road = '/courses/brickyard-asphalt.webp';
      let roadLoads = 0;
      page.on('response', (response) => {
        if (response.ok() && new URL(response.url()).pathname === road) roadLoads++;
      });
      const cached = () =>
        page.evaluate(async () =>
          Promise.all(
            ['/riders/jersey-weave.webp', '/riders/bike-carbon.webp'].map(
              async (url) => (await caches.match(url))?.ok ?? false,
            ),
          ),
        );
      expect(await cached()).toEqual([false, false]);
      await worldRide.pin('low', 'webgl2');
      const race = await startRace(page, bluetooth, api, course.id, 'mode=solo', {
        catalogue: [{ ...course, distanceKm: 0.1 }],
        world: true,
      });
      await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
      await expect.poll(cached).toEqual([true, true]);
      expect(roadLoads).toBe(course.id === brickyardCourseMap.id ? 1 : 0);
      await context.setOffline(true);
      api.offline();
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      for (let i = 0; i < 140 && !page.url().endsWith('/results'); i++) {
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
        await page.clock.fastForward(250);
      }
      const results = new ResultsPage(page);
      await results.shown();
      await expect(results.xpNote).toHaveText('Your XP will be added when you’re back online.');
    });
  }
  test('the rider can read both targets through the band and waterfront and finish offline', async ({
    api,
    bluetooth,
    page,
    context,
    worldRide,
  }) => {
    test.setTimeout(90000);
    await bluetooth.remember(echelonBike);
    await new MapSelectPage(page).open();
    await appCached(page);
    await worldRide.pin('low', 'webgl2');
    const race = await startRace(page, bluetooth, api, map.id, 'mode=solo', {
      catalogue: [{ ...map, distanceKm: 0.4 }],
      world: true,
    });
    await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
    await context.setOffline(true);
    api.offline();
    await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
    for (const km of [0.175, 0.32]) {
      for (let i = 0; i < 240 && parseFloat((await race.distance.textContent())!) < km; i++) {
        await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
        await page.clock.fastForward(250);
      }
      expect(parseFloat((await race.distance.textContent())!)).toBeGreaterThanOrEqual(km);
      await expect(race.cadence).toBeVisible();
      await expect(race.cadence).toHaveText('90');
      expect(await race.cadenceContrast()).toBeGreaterThanOrEqual(4.5);
      const preview = await race.chasePreview();
      expect(preview.length).toBeGreaterThan(0);
      await expect(race.cadence).toBeVisible();
      await expect(race.intervalTargets).toBeVisible();
      await expect(race.intervalTargets).toHaveText('80 rpm · Target resistance 13');
    }
    for (let i = 0; i < 100 && !page.url().endsWith('/results'); i++) {
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
      await page.clock.fastForward(250);
    }
    const results = new ResultsPage(page);
    await results.shown();
    await expect(results.xpNote).toHaveText('Your XP will be added when you’re back online.');
  });
});
