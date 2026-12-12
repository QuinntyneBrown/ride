// L2-064. The Algarve boats rise on the swell with the race clock.
import { enterCourse } from './fixtures/landmarks';
import { algarveCourseMap } from './fixtures/course';
import { expect, test } from './fixtures/test';

test('the moored fishing boats move on the Algarve cove', async ({
  api,
  bluetooth,
  page,
  worldRide,
}) => {
  await enterCourse(algarveCourseMap, 0, { api, bluetooth, page, worldRide });
  const samples: number[] = [];
  await expect
    .poll(async () => {
      const height = await worldRide.boatHeight();
      if (height !== null) samples.push(height);
      return Math.max(...samples) - Math.min(...samples);
    })
    .toBeGreaterThan(0.05);
});
