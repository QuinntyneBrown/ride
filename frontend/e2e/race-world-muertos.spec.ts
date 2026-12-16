// L2-2171. Each moving landmark follows the ride clock while it is in view.
import { muertosCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'Día de Muertos moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(muertosCourseMap, [
    ['giant catrina puppet', 1440, 'catrinaSway'],
    ['monarch dancer', 2680, 'wingTurn'],
    ['alebrije parade float', 5520, 'floatTravel'],
  ]),
);

test(
  'Día de Muertos pauses the Reforma drum, Catrina sleeve and monarch skirt',
  movingLandmarks(muertosCourseMap, [
    ['Reforma drumstick', 80, 'malletLift'],
    ['Catrina sleeve', 1440, 'sleeveTurn'],
    ['monarch skirt', 2680, 'skirtLift'],
  ]),
);

test(
  'Día de Muertos pauses the march, cart wheels and papel picado',
  movingLandmarks(muertosCourseMap, [
    ['drum corps beside the Ángel', 3960, 'marchStep'],
    ['alebrije cart wheel', 5520, 'cartRoll'],
    ['papel picado', 7470, 'paperSway'],
  ]),
);

test('Día de Muertos keeps the parade still with reduced motion', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await enterCourse(muertosCourseMap, 80, { page, api, bluetooth, worldRide });
  for (const [metres, part] of [
    [80, 'malletLift'],
    [1440, 'sleeveTurn'],
    [2680, 'skirtLift'],
    [3960, 'marchStep'],
    [5520, 'cartRoll'],
    [7470, 'paperSway'],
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
