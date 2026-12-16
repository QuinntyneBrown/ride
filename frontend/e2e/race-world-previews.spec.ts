// L2-064, L2-071 and L2-135. The public previews and the ride use the same catalogue entry.
import type { Locator } from '@playwright/test';
import { newRiderProgress } from './fixtures/api';
import { appCached } from './fixtures/app-cache';
import {
  brickyardCourseMap,
  caribanaCourseMap as map,
  hanRiverCourseMap,
  ibizaCourseMap,
  veronaArenaCourseMap,
  leeValleyCourseMap,
  veniceBeachCourseMap,
  veletaCourseMap,
  valaisCourseMap,
  valparaisoCourseMap,
  utrechtCourseMap,
  trollstigenCourseMap,
  tourmaletCourseMap,
  tremolaCourseMap,
  timessquareCourseMap,
  teotihuacanCourseMap,
  tempelhofCourseMap,
  tahoeCourseMap,
  telAvivCourseMap,
  tamalpaisCourseMap,
  sydneyHarbourCourseMap,
  surfersCourseMap,
  suburbiaCourseMap,
  stradeCourseMap,
  stpatricksCourseMap,
  steppeCourseMap,
  stelvioCourseMap,
  stbernardCourseMap,
  stampedeCourseMap,
  southbeachCourseMap,
  skyeCourseMap,
  songkranCourseMap,
  silverstoneCourseMap,
  teideCourseMap,
  strasbourgCourseMap,
  shibuyaCourseMap,
  serpentineCourseMap,
  sfhillsCourseMap,
  sellaCourseMap,
  santamonicaCourseMap,
  saguaroCourseMap,
  sambadromeCourseMap,
  romeCourseMap,
  quebecCourseMap,
  redouteCourseMap,
  pueblosCourseMap,
  poggioCourseMap,
  prospectCourseMap,
  penllechCourseMap,
  pikeplaceCourseMap,
  playgroundCourseMap,
  palouseCourseMap,
  overseasCourseMap,
  paineCourseMap,
  oregonCourseMap,
  okinawaCourseMap,
  oktoberfestCourseMap,
  nottingHillCourseMap,
  northShoreCourseMap,
  napaCourseMap,
  muertosCourseMap,
  mulhollandCourseMap,
  mountWashingtonCourseMap,
  montrealCourseMap,
  monacoCourseMap,
  miamiCourseMap,
  maunakeaCourseMap,
  marrakechCourseMap,
  machupicchuCourseMap,
  lisbonCourseMap,
  lakeLouiseCourseMap,
  kyotoCourseMap,
  koppenbergCourseMap,
  knicksCourseMap,
  junkanooCourseMap,
  itenCourseMap,
  jouvertCourseMap,
  independenceCourseMap,
  hooverCourseMap,
  grandcanyonCourseMap,
  glastonburyCourseMap,
  victoriaHarbourCourseMap,
  viennaRingCourseMap,
  westminsterRushCourseMap,
  wicklowGapCourseMap,
  winnatsPassCourseMap,
  winterludeOttawaCourseMap,
  yosemiteValleyCourseMap,
} from './fixtures/course';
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

