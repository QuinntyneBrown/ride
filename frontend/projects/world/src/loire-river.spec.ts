/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { LoireRiver } from './loire-river';
import { RiderBody } from './rider-body';

const path = 'projects/ride/public/courses/loire';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));
const stone: Mesh[] = [];
const water: Mesh[] = [];
const fields: Mesh[] = [];

beforeAll(async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  scene.traverse((mesh) => {
    if (!(mesh instanceof Mesh)) return;
    for (const material of [mesh.material].flat()) material.side = DoubleSide;
    if (mesh.name.startsWith('LoireMasonry')) stone.push(mesh);
    if (mesh.name.startsWith('Sea')) water.push(mesh);
    if (mesh.name.startsWith('LoireBanks')) fields.push(mesh);
  });
});

afterAll(() => {
  for (const mesh of [...stone, ...water, ...fields]) {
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

it('separates the keep of Chambord from the wings, the moat and the gardens', () => {
  const centre = course.place(2191, 49);
  const height = (along: number, left: number, meshes = stone) => {
    const h = centre.heading - 0.13;
    const point = new Vector3(
      centre.x - Math.sin(h) * along - Math.cos(h) * left,
      centre.y,
      centre.z - Math.cos(h) * along + Math.sin(h) * left,
    );
    return top(meshes, point) - centre.y;
  };
  expect.soft(height(0, 0)).toBeGreaterThan(37);
  for (const side of [-1, 1]) {
    expect.soft(height(side * 32, 0)).toBeGreaterThan(8);
    expect.soft(height(side * 32, 0)).toBeLessThan(23);
    expect.soft(height(side * 32, 20, water)).toBeGreaterThan(-1);
    expect.soft(height(side * 32, 20, water)).toBeGreaterThan(height(side * 32, 20, fields));
  }
});

it('crosses the Cher on five spans with daylight between the piers', () => {
  // Cast across the full depth of the gallery at boat and window heights.
  const p = course.place(6639, -63);
  const h = p.heading - 0.73;
  const along = new Vector3(-Math.sin(h), 0, -Math.cos(h));
  const across = new Vector3(-Math.cos(h), 0, Math.sin(h));
  const waterline = top(water, new Vector3().copy(p));
  expect(Number.isFinite(waterline)).toBe(true);
  const solid = (u: number, above: number) => {
    const origin = new Vector3(p.x, waterline + above, p.z)
      .addScaledVector(along, u)
      .addScaledVector(across, -8);
    return new Raycaster(origin, across, 0, 16).intersectObjects(stone, false).length > 0;
  };
  for (const u of [-24, -12, 0, 12, 24]) {
    expect.soft(solid(u, 2)).toBe(false);
    expect.soft(solid(u, 8)).toBe(true);
  }
  for (const u of [-30, -18, -6, 6, 18, 30]) expect.soft(solid(u, 2)).toBe(true);
});

it('keeps the riverbank clear of planted models and the six sightlines open', () => {
  let count = 0;
  let bad = 0;
  for (const group of course.file.landscape ?? []) {
    for (let i = 0; i < group.sites.length; i += 3) {
      count++;
      const m = group.sites[i]!,
        lane = group.sites[i + 1]!;
      if (
        Math.abs(lane) < 3.1 ||
        lane < -5.9 ||
        [80, 2120, 4320, 6580, 8920, 11600].some((view) => m > view - 20 && m < view + 85)
      )
        bad++;
    }
  }
  expect(count).toBeGreaterThan(0);
  expect(bad).toBe(0);
});

it('replays the canoe, terns and toue on seek and clears their motion when out of sight', async () => {
  // Three dispatches progress events even for the local rider data URL in Node.
  vi.stubGlobal('ProgressEvent', Event);
  vi.stubGlobal('Image', undefined);
  vi.stubGlobal('document', { createElement: () => ({ getContext: () => null }) });
  const loader = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  let river: LoireRiver | undefined;
  try {
    const glb = readFileSync('projects/ride/public/riders/rider.glb', 'base64');
    const body = await RiderBody.load('data:model/gltf-binary;base64,' + glb);
    river = await LoireRiver.load(course, body);
    const pose = (m: number, t: number) => {
      river!.update(m, t);
      const report: Record<string, number | null> = { ...river!.report() };
      return report;
    };
    for (const [station, part] of [
      [80, 'ternWing'],
      [6580, 'paddleAngle'],
      [8920, 'sailBillow'],
      [11600, 'ternWing'],
    ] as const) {
      const start = pose(station, 30);
      expect.soft(start[part]).toEqual(expect.any(Number));
      expect(pose(station, 30)).toEqual(start);
      expect.soft(pose(station, 30.2)[part]).not.toEqual(start[part]);
      expect.soft(pose(4000, 0)[part]).toBeNull();
      expect(pose(station, 30)).toEqual(start);
    }
  } finally {
    river?.dispose();
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
});
