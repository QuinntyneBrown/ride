// L2-064. The Headland Road breakers and lookout walkers follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { maps } from './fixtures/maps';
import { expect, test } from './fixtures/test';

const cliffsideCoast = maps.find((map) => map.id === 'cliffside-coast')!;

for (const [actor, metres, part] of [
  ['walker at the lookout', 650, 'walkerX'],
  ['breaker in the cove', 2400, 'breakerHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(cliffsideCoast, metres, { page, api, bluetooth, worldRide });

    const first = await worldRide.headlandMotion(part);
    await expect.poll(() => worldRide.headlandMotion(part)).not.toBeNull();
    await expect.poll(() => worldRide.headlandMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.headlandMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.headlandMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.headlandMotion(part)).not.toBe(held);
  });
}
