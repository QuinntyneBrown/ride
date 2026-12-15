// L2-2140. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { independenceCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['aspen canopy on the lower approach', 80, 'leafSway'],
  ['Roaring Fork cascade', 2180, 'riverPhase'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(independenceCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.passDetail(part)).not.toBeNull();
    const first = await worldRide.passDetail(part);
    await expect.poll(() => worldRide.passDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.passDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.passDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.passDetail(part)).not.toBe(held);
  });
}

test(
  'Independence Pass grove follows the ride clock',
  movingLandmarks(independenceCourseMap, [
    ['falling aspen leaves', 80, 'leafDrift'],
    ['foam below the bridge', 2180, 'foamDrift'],
  ]),
);

test(
  'Independence Pass ghost town follows the ride clock',
  movingLandmarks(independenceCourseMap, [
    ['raven over the mining meadow', 5210, 'ravenWing'],
    ['windblown grass at the rail', 8730, 'bentGrass'],
  ]),
);

test(
  'Independence Pass summit follows the ride clock',
  movingLandmarks(independenceCourseMap, [
    ['sunlit Twin Lakes', 12080, 'lakeGlint'],
    ['reeds at the summit tarn', 15140, 'tarnReed'],
  ]),
);
