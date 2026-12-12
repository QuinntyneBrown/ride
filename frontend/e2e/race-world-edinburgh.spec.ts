// L2-065. The Edinburgh juggler and fire performer follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { edinburghCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Fringe juggler', 2570, 'clubY'],
  ['fire performer', 2600, 'torchAngle'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(edinburghCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.fringeMotion(part)).not.toBeNull();
    const first = await worldRide.fringeMotion(part);
    await expect.poll(() => worldRide.fringeMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fringeMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fringeMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fringeMotion(part)).not.toBe(held);
  });
}

test('the High Street pitch has spectators on the loaded street when the race starts', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(edinburghCourseMap, 2570, { page, api, bluetooth, worldRide });

  await expect.poll(() => worldRide.fringeMotion('spectatorSections')).toBeGreaterThan(0);
});
