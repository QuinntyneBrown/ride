// L2-2143. Each moving landmark follows the ride clock while it is in view.
import { jaipurCourseMap } from './fixtures/course';
import { enterCourse, movingLandmarks } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

test(
  'moving landmarks follow the ride clock and hold on pause',
  movingLandmarks(jaipurCourseMap, [
    ['Holi dancer', 4580, 'throwHeight'],
    ['bazaar rickshaw', 6210, 'rickshawPosition'],
    ['gulal cloud', 4580, 'powderRise'],
  ]),
);

test('the left-hand auto travels forward along Johari Bazaar', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(jaipurCourseMap, 6210, { api, bluetooth, page, worldRide });
  const position = () => worldRide.coursePose('rickshawPosition');
  await expect.poll(position).not.toBeNull();
  // The rider and the left-hand traffic both travel towards increasing X here.
  const first = await position();
  if (first === null) throw new Error('No auto-rickshaw in the market');
  await expect.poll(position).toBeGreaterThan(first + 0.1);
});
