// L2-065. The Coney Island sliding car and Cyclone train follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { newRiderProgress } from './fixtures/api';
import { coneyCourseMap } from './fixtures/course';
import { echelonBike } from './fixtures/echelon';
import { expect, test } from './fixtures/test';
import { RacePage } from './pages/race.page';

for (const [actor, metres, part] of [
  ['sliding Wonder Wheel car', 1640, 'carRadius'],
  ['Cyclone train', 2550, 'trainX'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(coneyCourseMap, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.parkMotion(part);
    await expect.poll(() => worldRide.parkMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.parkMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.parkMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.parkMotion(part)).not.toBe(held);
  });
}

test('course barriers carry the RIDE name at Coney Island', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  api.answer('GET', '/api/maps', [coneyCourseMap]);
  api.answer('GET', '/api/progress', { ...newRiderProgress, openMapIds: [coneyCourseMap.id] });
  await worldRide.pin('low', 'webgl2');
  await page.addInitScript(() => {
    const draw = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (...args) {
      if (args[0] === 'RIDE') performance.mark('ride-sign');
      return draw.apply(this, args);
    };
  });
  await bluetooth.remember(echelonBike);
  const race = new RacePage(page);
  await race.open(coneyCourseMap.id, 'mode=solo');
  await worldRide.waitForCourse();
  await expect(race.backend).toBeVisible();
  await expect
    .poll(() => page.evaluate(() => performance.getEntriesByName('ride-sign').length))
    .toBeGreaterThan(0);
});
