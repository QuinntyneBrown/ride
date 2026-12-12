// L2-064. A jogger runs up the east steps and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { artMuseumCourseMap } from './fixtures/course';
import { startRace } from './fixtures/race';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from './fixtures/echelon';
import { expect, test } from './fixtures/test';

for (const cue of ['jogger', 'flag'] as const) {
  test(
    'the Philadelphia ' + cue + ' moves and pauses with the race',
    async ({ api, bluetooth, page, worldRide }) => {
      const race = await enterCourse(artMuseumCourseMap, cue === 'jogger' ? 1840 : 230, {
        page,
        api,
        bluetooth,
        worldRide,
      });
      const read = () =>
        cue === 'jogger' ? worldRide.joggerHeight() : worldRide.flagDisplacement();
      const samples: number[] = [];
      await expect
        .poll(async () => {
          const metres = await read();
          if (metres !== null) samples.push(metres);
          return Math.max(...samples) - Math.min(...samples);
        })
        .toBeGreaterThan(0.09);
      await race.pause.click();
      await expect(race.resume).toBeVisible();
      const held = await read();
      await page.evaluate(
        () =>
          new Promise<void>((resolve) =>
            requestAnimationFrame(() =>
              requestAnimationFrame(() => requestAnimationFrame(() => resolve())),
            ),
          ),
      );
      expect(await read()).toBe(held);
      await race.resume.click();
      await expect.poll(read).not.toBe(held);
    },
  );
}

test('the route panel shows a climb on the first museum staircase by ridden distance', async ({
  page,
  bluetooth,
  api,
}) => {
  const race = await startRace(page, bluetooth, api, artMuseumCourseMap.id, 'mode=solo', {
    catalogue: [artMuseumCourseMap],
  });
  await expect(race.grade).toHaveText('+0.0%');
  await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(18));
  for (let second = 0; second < 180; second++) {
    if (parseFloat((await race.distance.textContent())!) >= 1.84) break;
    await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(90));
    await page.clock.fastForward(1000);
  }
  expect(parseFloat((await race.grade.textContent())!)).toBeGreaterThan(10);
});
