// L2-065. The flag cloth and festivalgoers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { glastonburyCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Pyramid Stage fan', 80, 'fanAngle'],
  ['loaded trolley', 1570, 'wheelTurn'],
  ['West Holts light bar', 3450, 'eqHeight'],
  ['Arcadia truss light', 5620, 'spiderPan'],
  ['Ribbon Tower streamer', 7830, 'ribbonEdge'],
  ['cider bus pinwheel', 10380, 'vaneAngle'],
  ['fairy light at dusk', 10380, 'lampLevel'],
  ['flag beside the Pyramid Stage', 80, 'flagTip'],
  ['festivalgoer walking past West Holts', 3450, 'walkerPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(glastonburyCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.glastonburyMotion(part)).not.toBeNull();
    const first = await worldRide.glastonburyMotion(part);
    await expect.poll(() => worldRide.glastonburyMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.glastonburyMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.glastonburyMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.glastonburyMotion(part)).not.toBe(held);
  });
}

test('the Pyramid Stage performance is visible from the trackway', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(glastonburyCourseMap, 80, { page, api, bluetooth, worldRide });
  await expect.poll(() => worldRide.glastonburyStageSections()).toBeGreaterThan(0);
});
