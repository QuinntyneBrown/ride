// L2-2135. The Herdwick sheep and low cloud on the fells follow the ride clock.
import { enterCourse } from './fixtures/landmarks';
import { hardknottCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['Herdwick ewe on the verge', 5280, 'grazing'],
  ['Herdwick crossing the lane', 5280, 'crossing'],
  ['mist on the upper fell', 7420, 'fellMist'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(hardknottCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect.poll(() => worldRide.fellDetail(part)).not.toBeNull();
    const first = await worldRide.fellDetail(part);
    await expect.poll(() => worldRide.fellDetail(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.fellDetail(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.fellDetail(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.fellDetail(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Roman fort gateway', 3260, 'fortX'],
  ['30% warning sign', 80, 'signX'],
] as const) {
  test('the lane frames the ' + feature, async ({ api, bluetooth, page, worldRide }) => {
    await enterCourse(hardknottCourseMap, metres, { page, api, bluetooth, worldRide });
    await expect
      .poll(async () => Math.abs((await worldRide.fellDetail(point)) ?? Infinity))
      .toBeLessThan(0.43);
  });
}

for (const reducedMotion of ['reduce', 'no-preference'] as const) {
  test(
    'the ewe clears the bike on Hardknott with ' + reducedMotion,
    async ({ api, bluetooth, page, worldRide }) => {
      await page.emulateMedia({ reducedMotion });
      await enterCourse(hardknottCourseMap, 5250, { page, api, bluetooth, worldRide });
      const crossing = () => worldRide.fellDetail('crossing');
      // In ordinary motion the ewe starts to our left. With reduced motion
      // we see her in her resting place as soon as we crest the rise.
      if (reducedMotion === 'reduce') {
        await expect.poll(crossing).toBeGreaterThanOrEqual(4);
      } else {
        await expect.poll(crossing).toBeLessThan(-2);
      }
      for (const metres of [5296, 5304, 5312]) {
        await worldRide.startAt(metres);
        await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
        expect(
          await crossing(),
          'the bike passes the ewe at ' + metres + ' m',
        ).toBeGreaterThanOrEqual(4);
      }
    },
  );
}

test('the warning triangle stands on the left as we climb from Eskdale', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(hardknottCourseMap, 80, { page, api, bluetooth, worldRide });
  await expect.poll(() => worldRide.fellDetail('signX')).toBeLessThan(-0.06);
});
