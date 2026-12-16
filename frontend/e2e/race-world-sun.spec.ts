import {
  adelaideCourseMap,
  austinCourseMap,
  blackpoolCourseMap,
  docklandsCourseMap,
  ibizaCourseMap,
  edinburghCourseMap,
  engadinCourseMap,
  etnaCourseMap,
  fensCourseMap,
  fishhillCourseMap,
  fujiCourseMap,
  furkaCourseMap,
  galibierCourseMap,
  gardenaCourseMap,
  graniteCourseMap,
  itenCourseMap,
  kwaremontCourseMap,
  napaCourseMap,
  mountWashingtonCourseMap,
  monacoCourseMap,
  maunakeaCourseMap,
  machupicchuCourseMap,
  lakeLouiseCourseMap,
  koppenbergCourseMap,
  junkanooCourseMap,
  hooverCourseMap,
  grandcanyonCourseMap,
  gizaCourseMap,
  nottingHillCourseMap,
  overseasCourseMap,
  okinawaCourseMap,
  pamplonaCourseMap,
  penllechCourseMap,
  pikeplaceCourseMap,
  playgroundCourseMap,
  poggioCourseMap,
  pragueCourseMap,
  prospectCourseMap,
  provenceCourseMap,
  pueblosCourseMap,
  quebecCourseMap,
  redouteCourseMap,
  romeCourseMap,
  route66CourseMap,
  saguaroCourseMap,
  sambadromeCourseMap,
  santamonicaCourseMap,
  seaPointCourseMap,
  sellaCourseMap,
  serpentineCourseMap,
  sevenSistersCourseMap,
  sfhillsCourseMap,
  victoriaHarbourCourseMap,
  viennaRingCourseMap,
  westminsterRushCourseMap,
  wicklowGapCourseMap,
  winnatsPassCourseMap,
  winterludeOttawaCourseMap,
  yosemiteValleyCourseMap,
  zoncolanOvaroCourseMap,
} from './fixtures/course';
import { prairieCourseMap } from './fixtures/race-effort';
import { enterCourse } from './fixtures/landmarks';
import { expect, test } from './fixtures/test';