const refreshed = [
  veronaArenaCourseMap,
  leeValleyCourseMap,
  veniceBeachCourseMap,
  veletaCourseMap,
  valaisCourseMap,
  valparaisoCourseMap,
  utrechtCourseMap,
  trollstigenCourseMap,
  tourmaletCourseMap,
  tremolaCourseMap,
  timessquareCourseMap,
  teotihuacanCourseMap,
  tempelhofCourseMap,
  tahoeCourseMap,
  telAvivCourseMap,
  tamalpaisCourseMap,
  sydneyHarbourCourseMap,
  surfersCourseMap,
  suburbiaCourseMap,
  stradeCourseMap,
  stpatricksCourseMap,
  steppeCourseMap,
  stelvioCourseMap,
  stbernardCourseMap,
  stampedeCourseMap,
  southbeachCourseMap,
  skyeCourseMap,
  songkranCourseMap,
  silverstoneCourseMap,
  teideCourseMap,
  strasbourgCourseMap,
  shibuyaCourseMap,
  serpentineCourseMap,
  sfhillsCourseMap,
  sellaCourseMap,
  santamonicaCourseMap,
  saguaroCourseMap,
  sambadromeCourseMap,
  romeCourseMap,
  quebecCourseMap,
  redouteCourseMap,
  pueblosCourseMap,
  poggioCourseMap,
  prospectCourseMap,
  penllechCourseMap,
  pikeplaceCourseMap,
  playgroundCourseMap,
  palouseCourseMap,
  overseasCourseMap,
  paineCourseMap,
  oregonCourseMap,
  okinawaCourseMap,
  oktoberfestCourseMap,
  nottingHillCourseMap,
  northShoreCourseMap,
  napaCourseMap,
  muertosCourseMap,
  mulhollandCourseMap,
  mountWashingtonCourseMap,
  montrealCourseMap,
  monacoCourseMap,
  miamiCourseMap,
  maunakeaCourseMap,
  marrakechCourseMap,
  machupicchuCourseMap,
  lisbonCourseMap,
  lakeLouiseCourseMap,
  kyotoCourseMap,
  koppenbergCourseMap,
  knicksCourseMap,
  junkanooCourseMap,
  itenCourseMap,
  jouvertCourseMap,
  independenceCourseMap,
  hooverCourseMap,
  hanRiverCourseMap,
  grandcanyonCourseMap,
  glastonburyCourseMap,
  victoriaHarbourCourseMap,
  viennaRingCourseMap,
  westminsterRushCourseMap,
  wicklowGapCourseMap,
  winnatsPassCourseMap,
  winterludeOttawaCourseMap,
  yosemiteValleyCourseMap,
];

// Locate the orange jersey on the chase axis. A low crop leaves the
// helmet in frame while cutting the bicycle off the bottom of the photo.
async function framed(image: Locator) {
  const jersey = await image.evaluate((img: HTMLImageElement) => {
    const canvas = document.createElement('canvas');
    canvas.width = 240;
    canvas.height = 180;
    const ctx = canvas.getContext('2d')!;
    ctx.drawImage(img, 0, 0, 240, 180);
    const pixels = ctx.getImageData(106, 64, 28, 47).data;
    let matches = 0;
    for (let i = 0; i < pixels.length; i += 4) {
      const r = pixels[i]!,
        g = pixels[i + 1]!,
        b = pixels[i + 2]!;
      if (r > 115 && r > 1.55 * g && r > 1.7 * b) matches++;
    }
    return matches;
  });
  expect.soft(jersey).toBeGreaterThan(12);
}
for (const course of [map, ...refreshed]) {
  test(
    course.name +
      ' loads the chase thumbnail on Home and Map Select and the full photo in Race Setup',
    async ({ api, bluetooth, page }) => {
      await bluetooth.remember(echelonBike);
      api.answer('GET', '/api/maps', [course]);
      api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [course.id] });
      const home = new HomePage(page);
      await home.open();
      await preview(home.tileImage(course.name), course.thumbnailUrl);
      await home.allMaps.click();
      const row = new MapSelectPage(page).row(course.name);
      await preview(row.thumbnail, course.thumbnailUrl);
      if (course !== map) await framed(row.thumbnail);
      await row.root.click();
      const photo = new RaceSetupPage(page).photo;
      await preview(photo, course.photoUrl);
      if (course !== map) await framed(photo);
    },
  );
}
test.describe('cached race', () => {
  test.use({ serviceWorkers: 'allow' });
  for (const course of [ibizaCourseMap, brickyardCourseMap, ...refreshed]) {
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
      const road =
        course.world === 'songkran'
          ? '/courses/songkran-wet.webp'
          : '/courses/brickyard-asphalt.webp';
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
      expect(roadLoads).toBe(
        ['brickyard', 'songkran', 'vienna', 'westminster', 'wicklow', 'winnats'].includes(
          course.world,
        )
          ? 1
          : 0,
      );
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
