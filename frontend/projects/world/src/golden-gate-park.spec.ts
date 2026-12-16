// Golden Gate Park (#2129). Probe the same exported surfaces a rider passes.
/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it } from 'vitest';
import { Course } from './course';

const path = 'projects/ride/public/courses/goldengate';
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

const height = (m: number, lane: number) => {
  const p = course.place(m, lane);
  return top(sceneMeshes, new Vector3().copy(p)) - p.y;
};

it('leaves room beside the skaters on both paths, including the old lamp sites', () => {
  for (const station of [1683, 3051, 5596, 6223]) {
    for (const side of [1, -1]) {
      for (const lane of [5.85, 6.7, 7.7]) {
        const z = height(station, side * lane);
        expect
          .soft(Math.abs(z - 0.11), 'path at ' + station + ', ' + side * lane)
          .toBeLessThan(0.05);
        // The shaft of a lamp can be hollow. Pass it at shoulder height as well.
        const p = course.place(station, side * lane);
        const f = new Vector3(-Math.sin(p.heading), 0, -Math.cos(p.heading));
        const shoulder = new Vector3().copy(p).addScaledVector(f, -1);
        shoulder.y += 1.25;
        const contacts = new Raycaster(shoulder, f, 0, 2).intersectObjects(sceneMeshes, false);
        expect.soft(contacts.length, 'shoulder at ' + station + ', ' + side * lane).toBe(0);
      }
    }
  }
});

it('keeps the trunks, benches and plantings outside the walking line', () => {
  for (const layer of course.file.landscape!) {
    const lanes = layer.sites.filter((_, index) => index % 3 === 1);
    expect.soft(Math.min(...lanes.map(Math.abs)), layer.model).toBeGreaterThan(8.65);
  }
});

it('passes the dome between the lower wings of the Conservatory', () => {
  const dome = height(205, 40);
  expect.soft(dome).toBeGreaterThan(17);
  for (const side of [-1, 1]) {
    const wing = height(205, 40 + side * 23);
    expect.soft(wing).toBeGreaterThan(6);
    expect.soft(wing).toBeLessThan(dome - 5);
  }
});

it('sees open water through both arches of Rustic Bridge, separated by a stone pier', () => {
  const p = course.place(1797, -32);
  const forward = new Vector3(-Math.sin(p.heading), 0, -Math.cos(p.heading));
  const span = new Vector3(-forward.z, 0, forward.x).applyAxisAngle(down, -0.42);
  const approach = new Vector3(span.z, 0, -span.x);
  const centre = new Vector3().copy(p).addScaledVector(forward, -9);
  const crosses = (metres: number, rise: number) => {
    const point = centre.clone().addScaledVector(span, metres).addScaledVector(approach, -4);
    point.y += rise;
    return new Raycaster(point, approach, 0, 8).intersectObjects(sceneMeshes, false).length > 0;
  };
  expect.soft(crosses(0, 0), 'central pier').toBe(true);
  for (const opening of [-6, 6]) {
    expect.soft(crosses(opening, 0), 'passage above the water').toBe(false);
    expect
      .soft(top(sceneMeshes, centre.clone().addScaledVector(span, opening)) - p.y, 'parapet')
      .toBeGreaterThan(2.5);
  }
});

it('keeps a concrete lip above the lake where the model boats launch', () => {
  const lip = height(3150, 13);
  const lake = height(3150, 18);
  expect.soft(lip - lake).toBeGreaterThan(0.1);
  expect.soft(lip - lake).toBeLessThan(0.55);
  expect.soft(lake).toBeCloseTo(-1.1, 1);
});

it('separates the bison from the path by an outer rail and a second fence', () => {
  for (const m of [4020, 4070, 4100]) {
    expect.soft(height(m, -9.1), 'timber rail').toBeGreaterThan(0.75);
    expect.soft(height(m, -11.2), 'inner wire').toBeGreaterThan(1.15);
    expect.soft(height(m, -10.15), 'between barriers').toBeLessThan(0.4);
  }
});

it('carries a gallery around the shingled tower and passes a two-storey Beach Chalet', () => {
  expect.soft(height(5670, -25), 'cap').toBeGreaterThan(21.6);
  for (const lane of [-33, -17]) {
    const deck = height(5670, lane);
    expect.soft(deck, 'gallery').toBeGreaterThan(5);
    expect.soft(deck, 'gallery').toBeLessThan(10);
  }
  expect.soft(height(6020, 31), 'chalet').toBeGreaterThan(7);
});
