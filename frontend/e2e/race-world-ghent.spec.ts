// L2-065. The Madison riders and infield spectators follow the ride clock.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { ghentCourseMap } from './fixtures/course';
import { startRace, stepUntil } from './fixtures/race';
import { expect, test } from './fixtures/test';
import { WorldMusic } from './fixtures/world-music';

for (const [actor, metres, part] of [
  ['resting Madison rider', 537, 'relayPosition'],
  ['infield spectator', 87, 'spectatorHeight'],
] as const) {
  test(`the ${actor} moves and holds still on pause`, async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    const race = await enterCourse(ghentCourseMap, metres, { page, api, bluetooth, worldRide });

    await expect.poll(() => worldRide.ghentMotion(part)).not.toBeNull();
    const first = await worldRide.ghentMotion(part);
    await expect.poll(() => worldRide.ghentMotion(part)).not.toBe(first);
    await race.pause.click();
    await expect(race.resume).toBeVisible();
    const held = await worldRide.ghentMotion(part);
    await page.evaluate(
      () =>
        new Promise<void>((resolve) =>
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
          ),
        ),
    );
    expect(await worldRide.ghentMotion(part)).toBe(held);
    await race.resume.click();
    await expect.poll(() => worldRide.ghentMotion(part)).not.toBe(held);
  });
}

test('the roof stays level across the steep banking and the lap board follows distance', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(ghentCourseMap, 368, { page, api, bluetooth, worldRide });

  await expect
    .poll(async () => Math.abs((await worldRide.ghentMotion('cameraRoll')) ?? 0))
    .toBeGreaterThan(0.09);
  await expect.poll(() => worldRide.ghentMotion('displayLap')).toBe(3);
});

test('the Ghent brass band plays when the race begins', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  const music = await WorldMusic.install(page);
  await enterCourse(ghentCourseMap, 0, { page, api, bluetooth, worldRide });

  await expect.poll(() => music.played()).toContain('music/ghent-six-day.ogg');
});

test('Madison teammates join hands and exchange the high resting lane', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, ghentCourseMap.id, 'mode=solo', {
    catalogue: [ghentCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const seen = new Set<number>();
  let joined = false;
  for (let step = 0; step < 64; step++) {
    await page.clock.runFor(250);
    const gap = await worldRide.ghentMotion('handGap');
    const lanes = await worldRide.ghentMotion('restingLaneDifference');
    if (gap !== null && gap < 0.14) joined = true;
    if (lanes !== null && Math.abs(lanes) > 1.6) seen.add(Math.sign(lanes));
    if (joined && seen.size === 2) break;
  }
  expect(joined).toBe(true);
  expect(seen.size).toBe(2);
});

test(
  'the infield crowd and last-lap bell follow ride time',
  movingLandmarks(ghentCourseMap, [
    ['a hand above the rail on the far bend', 45, 'kuipkeFanHand'],
    ['the swinging bell on the last lap', 4422, 'kuipkeBell'],
  ]),
);

test('the bell waits for the last 166 m while both displays follow physical laps', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(ghentCourseMap, 4407, { api, bluetooth, page, worldRide });
  const bell = () => worldRide.coursePose('kuipkeBell');
  const screen = () => worldRide.coursePose('kuipkeScreenLap');
  await expect.poll(bell).toBe(0);
  await expect.poll(screen).toBe(27);
  await worldRide.startAt(4411);
  await expect.poll(async () => Math.abs((await bell()) ?? 0)).toBeGreaterThan(0.01);
  await worldRide.startAt(4483);
  await expect.poll(screen).toBe(28);
  await expect.poll(() => worldRide.ghentMotion('displayLap')).toBe(28);
});

test('both partners ride forwards through the Madison change', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await worldRide.pin('low', 'webgl2');
  const race = await startRace(page, bluetooth, api, ghentCourseMap.id, 'mode=solo', {
    catalogue: [ghentCourseMap],
    world: true,
  });
  await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
  const pair = () =>
    Promise.all([
      worldRide.coursePose('kuipkeFirstMetres'),
      worldRide.coursePose('kuipkeSecondMetres'),
    ]);
  let previous = await pair();
  const sides = new Set<number>();
  for (let i = 0; i < 50; i++) {
    await page.clock.runFor(250);
    const next = await pair();
    for (let rider = 0; rider < 2; rider++) {
      expect(previous[rider]).not.toBeNull();
      expect(next[rider]).not.toBeNull();
      expect(next[rider]! - previous[rider]!).toBeGreaterThan(0);
    }
    const difference = await worldRide.ghentMotion('restingLaneDifference');
    if (difference !== null && Math.abs(difference) > 1.6) sides.add(Math.sign(difference));
    previous = next;
    if (sides.size === 2 && i > 34) break;
  }
  expect(sides.size).toBe(2);
});

test('reduced motion holds the relay, the crowd and the bell on the last lap', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(ghentCourseMap, 4422, { api, bluetooth, page, worldRide });
  const read = () =>
    Promise.all(
      ['kuipkeFirstMetres', 'kuipkeSecondMetres', 'kuipkeBell', 'kuipkeFanHand'].map((key) =>
        worldRide.coursePose(key),
      ),
    );
  const held = await read();
  expect(held).not.toContain(null);
  await page.evaluate(
    () =>
      new Promise<void>((resolve) =>
        requestAnimationFrame(() =>
          requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
        ),
      ),
  );
  expect(await read()).toEqual(held);
  expect(held[2]).toBe(0);
});
