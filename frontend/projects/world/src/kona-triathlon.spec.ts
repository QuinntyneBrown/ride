/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { KonaTriathlon } from './kona-triathlon';
import { RiderBody } from './rider-body';

const path = 'projects/ride/public/courses/kona';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
const sceneMeshes: Mesh[] = [];
beforeAll(async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh)) return;
    sceneMeshes.push(mesh);
    for (const material of [mesh.material].flat()) material.side = DoubleSide;
  });
});

afterAll(() => {
  for (const mesh of sceneMeshes) {
    mesh.geometry.dispose();
    for (const material of [mesh.material].flat()) material.dispose();
  }
});

const down = new Vector3(0, -1, 0);
function top(meshes: Mesh[], at: Vector3) {
  const hit = new Raycaster(at.clone().addScaledVector(down, -80), down, 0, 160).intersectObjects(
    meshes,
    false,
  )[0];
  return hit?.point.y ?? -Infinity;
}

const surfaceAt = (m: number, seaward: number) =>
  top(sceneMeshes, new Vector3().copy(course.place(m, -seaward)));

const aboveRoad = (m: number, seaward: number) => surfaceAt(m, seaward) - course.place(m).y;

it('keeps the airport tower and belfry high above the low skyline on opposite sides of the road', () => {
  expect.soft(aboveRoad(210, 62)).toBeGreaterThan(23);
  expect.soft(aboveRoad(210, 42)).toBeLessThan(9);
  expect.soft(aboveRoad(9470, -16)).toBeGreaterThan(27);
});

it('holds the coral message above the shoulder and the Hawi tents below the shop roofs', () => {
  expect.soft(aboveRoad(1546, -12) - aboveRoad(1546, -7)).toBeGreaterThan(2.4);
  const tent = aboveRoad(4942, 9);
  expect.soft(tent).toBeGreaterThan(2.4);
  expect.soft(aboveRoad(4942, 17)).toBeGreaterThan(tent + 2);
});

it('keeps the race line clear under the finish and the full shoulder open at the handoff', () => {
  for (const m of [4860, 4920, 4998, 9852]) {
    const p = course.place(m);
    const across = new Vector3(Math.cos(p.heading), 0, -Math.sin(p.heading));
    for (const h of [0.25, 1.3, 2.2]) {
      const start = new Vector3().copy(p).addScaledVector(across, -4.62);
      start.y += h;
      expect(
        new Raycaster(start, across, 0, 9.24).intersectObjects(sceneMeshes, false),
      ).toHaveLength(0);
    }
  }
  expect(aboveRoad(9852, 0)).toBeGreaterThan(4);
});

async function ride(check: (race: KonaTriathlon) => void) {
  vi.stubGlobal('ProgressEvent', Event);
  vi.stubGlobal('Image', undefined);
  // Only the mirage requires a pixel buffer. Optional kit textures can use their colour fallback.
  vi.stubGlobal('document', {
    createElement: () => ({
      width: 0,
      height: 0,
      getContext() {
        if (this.height !== 32) return null;
        return {
          createImageData: (width: number, height: number) => ({
            data: new Uint8ClampedArray(width * height * 4),
          }),
          putImageData: vi.fn(),
        };
      },
    }),
  });
  const loader = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  let race: KonaTriathlon | undefined;
  try {
    const glb = readFileSync('projects/ride/public/riders/rider.glb', 'base64');
    const body = await RiderBody.load('data:model/gltf-binary;base64,' + glb);
    race = await KonaTriathlon.load(course, body);
    check(race);
  } finally {
    race?.dispose();
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
}

it('keeps the beacon on its four-second sweep and replays each moving landmark after a seek', () =>
  ride((race) => {
    const pose = (s: number, t: number): Record<string, number | null> => {
      race.update(s, t);
      return { ...race.report() };
    };
    for (const [s, key] of [
      [4920, 'bottleHeight'],
      [7300, 'beaconGlow'],
      [9510, 'flagTip'],
    ] as const) {
      const first = pose(s, 8.25);
      expect.soft(first[key]).toEqual(expect.any(Number));
      expect(pose(s, 8.25)).toEqual(first);
      expect.soft(pose(s, 8.47)[key]).not.toEqual(first[key]);
      expect.soft(pose(0, 17)[key]).toBeNull();
      expect.soft(pose(s, 8.25)).toEqual(first);
    }
    const light = (t: number) => pose(7300, t)['beaconGlow']!;
    const cycle = Array.from({ length: 80 }, (_, i) => light(i / 20));
    expect.soft(Math.max(...cycle) - Math.min(...cycle)).toBeGreaterThan(0.6);
    expect.soft(cycle.filter((v, i) => v > 0.55 && cycle[(i + 79) % 80]! <= 0.55)).toHaveLength(1);
    for (const t of [0.15, 0.45, 1.5, 2.75, 3.85])
      expect.soft(light(t)).toBeCloseTo(light(t + 4), 5);
  }));

it('returns to the lane without a snap as each landmark passes the rider', () =>
  ride((race) => {
    for (const centre of [80, 1530, 3240, 4920, 7300, 9510, 9800]) {
      const last = new Vector3(),
        view = new Vector3(),
        camera = new Vector3();
      let maxTurn = 0;
      for (let m = Math.max(0, centre - 130); m <= centre + 130; m += 0.25) {
        camera.copy(course.place(m - 4.45));
        camera.y += 1.8;
        const ahead = course.place(m + 14);
        race.sightline(m, camera, ahead);
        view.copy(ahead).sub(camera).normalize();
        if (last.lengthSq()) maxTurn = Math.max(maxTurn, last.angleTo(view));
        last.copy(view);
      }
      expect.soft((maxTurn * 180) / Math.PI).toBeLessThan(0.72);
    }
  }));
