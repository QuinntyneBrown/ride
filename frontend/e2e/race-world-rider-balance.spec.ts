// L2-166 AC27. The bike can rock under the rider without tipping the head on each frame.
import {
  brickyardCourseMap,
  victoriaHarbourCourseMap,
  viennaRingCourseMap,
  westminsterRushCourseMap,
  wicklowGapCourseMap,
  winnatsPassCourseMap,
  winterludeOttawaCourseMap,
  yosemiteValleyCourseMap,
} from './fixtures/course';
import { ECHELON_NOTIFY, resistanceFrame, workoutFrame } from './fixtures/echelon';
import { startRace, stepUntil } from './fixtures/race';
import { expect, test } from './fixtures/test';

for (const [course, from] of [
  [yosemiteValleyCourseMap, 140],
  [victoriaHarbourCourseMap, 140],
  [victoriaHarbourCourseMap, 8580],
  [viennaRingCourseMap, 140],
  [viennaRingCourseMap, 2020],
  [westminsterRushCourseMap, 140],
  [westminsterRushCourseMap, 2380],
  [wicklowGapCourseMap, 6240],
  [winnatsPassCourseMap, 7060],
  [winterludeOttawaCourseMap, 4120],
  [brickyardCourseMap, 725],
] as const) {
  test(`${course.name} keeps the helmet level when pedalling stops from ${from} m`, async ({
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
    expect(await race.cadenceContrast()).toBeGreaterThanOrEqual(4.5);
    const targets = new Set(course.plan.segments.map((segment) => segment.cadenceAim));
    if (course.world !== 'winnats' && course.world !== 'wicklow') {
      for (const rpm of [80, 85, 90, 100]) targets.add(rpm);
    }
    targets.add(0);
    for (const rpm of targets) {
      await bluetooth.notify(ECHELON_NOTIFY, workoutFrame(rpm));
      await page.clock.runFor(128);
      const first = await worldRide.courseBike();
      const axis = course.world === 'westminster' && from === 140 ? 'helmetOnBike' : 'helmetTilt';
      const firstTilt = await worldRide.coursePose(axis);
      expect(firstTilt).not.toBeNull();
      for (let i = 1; i <= 6; i++) {
        await page.clock.runFor(128);
        const bike = await worldRide.courseBike();
        const tau = 2 * Math.PI;
        const turns = (bike.crankRadians - first.crankRadians + tau * 2) / tau;
        expect(turns % 1).toBeCloseTo(((rpm * i * 0.128) / 60) % 1, 2);
        const pitch = -0.22 - 0.2 * Math.cos(bike.crankRadians - 0.5);
        const ankle =
          0.09 -
          0.1725 * Math.sin(bike.crankRadians) +
          0.085 * Math.sin(pitch) +
          0.115 * Math.cos(pitch);
        expect(Math.abs(bike.ankleZ - ankle)).toBeLessThan(0.004);
        const slip = bike.wheelRadians - first.wheelRadians - (bike.metres - first.metres) / 0.34;
        expect(Math.atan2(Math.sin(slip), Math.cos(slip))).toBeCloseTo(0, 4);
        expect(Math.abs(bike.lean)).toBeLessThan(0.35);
        const tilt = await worldRide.coursePose('helmetTilt');
        expect(tilt).not.toBeNull();
        expect(tilt).toBeLessThan(0.25);
        if (rpm === 0) expect(await worldRide.coursePose(axis)).toBeCloseTo(firstTilt!, 3);
      }
    }
  });
}
