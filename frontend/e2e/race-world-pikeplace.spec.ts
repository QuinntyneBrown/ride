// L2-2188. Each reading comes from the submitted pose of a landmark in view.
import { pikeplaceCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Pike Place moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pikeplaceCourseMap, [
    ['fish counter salmon', 1790, 'salmonFlight'],
    ['hanging scale pan', 3380, 'scaleSwing'],
    ['Post Alley coffee steam', 5220, 'steamRise'],
    ['Elliott Bay ferry', 7690, 'ferryTravel'],
    ['Great Wheel rim', 7690, 'wheelAngle'],
    ['Space Needle lift', 10130, 'liftHeight'],
  ]),
);

test('Pike Place keeps the stalls, pier and lift still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(pikeplaceCourseMap, 3380, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [3380, 'scaleSwing'],
    [7690, 'wheelAngle'],
    [10130, 'liftHeight'],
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
