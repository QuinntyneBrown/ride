// Ghent Six-Day (#2125). Probe the same exported surfaces a rider passes.
/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it } from 'vitest';
import { Course } from './course';

const path = 'projects/ride/public/courses/ghent';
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
function top(x: number, z: number, from: number, depth = 5) {
  const ray = new Raycaster(new Vector3(x, from, z), down, 0, depth);
  return ray.intersectObjects(sceneMeshes, false)[0]?.point.y ?? -Infinity;
}

function surface(metres: number, lane: number, eye = 3) {
  const p = course.place(metres, lane);
  return top(p.x, p.z, eye);
}

it('keeps the apron above the infield through the two turns', () => {
  for (const m of [0, 18, 40, 62, 83, 100, 124, 147, 165]) {
    const edge = surface(m, -1.35);
    const foot = surface(m, -2.32);
    expect.soft(foot, 'deck at ' + m).toBeGreaterThan(0.1);
    expect.soft(Math.abs(foot - edge), 'slope of the apron at ' + m).toBeLessThan(0.12);
  }
});

it('keeps the barrier at hand height above the apron, clear of the racing line', () => {
  for (const m of [9, 40, 87, 124, 148]) {
    const rail = surface(m, -2.6) - surface(m, -2.32);
    expect.soft(rail).toBeGreaterThan(0.95);
    expect.soft(rail).toBeLessThan(1.3);
    expect.soft(Math.abs(surface(m, 0) - course.place(m).y)).toBeLessThan(0.08);
  }
});

it('leaves room to pedal from the black line to the high resting line', () => {
  for (const m of [0, 16, 24, 42, 65, 85, 100, 122, 146, 164]) {
    for (const lane of [0.2, 1.42, 3.05, 4.32]) {
      const p = course.place(m, lane);
      const y = top(p.x, p.z, p.y + 2.1);
      expect.soft(Math.abs(y - p.y), m + ' m in lane ' + lane).toBeLessThan(0.09);
    }
  }
});

it('puts a continuous counter at standing height in the middle of the floor', () => {
  const floor = top(0, 0, -0.2);
  expect(floor).toBeGreaterThan(-0.8);
  for (const x of [-4.6, -2.3, 2.3, 4.6]) {
    const height = top(x, 0, 1.9) - floor;
    expect.soft(height).toBeGreaterThan(1);
    expect.soft(height).toBeLessThan(1.38);
  }
});

it('puts the riders’ shelter between the crowd and the back straight', () => {
  // A sightline at seated shoulder height along the cabin row runs into dividers.
  const ray = new Raycaster(new Vector3(-14, 0.6, -9.8), new Vector3(1, 0, 0), 0, 28);
  const hits = ray.intersectObjects(sceneMeshes, false);
  const panels = hits.filter((hit) => Math.abs(hit.face?.normal.x ?? 0) > 0.97);
  const partitions = new Set(panels.map((hit) => Math.round(hit.point.x)));
  expect(partitions.size).toBeGreaterThanOrEqual(8);
});
