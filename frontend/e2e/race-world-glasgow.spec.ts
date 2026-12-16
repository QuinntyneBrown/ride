// L2-065. The umbrella crowd and the spray behind the bikes follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { glasgowCourseMap } from './fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from './fixtures/echelon';
import { expect, test } from './fixtures/test';

for (const [actor, metres, part] of [
  ['umbrella above the championship crowd', 9240, 'umbrellaHeight'],
  ['spray behind the rear wheel', 3540, 'sprayHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(glasgowCourseMap, metres, { page, api, bluetooth, worldRide });
    if (part === 'sprayHeight') {
      await expect.poll(() => worldRide.drawnCourseSections('Tenements')).toBeGreaterThan(0);
      await expect.poll(() => worldRide.drawnCourseSections('RaceBoards')).toBeGreaterThan(0);
      await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
    }

    await expect.poll(() => worldRide.glasgowMotion(part)).not.toBeNull();
    const first = await worldRide.glasgowMotion(part);
    await expect.poll(() => worldRide.glasgowMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.glasgowMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.glasgowMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.glasgowMotion(part)).not.toBe(held);
  });
}

test('the finish gantry frames City Chambers on the home straight', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(glasgowCourseMap, 12980, { page, api, bluetooth, worldRide });
  await expect
    .poll(async () => Math.abs((await worldRide.glasgowMotion('gantryX')) ?? Infinity))
    .toBeLessThan(0.45);
  await expect
    .poll(async () => Math.abs((await worldRide.glasgowMotion('chambersX')) ?? Infinity))
    .toBeLessThan(0.48);
});

test('the spectator keeps a hand on the umbrella as it moves', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(glasgowCourseMap, 9240, { page, api, bluetooth, worldRide });
  const grip = () => worldRide.coursePose('umbrellaGripGap');
  const height = () => worldRide.glasgowMotion('umbrellaHeight');
  await expect.poll(grip).not.toBeNull();
  const initial = await height();
  expect(await grip()).toBeLessThan(0.09);
  if (initial === null) throw Error('Expected a nearby umbrella');
  await expect
    .poll(async () => Math.abs(((await height()) ?? initial) - initial))
    .toBeGreaterThan(0.025);
  expect(await grip()).toBeLessThan(0.09);
});

test(
  'the free corner of the Saltire lifts above the umbrellas',
  movingLandmarks(glasgowCourseMap, [['Saltire', 9240, 'saltireHeight']]),
);
