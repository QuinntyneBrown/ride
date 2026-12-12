// Opt-in comparison only. Each heading is measured relative to the Ibiza sun
// from the centreline tangent. Replay the same positions on either build.
import { writeFile } from 'node:fs/promises';
import { ibizaCourseMap } from '../fixtures/course';
import { startRace, stepUntil } from '../fixtures/race';
import { expect, test } from '../fixtures/test';

test.use({
  viewport: { width: 1024, height: 768 },
  hasTouch: true,
  deviceScaleFactor: 1,
  isMobile: true,
});

const stations = [
  ['grid', 0],
  ['000', 8420],
  ['045', 3356],
  ['090', 7296],
  ['135', 6164],
  ['180', 6504],
  ['225', 4944],
  ['270', 5192],
  ['315', 1388],
  ['bend', 2516],
  ['climb', 6288],
  ['finish', 8434],
] as const;
for (const tier of ['low', 'high'] as const) {
  for (const request of ['webgl2', 'auto'] as const) {
    test(
      'Ride One review ' + tier + ' ' + request,
      async ({ api, bluetooth, page, worldRide }, info) => {
        await worldRide.pin(tier, request);
        const race = await startRace(page, bluetooth, api, ibizaCourseMap.id, 'mode=solo', {
          world: true,
          catalogue: [ibizaCourseMap],
        });
        await stepUntil(page, () => expect(race.backend).toBeVisible({ timeout: 50 }));
        const backend = (await race.backend.innerText()).trim().toLowerCase().replaceAll(' ', '');
        if (request === 'webgl2') expect(backend).toBe('webgl2');
        test.skip(
          request === 'auto' && backend !== 'webgpu',
          'WebGPU unavailable, recorded separately with WebGL 2',
        );
        const samples = [];
        const selected = process.env['RIDE_VIEW'];
        const views = stations.filter(([name]) => !selected || name === selected);
        expect(views.length).toBeGreaterThan(0);
        for (const [name, metres] of views) {
          await worldRide.startAt(metres);
          await page.clock.runFor(112);
          expect(await worldRide.courseMetres()).toBeCloseTo(metres, 0);
          const path = info.outputPath(tier + '-' + backend + '-' + name + '.png');
          await page.screenshot({ scale: 'css', path });
          samples.push({
            name,
            metres,
            tier,
            backend,
            drawCalls: await worldRide.coursePose('drawCalls'),
            triangles: await worldRide.coursePose('triangles'),
            shadowOff: await worldRide.coursePose('shadowOff'),
            rearTyreY: (await worldRide.courseBike()).rearTyreY,
          });
        }
        await writeFile(info.outputPath('views.json'), JSON.stringify(samples, null, 2));
      },
    );
  }
}