// Check the actual rider and projected strip against the surface heights in the
// course meshes, in millimetres above the route used to calculate grade.
for (const [map, samples] of [
  [
    victoriaHarbourCourseMap,
    [
      [140, 50],
      [1720, 50],
      [3380, 50],
      [5160, 50],
      [7180, 50],
      [9180, 50],
    ],
  ],
  [
    viennaRingCourseMap,
    [
      [140, 40],
      [1190, 40],
      [2020, 40],
      [2550, 40],
      [3120, 40],
      [4710, 40],
      [5440, 40],
    ],
  ],
  [
    westminsterRushCourseMap,
    [
      [140, 50],
      [430, 50],
      [1220, 50],
      [2380, 50],
      [4620, 50],
      [6120, 50],
    ],
  ],
  [
    wicklowGapCourseMap,
    [
      [140, 56],
      [3060, 56],
      [6240, 56],
      [8680, 56],
      [10150, 56],
      [14870, 56],
    ],
  ],
  [
    winnatsPassCourseMap,
    [
      [140, 51],
      [4853, 132],
      [6380, 51],
      [7060, 51],
      [7878, 132],
      [9860, 51],
    ],
  ],
  [
    winterludeOttawaCourseMap,
    [
      [140, 41],
      [2292, 41],
      [4120, 41],
      [7740, 41],
      [11340, 41],
    ],
  ],
  [
    yosemiteValleyCourseMap,
    [
      [140, 55],
      [2900, 55],
      [9640, 55],
    ],
  ],
  [
    edinburghCourseMap,
    [
      [80, 90],
      [2570, 90],
    ],
  ],
  [
    engadinCourseMap,
    [
      [80, 70],
      [12820, 70],
    ],
  ],
  [
    etnaCourseMap,
    [
      [80, 92],
      [10750, 92],
    ],
  ],
  [
    fensCourseMap,
    [
      [80, 65],
      [10720, 65],
    ],
  ],
  [
    fishhillCourseMap,
    [
      [80, 95],
      [3720, 95],
    ],
  ],
  [
    fujiCourseMap,
    [
      [80, 95],
      [12910, 95],
    ],
  ],
  [
    furkaCourseMap,
    [
      [80, 95],
      [12280, 95],
    ],
  ],
  [
    galibierCourseMap,
    [
      [80, 95],
      [18420, 95],
    ],
  ],
  [
    gardenaCourseMap,
    [
      [80, 95],
      [5430, 95],
    ],
  ],
  [
    graniteCourseMap,
    [
      [80, 65],
      [6240, 65],
    ],
  ],
  [
    kwaremontCourseMap,
    [
      [80, 90],
      [14120, 90],
    ],
  ],
  [
    napaCourseMap,
    [
      [80, 25],
      [1460, 25],
      [3120, 25],
      [4630, 25],
      [6180, 25],
      [7840, 25],
    ],
  ],
  [
    mountWashingtonCourseMap,
    [
      [80, 25],
      [3620, 25],
      [6370, 25],
      [8490, 25],
      [10320, 25],
      [12310, 25],
    ],
  ],
  [
    monacoCourseMap,
    [
      [80, 8],
      [1620, 8],
      [3220, 8],
      [4860, 8],
      [6540, 8],
      [9320, 8],
    ],
  ],
  [
    maunakeaCourseMap,
    [
      [80, 0],
      [4420, 0],
      [8980, 0],
      [14740, 0],
      [21960, 0],
      [25240, 0],
    ],
  ],
  [
    machupicchuCourseMap,
    [
      [80, 0],
      [1740, 0],
      [3880, 0],
      [6220, 0],
      [8400, 0],
      [10370, 0],
    ],
  ],
  [
    lakeLouiseCourseMap,
    [
      [80, 0],
      [1220, 0],
      [2680, 0],
      [4140, 0],
      [5860, 0],
      [7520, 0],
    ],
  ],
  [
    koppenbergCourseMap,
    [
      [80, 35],
      [1060, 35],
      [2390, 35],
      [3740, 35],
      [4900, 35],
      [5320, 35],
    ],
  ],
  [
    junkanooCourseMap,
    [
      [80, 0],
      [2310, 0],
      [4760, 0],
      [7240, 0],
      [9480, 0],
      [12120, 0],
    ],
  ],
  [
    itenCourseMap,
    [
      [80, 37],
      [2840, 37],
      [5610, 37],
      [8720, 37],
      [12810, 37],
      [16940, 37],
    ],
  ],
  [
    hooverCourseMap,
    [
      [80, 15],
      [2310, 15],
      [4340, 15],
      [4910, 15],
      [5090, 15],
      [10630, 15],
    ],
  ],
  [
    grandcanyonCourseMap,
    [
      [80, 10],
      [2050, 10],
      [4480, 10],
      [7220, 10],
      [10160, 10],
      [13240, 10],
    ],
  ],
  [
    gizaCourseMap,
    [
      [80, 24],
      [1430, 24],
      [2950, 24],
      [4560, 24],
      [6820, 24],
      [9120, 24],
    ],
  ],
  [
    nottingHillCourseMap,
    [
      [80, 72],
      [3090, 72],
    ],
  ],
  [
    overseasCourseMap,
    [
      [80, 39],
      [1510, 39],
      [2870, 39],
      [4420, 39],
      [6310, 39],
      [8020, 39],
    ],
  ],
  [
    okinawaCourseMap,
    [
      [80, 30],
      [2760, 30],
      [5470, 30],
      [8910, 30],
      [11830, 30],
      [16190, 30],
    ],
  ],
  [
    pamplonaCourseMap,
    [
      [80, 60],
      [5020, 60],
    ],
  ],
  [
    penllechCourseMap,
    [
      [80, 38],
      [3420, 38],
      [10860, 38],
      [11120, 38],
      [11200, 38],
      [11209.5, 38],
      [11214, 38],
      [13680, 38],
    ],
  ],
  [
    pikeplaceCourseMap,
    [
      [80, 63],
      [3380, 63],
    ],
  ],
  [
    playgroundCourseMap,
    [
      [80, 57],
      [890, 57],
    ],
  ],
  [
    poggioCourseMap,
    [
      [80, 55],
      [4820, 55],
    ],
  ],
  [pragueCourseMap, [[80, 80]]],
  [prairieCourseMap, [[80, 60]]],
  [
    prospectCourseMap,
    [
      [80, 60],
      [1240, 60],
      [2860, 60],
      [4060, 60],
      [5130, 60],
      [6200, 60],
      [11920, 60],
    ],
  ],
  [provenceCourseMap, [[80, 65]]],
  [pueblosCourseMap, [[80, 64]]],
  [
    quebecCourseMap,
    [
      [80, 140],
      [4630, 210],
      [11242.5, 210],
    ],
  ],
  [redouteCourseMap, [[80, 80]]],
  [romeCourseMap, [[80, 120]]],
  [route66CourseMap, [[80, 94]]],
  [saguaroCourseMap, [[80, 100]]],
  [
    sambadromeCourseMap,
    [
      [351, 100],
      [2218, 100],
      [4084, 100],
      [5951, 100],
    ],
  ],
  [santamonicaCourseMap, [[80, 80]]],
  [
    seaPointCourseMap,
    [
      [80, 120],
      [1940, 120],
    ],
  ],
  [
    sellaCourseMap,
    [
      [80, 110],
      [9740, 110],
    ],
  ],
  [
    serpentineCourseMap,
    [
      [80, 90],
      [4510, 90],
    ],
  ],
  [
    sevenSistersCourseMap,
    [
      [100, 95],
      [5450, 95],
    ],
  ],
  [
    sfhillsCourseMap,
    [
      [100, 100],
      [6720, 100],
    ],
  ],
] as const) {
  test(
    map.name + ' keeps the tyres and shadow on the paving',
    async ({ api, bluetooth, page, worldRide }) => {
      await enterCourse(map, 0, { api, bluetooth, page, worldRide });
      for (const [metres, millimetres] of samples) {
        await worldRide.startAt(metres);
        await expect.poll(() => worldRide.courseMetres()).toBeCloseTo(metres, 0);
        const tyre = await worldRide.coursePose('tyreAboveRoute');
        const strip = await worldRide.coursePose('shadowAboveRoute');
        expect(tyre).not.toBeNull();
        expect(strip).not.toBeNull();
        expect
          .soft(Math.abs(tyre! * 1000 - millimetres), 'wheel gap at ' + metres)
          .toBeLessThan(20);
        expect.soft(strip! * 1000, 'shadow above paving at ' + metres).toBeGreaterThan(millimetres);
        expect
          .soft(strip! * 1000, 'shadow near paving at ' + metres)
          .toBeLessThan(millimetres + 65);
      }
    },
  );
}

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
