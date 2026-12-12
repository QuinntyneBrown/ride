// L2-064. A flamingo feeds in Chaxa and holds still on pause.
import { enterCourse } from './fixtures/landmarks';
import { atacamaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

for (const animal of ['flamingo', 'vicuña'] as const) {
  test(
    'the Atacama ' + animal + ' feeds and pauses with the race',
    async ({ api, bluetooth, page, worldRide }) => {
      const race = await enterCourse(atacamaCourseMap, animal === 'flamingo' ? 1180 : 2030, {
        page,
        api,
        bluetooth,
        worldRide,
      });
      const read = () =>
        animal === 'flamingo' ? worldRide.flamingoBillHeight() : worldRide.vicunaHeadHeight();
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
