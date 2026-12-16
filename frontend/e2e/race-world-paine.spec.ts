// L2-2184. Each reading comes from the submitted pose of a landmark in view.
import { paineCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Paine moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(paineCourseMap, [
    ['windblown coirón', 80, 'grassDrift'],
    ['banking Andean condor', 2240, 'condorBank'],
    ['grazing guanaco', 4570, 'guanacoHead'],
    ['Salto Grande spray', 7220, 'fallSpray'],
    ['snow over the granite towers', 9820, 'snowDrift'],
    ['lake catamaran', 12540, 'boatRun'],
  ]),
);

test('Paine keeps the condor, snow and catamaran still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(paineCourseMap, 2240, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [2240, 'condorBank'],
    [9820, 'snowDrift'],
    [12540, 'boatRun'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(part);
    await expect.poll(pose).not.toBeNull();
    const held = await pose();
    await page.evaluate(
      () =>
        new Promise<void>((done) => {
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => done())),
          );
        }),
    );
    expect(await pose()).toBe(held);
  }
});
