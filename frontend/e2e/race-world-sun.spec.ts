import {
  adelaideCourseMap,
  austinCourseMap,
  blackpoolCourseMap,
  docklandsCourseMap,
  ibizaCourseMap,
  zoncolanOvaroCourseMap,
} from './fixtures/course';
import { enterCourse } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

// L2-166 AC16. These night courses have a directional light and no street lamp layout.
for (const map of [austinCourseMap, blackpoolCourseMap]) {
  test(
    map.name + ' projects a moving rider shadow at night',
    async ({ api, bluetooth, page, worldRide }) => {
      await enterCourse(map, 594, { api, bluetooth, page, worldRide });
      const first = await worldRide.coursePose('shadowFigures');
      await worldRide.startAt(640);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(640, 0);
      await expect.poll(() => worldRide.coursePose('shadowFigures')).toBeGreaterThan(first!);
      expect(await worldRide.coursePose('shadowOff')).toBeCloseTo(0, 1);
      const reach = await worldRide.coursePose('shadowReach');
      expect(reach).toBeGreaterThan(0);
      expect(reach).toBeLessThanOrEqual(1.65);
    },
  );
}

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

// Given a sunlit road, the scenery shades the same patch as the rider moves,
// then a new stretch comes into sunlight without dragging shade down the road.
for (const map of [ibizaCourseMap, adelaideCourseMap]) {
  test(
    map.name + ' keeps scenery shade fixed to the road',
    async ({ api, page, bluetooth, worldRide }) => {
      await enterCourse(map, 82, { api, page, bluetooth, worldRide });
      expect(await worldRide.drawnCourseSections('Ground')).toBeGreaterThan(0);
      const centre = () => worldRide.coursePose('shadeCentre');
      const first = await centre();
      expect(first).toBeGreaterThan(82);
      await worldRide.startAt(86);
      await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(86, 0);
      expect(await centre()).toBe(first);
      await worldRide.startAt(132);
      await expect.poll(centre).toBeGreaterThan(first!);
    },
  );
}

test('the night ride in Docklands keeps the street lamps as its light source', async ({
  api,
  page,
  bluetooth,
  worldRide,
}) => {
  await enterCourse(docklandsCourseMap, 80, { api, page, bluetooth, worldRide });
  expect(await worldRide.coursePose('shadeCentre')).toBe(0);
  expect(await worldRide.coursePose('shadowFigures')).toBe(0);
});

test.describe('Ibiza chase view', () => {
  test.use({ viewport: { width: 1024, height: 768 }, hasTouch: true });
  for (const reduced of [false, true]) {
    test(
      reduced
        ? 'reduced motion keeps a fixed chase distance'
        : 'the grid and finish ease toward the rider without covering the tyre',
      async ({ api, page, bluetooth, worldRide }) => {
        await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' });
        const race = await enterCourse(ibizaCourseMap, 0, { api, page, bluetooth, worldRide });
        const panel = await race.routePanel.boundingBox();
        const distances: number[] = [];
        for (const m of [0, 22, 50, 8355, 8399, 8434]) {
          await worldRide.startAt(m);
          await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(m, 0);
          expect((await worldRide.courseBike()).rearTyreY * 768, String(m)).toBeLessThan(
            panel!.y - 12,
          );
          distances.push((await worldRide.coursePose('chaseDistance'))!);
        }
        const [start, out, cruise, home, approach, finish] = distances;
        if (reduced) {
          for (const d of distances) expect(d).toBeCloseTo(cruise, 1);
        } else {
          expect(start).toBeLessThan(out);
          expect(out).toBeLessThan(cruise);
          expect(home).toBeGreaterThan(approach);
          expect(approach).toBeGreaterThan(finish);
        }
      },
    );
  }
});
