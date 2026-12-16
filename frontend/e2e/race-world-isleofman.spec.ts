// L2-2141. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { isleofmanCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['mountain tram at the Bungalow', 3540, 'tramPosition'],
  ['marshal flag outside Creg-ny-Baa', 6100, 'flagAngle'],
  ['sunbreak above the Irish Sea', 7410, 'sunbreak'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(isleofmanCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBeNull();
    const first = await worldRide.mountainDetail(part);
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.mountainDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.mountainDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.mountainDetail(part)).not.toBe(held);
  });
}

test('reduced motion keeps the tram still as the rider crosses both tracks', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(isleofmanCourseMap, 3540, { api, bluetooth, page, worldRide });
  const position = () => worldRide.mountainDetail('tramPosition');
  await expect.poll(position).not.toBeNull();
  const held = await position();
  for (const metres of [3576, 3592, 3596, 3650]) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    expect(await position()).toBe(held);
  }
  await worldRide.startAt(4410);
  await expect.poll(position).toBeNull();
});
