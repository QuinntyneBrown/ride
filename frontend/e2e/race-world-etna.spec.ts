// L2-065. The summit plume, crater walker and gondola follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { etnaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['tarmac heat shimmer', 4760, 'heatPhase'],
  ['refuge tour bus', 10740, 'busPosition'],
  ['summit plume', 80, 'plumeHeight'],
  ['Silvestri crater walker', 8380, 'walkerPosition'],
  ['Sapienza gondola', 12180, 'gondolaPosition'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(etnaCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.etnaMotion(part)).not.toBeNull();
    const first = await worldRide.etnaMotion(part);
    await expect.poll(() => worldRide.etnaMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.etnaMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.etnaMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.etnaMotion(part)).not.toBe(held);
  });
}
