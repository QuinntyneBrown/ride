/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { ChicagoLakefront } from './chicago-lakefront';
import { RiderBody } from './rider-body';

const path = 'projects/ride/public/courses/lakefront';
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

const surfaceAt = (m: number, lakeSide: number) =>
  top(sceneMeshes, new Vector3().copy(course.place(m, -lakeSide)));

it('leaves water inside the three octagonal star docks at Belmont', () => {
  for (const metres of [1718, 1786, 1854]) {
    const at = course.place(metres, -32.5);
    const centre = new Vector3().copy(at);
    const water = top(sceneMeshes, centre);
    expect.soft(water).toBeCloseTo(surfaceAt(metres, 110), 1);
    // Eight rays from the open centre hit the raised floating dock before reaching the slips.
    let occupied = 0;
    for (let i = 0; i < 8; i++) {
      const a = at.heading + (i * Math.PI) / 4;
      const edge = centre.clone().addScaledVector(new Vector3(Math.cos(a), 0, -Math.sin(a)), 11.5);
      if (top(sceneMeshes, edge) - water > 0.22) occupied++;
    }
    expect.soft(occupied).toBe(8);
  }
});

it('opens the central passage from the trail to the beach between two raised stair towers', () => {
  const at = course.place(3580, -21);
  const point = new Vector3().copy(at);
  const across = new Vector3(-Math.cos(at.heading), 0, Math.sin(at.heading));
  const along = new Vector3(-Math.sin(at.heading), 0, -Math.cos(at.heading));
  const abovePath = (d: number) => top(sceneMeshes, point.clone().addScaledVector(along, d)) - at.y;
  for (const d of [-8, 8]) expect.soft(abovePath(d)).toBeGreaterThan(6);
  for (const h of [1.4, 2.2]) {
    const entry = point.clone().addScaledVector(across, -8);
    entry.y += h;
    expect
      .soft(new Raycaster(entry, across, 0, 16).intersectObjects(sceneMeshes, false).length)
      .toBe(0);
  }
  expect.soft(abovePath(0)).toBeGreaterThan(3);
});

it('steps down from the running path to a dry platform just above the water', () => {
  for (const m of [5676, 5708]) {
    const water = surfaceAt(m, 22);
    const heights = [5, 7.25, 8.5, 9.75, 11, 12.8].map((offset) => surfaceAt(m, offset) - water);
    expect.soft(Math.abs(heights[0]! + water - course.place(m).y)).toBeLessThan(0.1);
    for (let i = 1; i < heights.length; i++) {
      const drop = heights[i - 1]! - heights[i]!;
      expect.soft(drop).toBeGreaterThan(0.27);
      expect.soft(drop).toBeLessThan(0.59);
    }
    expect.soft(heights[5]).toBeGreaterThan(0.06);
    expect.soft(heights[5]).toBeLessThan(0.32);
  }
});

it('keeps benches and trees off the running path and clear of the six views', () => {
  const sites = (course.file.landscape ?? []).flatMap((group) =>
    Array.from(
      { length: group.sites.length / 3 },
      (_, i) => [group.sites[i * 3]!, group.sites[i * 3 + 1]!] as const,
    ),
  );
  expect(sites.length).toBeGreaterThan(0);
  const views = [80, 1780, 3540, 5680, 7840, 9940];
  expect(
    sites.filter(([m, lane]) => lane < 4 || views.some((view) => m > view - 18 && m < view + 80))
      .length,
  ).toBe(0);
});

async function ride(check: (shore: ChicagoLakefront) => void) {
  vi.stubGlobal('ProgressEvent', Event);
  vi.stubGlobal('Image', undefined);
  vi.stubGlobal('document', { createElement: () => ({ getContext: () => null }) });
  const loader = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  let shore: ChicagoLakefront | undefined;
  try {
    const glb = readFileSync('projects/ride/public/riders/rider.glb', 'base64');
    const body = await RiderBody.load('data:model/gltf-binary;base64,' + glb);
    shore = await ChicagoLakefront.load(course, body);
    check(shore);
  } finally {
    shore?.dispose();
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
}

it('replays the same stride, sail, rally and gondola positions after a seek', () =>
  ride((shore) => {
    const pose = (s: number, t: number): Record<string, number | null> => {
      shore.update(s, t);
      return { ...shore.report() };
    };
    for (const [s, key] of [
      [80, 'skatePush'],
      [80, 'runnerReach'],
      [1780, 'sailingMetres'],
      [3540, 'volleyballHeight'],
      [9940, 'pierWheelTurn'],
    ] as const) {
      const first = pose(s, 8.25);
      expect.soft(first[key]).toEqual(expect.any(Number));
      expect(pose(s, 8.25)).toEqual(first);
      expect.soft(pose(s, 8.47)[key]).not.toEqual(first[key]);
      const away = pose(4650, 17);
      if (s !== 80) expect.soft(away[key]).toBeNull();
      expect(pose(s, 8.25)).toEqual(first);
    }
    const heights = Array.from({ length: 240 }, (_, i) => pose(3540, i / 30)['volleyballHeight']!);
    expect.soft(Math.min(...heights)).toBeGreaterThan(0.08);
    expect.soft(Math.min(...heights)).toBeLessThan(1.5);
    expect.soft(Math.max(...heights)).toBeGreaterThan(3.25);
    expect.soft(Math.max(...heights)).toBeLessThan(7);
  }));

it('returns to the lane without a snap as each landmark passes the rider', () =>
  ride((shore) => {
    for (const centre of [80, 1780, 3540, 5680, 7840, 9940]) {
      const last = new Vector3(),
        view = new Vector3(),
        camera = new Vector3();
      let maxTurn = 0;
      for (let m = Math.max(0, centre - 130); m <= centre + 130; m += 0.25) {
        camera.copy(course.place(m - 4.45));
        camera.y += 1.8;
        const ahead = course.place(m + 14);
        shore.sightline(m, camera, ahead);
        view.copy(ahead).sub(camera).normalize();
        if (last.lengthSq()) maxTurn = Math.max(maxTurn, last.angleTo(view));
        last.copy(view);
      }
      expect.soft((maxTurn * 180) / Math.PI).toBeLessThan(0.72);
    }
  }));
