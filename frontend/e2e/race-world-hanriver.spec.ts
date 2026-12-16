// L2-2134. The Banpo fountain and promenade cyclists follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { hanRiverCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Evening flight', 80, 'balloonLift'],
  ['Floating stage', 1480, 'domeGlow'],
  ['Hangang Bus', 3020, 'busPosition'],
  ['Nozzle wave', 4620, 'jetPitch'],
  ['Namsan beacon', 6390, 'beaconLight'],
  ['Wishing boat', 8450, 'boatDrift'],
  ['Banpo fountain', 4620, 'fountainFlow'],
  ['evening park cyclist', 1480, 'cyclePhase'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(hanRiverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.riverMotion(part)).not.toBeNull();
    const first = await worldRide.riverMotion(part);
    await expect.poll(() => worldRide.riverMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.riverMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.riverMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.riverMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Banpo fountain', 4620, 'banpoX'],
  ['N Seoul Tower', 6390, 'towerX'],
] as const) {
  test('the riverside path frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(hanRiverCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.riverMotion(point)) ?? Infinity))
      .toBeLessThan(0.43);
    if (feature === 'N Seoul Tower') {
      // The mast should clear the fixed race header on the tablet.
      await expect
        .poll(async () => (await worldRide.riverMotion('towerTopY')) ?? Infinity)
        .toBeLessThan(0.71);
    }
  });
}
