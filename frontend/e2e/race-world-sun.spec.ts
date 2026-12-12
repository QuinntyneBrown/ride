import { ibizaCourseMap, zoncolanOvaroCourseMap } from './fixtures/course';
import { enterCourse } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

// Given the player in daylight, when the road bends and rises, the moving
// rider's figure is projected along the sun onto the road under the bike.
for (const [map, places] of [
  [ibizaCourseMap, [0, 960, 3060, 7420]],
  [zoncolanOvaroCourseMap, [140, 4910, 12180]],
] as const) {
  test(
    map.name + ' projects the rider away from the sun through changes of bearing',
    async ({ api, bluetooth, page, worldRide }) => {
      await enterCourse(map, 0, { api, bluetooth, page, worldRide });
      let last = 0;
      for (const m of places) {
        await worldRide.startAt(m);
        await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
        await expect.poll(() => worldRide.coursePose('shadowFigures')).toBeGreaterThan(last);
        last = (await worldRide.coursePose('shadowFigures'))!;
        expect(await worldRide.coursePose('shadowOff')).toBeCloseTo(0, 1);
        const reach = await worldRide.coursePose('shadowReach');
        if (map.world === 'ibiza') expect(reach).toBeCloseTo((1.65 * 70) / 34, 1);
        else expect(reach).toBeCloseTo((1.65 * Math.sqrt(1 - 0.65 ** 2)) / 0.65, 1);
      }
    },
  );
}
