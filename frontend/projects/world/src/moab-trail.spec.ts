/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Vector3 } from 'three/webgpu';
import { beforeAll, expect, it } from 'vitest';
import { Course } from './course';

const file = 'projects/ride/public/courses/moab';
const course = new Course(JSON.parse(readFileSync(file + '.course.json', 'utf8')));
const stone: Mesh[] = [];
beforeAll(async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(file + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  scene.traverse((object) => {
    if (!(object instanceof Mesh) || !object.name.startsWith('Entrada')) return;
    for (const material of [object.material].flat()) material.side = DoubleSide;
    stone.push(object);
  });
  expect(stone.length).toBeGreaterThan(0);
});

// Probe the baked sandstone from the approach, perpendicular to each fin.
// An open eye needs air in the middle and solid stone above and to either side.
function probe(at: number, station: number, lane: number) {
  const base = new Vector3().copy(course.place(station, lane));
  const normal = base.clone().sub(course.place(at));
  normal.y = 0;
  normal.normalize();
  const right = normal.clone().cross(new Vector3(0, 1, 0));
  return (offset: number, rise: number) => {
    const start = base.clone().addScaledVector(right, offset).addScaledVector(normal, -20);
    start.y += rise;
    return new Raycaster(start, normal, 0, 40).intersectObjects(stone, false).length > 0;
  };
}
it('keeps two separate daylight openings in the Windows with a solid nose between them', () => {
  const rock = probe(6520, 6580, -76);
  for (const eye of [-26, 26]) {
    expect.soft(rock(eye, 14)).toBe(false);
    expect.soft(rock(eye, 26)).toBe(true);
  }
  for (const side of [-48, 0, 48]) expect.soft(rock(side, 14)).toBe(true);
});
it('leaves sky between both legs and below the cap of Delicate Arch', () => {
  const rock = probe(9240, 9288, 37);
  expect(rock(0, 10)).toBe(false);
  expect(rock(-6.5, 10)).toBe(true);
  expect(rock(8, 10)).toBe(true);
  expect(rock(0, 18)).toBe(true);
});
it('places the cantilever of Balanced Rock above its neck at the pullout', () => {
  const base = course.place(4372, 40);
  const top = new Raycaster(
    new Vector3(base.x, base.y + 50, base.z),
    new Vector3(0, -1, 0),
    0,
    50,
  ).intersectObjects(stone, false)[0];
  expect(top).toBeDefined();
  expect(50 - top!.distance).toBeCloseTo(39, 0);
});
