// L2-166 AC27. The bike can rock under the rider without tipping the head on each frame.
import { brickyardCourseMap, yosemiteValleyCourseMap } from './fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from './fixtures/echelon';
import { startRace, stepUntil } from './fixtures/race';
import { expect, test } from './fixtures/test';

for (const [course, from] of [
  [yosemiteValleyCourseMap, 140],
  [brickyardCourseMap, 725],
] as const) {
  test(`${course.name} keeps the helmet level when pedalling stops`, async ({
    page,
    api,
    bluetooth,
    worldRide,
  }) => {
    await worldRide.pin('low', 'webgl2');
    await page.addInitScript(
      (from) =>
        Object.assign((window as unknown as { __wzWorldRide: object }).__wzWorldRide, {
          from,
          measureAnkle: true,
        }),
      from,
    );
    const race = await startRace(page, bluetooth, api, course.id, 'mode=solo', {
      catalogue: [course],
      world: true,
    });
    await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
    await bluetooth.notify(ECHELON_NOTIFY, resistanceFrame(14));
    for (const rpm of [80, 90, 0]) {
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
      await page.clock.runFor(128);
      const first = await worldRide.courseBike();
      const firstTilt = await worldRide.coursePose('helmetTilt');
      expect(firstTilt).not.toBeNull();
      for (let i = 1; i <= 6; i++) {
        await page.clock.runFor(128);
        const bike = await worldRide.courseBike();
        const tau = 2 * Math.PI;
        const turns = (bike.crankRadians - first.crankRadians + tau * 2) / tau;
        expect(turns % 1).toBeCloseTo(((rpm * i * 0.128) / 60) % 1, 2);
        const tilt = await worldRide.coursePose('helmetTilt');
        expect(tilt).not.toBeNull();
        expect(tilt).toBeLessThan(0.25);
        if (rpm === 0) expect(tilt).toBeCloseTo(firstTilt!, 3);
      }
    }
  });
}
