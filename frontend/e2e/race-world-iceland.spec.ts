// L2-2139. Each moving landmark follows the ride clock while it is in view.
import { enterCourse } from './fixtures/landmarks';
import { icelandCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['falling water at Skógafoss', 2420, 'fallsPhase'],
  ['grazing horse beside the glacial river', 10280, 'grazingAngle'],
  ['iceberg at Jökulsárlón', 10960, 'iceShift'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(icelandCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.southCoastDetail(part)).not.toBeNull();
    const first = await worldRide.southCoastDetail(part);
    await expect.poll(() => worldRide.southCoastDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.southCoastDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.southCoastDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.southCoastDetail(part)).not.toBe(held);
  });
}

test('the near horse keeps its muzzle down in reduced motion', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(icelandCourseMap, 10280, { api, bluetooth, page, worldRide });
  // A negative pitch points the grazing neck down from the withers.
  const pitch = () => worldRide.southCoastDetail('grazingAngle');
  await expect.poll(pitch).not.toBeNull();
  const angle = await pitch();
  expect(angle).toBeLessThan(-0.35);
  expect(angle).toBeGreaterThan(-Math.PI / 2);
  await worldRide.startAt(10285);
  await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(10285, 0);
  expect(await pitch()).toBe(angle);
});
