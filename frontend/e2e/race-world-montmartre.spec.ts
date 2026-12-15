// L2-2167. Each moving landmark follows the ride clock while it is in view.
import { montmartreCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Montmartre moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(montmartreCourseMap, [
    ['Le Consulat terrace waiter', 80, 'waiterStep'],
    ['Place du Tertre painter', 4380, 'brushAngle'],
    ['Wallace fountain', 6020, 'waterPhase'],
  ]),
);

test(
  'Montmartre holds the street musician, picker and flag on pause',
  movingLandmarks(montmartreCourseMap, [
    ['accordion at La Maison Rose', 1580, 'bellowsWidth'],
    ['harvest pail beside the Clos', 2910, 'pailLift'],
    ['tricolour at the parvis', 7910, 'flagTurn'],
  ]),
);

test(
  'Montmartre holds both funicular cars on pause',
  movingLandmarks(montmartreCourseMap, [
    ['west car beside rue Foyatier', 6020, 'westCarHeight'],
    ['east car beside rue Foyatier', 6020, 'eastCarHeight'],
  ]),
);

test('Montmartre keeps all six scenes still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(montmartreCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'waiterStep'],
    [1580, 'bellowsWidth'],
    [2910, 'pailLift'],
    [4380, 'brushAngle'],
    [6020, 'waterPhase'],
    [6020, 'westCarHeight'],
    [6020, 'eastCarHeight'],
    [7910, 'flagTurn'],
  ] as const) {
    await worldRide.startAt(metres);
    await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
    const pose = () => worldRide.coursePose(part);
    await expect.poll(pose).not.toBeNull();
    const held = await pose();
    await page.evaluate(
      () =>
        new Promise<void>((done) => {
          requestAnimationFrame(() =>
            requestAnimationFrame(() => requestAnimationFrame(() => done())),
          );
        }),
    );
    expect(await pose(), part).toBe(held);
  }
});

test.describe('Montmartre chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });

  test('keeps the bicycle clear of the route panel and eases past La Maison Rose', async ({
    api,
    page,
    bluetooth,
    worldRide,
  }) => {
    await page.emulateMedia({ reducedMotion: 'no-preference' });
    const race = await enterCourse(montmartreCourseMap, 80, { api, page, bluetooth, worldRide });
    const panel = await race.routePanel.boundingBox();
    let previous = 0;
    for (const m of [80, 1580, 1608, 1609, 1610, 1611, 1612, 2910, 4380, 6020, 7910]) {
      await worldRide.startAt(m);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
      expect
        .soft((await worldRide.courseBike()).rearTyreY * 768, String(m))
        .toBeLessThan(panel!.y - 12);
      const distance = await worldRide.coursePose('chaseDistance');
      expect(distance).not.toBeNull();
      if (m > 1608 && m <= 1612)
        expect.soft(Math.abs(distance! - previous), 'chase step at ' + m).toBeLessThan(0.4);
      previous = distance!;
    }
  });
});
