// L2-2186. Each moving landmark follows the ride clock while it is in view.
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { pamplonaCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(pamplonaCourseMap, [
    ['Santo Domingo runner', 80, 'runnerStride'],
    ['rolled newspaper', 80, 'paperSwing'],
    ['Ayuntamiento flags', 1540, 'flagRipple'],
    ['Mercaderes balcony wave', 3160, 'waveAngle'],
    ['Estafeta balcony scarf', 5020, 'scarfFold'],
    ['Telefónica confetti', 7170, 'confettiDrop'],
    ['Plaza de Toros spectators', 9038, 'arenaWave'],
  ]),
);

test('Calle Mercaderes turns right into Calle Estafeta', async ({
  page,
  api,
  bluetooth,
  worldRide,
}) => {
  const course = page.waitForResponse(
    (response) => response.url().endsWith('/courses/pamplona.course.json') && response.ok(),
  );
  await enterCourse(pamplonaCourseMap, 3160, { page, api, bluetooth, worldRide });
  const road = (await (await course).json()) as {
    startIndex: number;
    step: number;
    points: number[];
  };
  const bearing = (metres: number) => {
    const i = 3 * (road.startIndex + Math.round(metres / road.step));
    return Math.atan2(
      road.points[i + 5]! - road.points[i + 2]!,
      road.points[i + 3]! - road.points[i]!,
    );
  };
  const angle = bearing(3196) - bearing(3164);
  const degrees = (Math.atan2(Math.sin(angle), Math.cos(angle)) * 180) / Math.PI;
  expect(degrees).toBeGreaterThan(84);
  expect(degrees).toBeLessThan(96);
});
