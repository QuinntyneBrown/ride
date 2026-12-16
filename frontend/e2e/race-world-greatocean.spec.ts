// L2-065. Southern Ocean surf and passing cloud light follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { greatoceanCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['surf breaking beneath the Apostles', 5050, 'waveCrest'],
  ['late coastal light at London Bridge', 8240, 'coastalLight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(greatoceanCourseMap, metres, {
      page,
      api,
      bluetooth,
      worldRide,
    });
    await expect.poll(() => worldRide.greatoceanMotion(part)).not.toBeNull();
    const first = await worldRide.greatoceanMotion(part);
    await expect.poll(() => worldRide.greatoceanMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.greatoceanMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.greatoceanMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.greatoceanMotion(part)).not.toBe(held);
  });
}

for (const [feature, metres, point] of [
  ['Memorial Arch', 80, 'archX'],
  ['Twelve Apostles stacks', 5050, 'apostleX'],
  ['London Bridge span', 8240, 'bridgeX'],
] as const) {
  test(
    'the coastal approach frames the ' + feature,
    async ({ api, bluetooth, page, worldRide }) => {
      await enterCourse(greatoceanCourseMap, metres, {
        page,
        api,
        bluetooth,
        worldRide,
      });
      await expect
        .poll(async () => Math.abs((await worldRide.greatoceanMotion(point)) ?? Infinity))
        .toBeLessThan(0.43);
    },
  );
}

test('spray rises above the Apostles foam and settles on the rock', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const race = await enterCourse(greatoceanCourseMap, 5050, {
    api,
    bluetooth,
    page,
    worldRide,
  });
  const lift = () => worldRide.coursePose('sprayRise');
  await expect.poll(lift).not.toBeNull();
  await expect.poll(lift, { timeout: 8_000 }).toBeGreaterThan(1.2);
  await expect.poll(lift, { timeout: 8_000 }).toBeLessThan(0.2);
  await race.pause.click();
  await expect(race.resume).toBeVisible();
  const still = await lift();
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
      ),
  );
  expect(await lift()).toBe(still);
  await race.resume.click();
  await expect.poll(lift).not.toBe(still);
});

test(
  'shearwaters skim the open mouth of Loch Ard Gorge',
  movingLandmarks(greatoceanCourseMap, [
    ['the nearest shearwater', 6550, 'shearwaterBank'],
  ]),
);
