// L2-2151. Each moving landmark follows the ride clock while it is in view.
import { kwaremontCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(kwaremontCourseMap, [
    ['Kwaremont lion flag', 14650, 'kwaremontLion'],
    ['beer-tent spectator', 14120, 'marqueeFan'],
    ['village club banner', 13560, 'clubBanner'],
  ]),
);

test.describe('Kwaremont chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  test('follows the bike past the farm, cafés and marquees without turning across the rail', async ({
    api,
    bluetooth,
    page,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(kwaremontCourseMap, 80, { api, bluetooth, page, worldRide });
    const panel = await race.routePanel.boundingBox();
    expect(panel).not.toBeNull();
    let approachWidth = 0;
    for (const metres of [
      80, 115, 120, 124, 12840, 13560, 13584, 13585, 13588, 13589, 13592, 14120, 14146, 14148,
      14151, 14154, 14650, 15280, 15355,
    ]) {
      await worldRide.startAt(metres);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
      const left = await worldRide.coursePose('leftShoulderX');
      const right = await worldRide.coursePose('rightShoulderX');
      expect(left).not.toBeNull();
      expect(right).not.toBeNull();
      // Compare to the shoulder width on each approach. Turning across the rail
      // presents a side profile as the landmark comes level with the rider.
      const width = right! - left!;
      if ([80, 12840, 13560, 14120, 14650, 15280].includes(metres)) approachWidth = width;
      expect.soft(width, 'shoulders at ' + metres + ' m').toBeGreaterThan(0.7 * approachWidth);
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, 'tyre at ' + metres + ' m')
        .toBeLessThan(panel!.y - 12);
    }
  });
});
