/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Vector3 } from 'three/webgpu';
import { beforeAll, expect, it } from 'vitest';
import { Course } from './course';
import { ColoradoKayak } from './moab-kayak';
import { trailSurface } from './moab-trail';

const file = 'projects/ride/public/courses/moab';
const course = new Course(JSON.parse(readFileSync(file + '.course.json', 'utf8')));
const stone: Mesh[] = [];
const domes: Mesh[] = [];
const river: Mesh[] = [];
const soil: Mesh[] = [];
const surfaces = new Map<string, Mesh[]>([
  ['DesertSoil', soil],
  ['Entrada', stone],
  ['ColoradoRiver', river],
  ['Slickrock', domes],
]);
beforeAll(async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(file + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  scene.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    const bucket = surfaces.get(object.name.split('_')[0]!);
    if (!bucket) return;
    for (const material of [object.material].flat()) material.side = DoubleSide;
    bucket.push(object);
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

function clearance(meshes: Mesh[], position: { x: number; y: number; z: number }) {
  const start = new Vector3().copy(position);
  start.y += 1;
  const top = new Raycaster(start, new Vector3(0, -1, 0), 0, 2).intersectObjects(meshes, false)[0];
  if (!top) throw new Error('Missing ground at ' + [position.x, position.y, position.z].join(', '));
  return top.distance - 1;
}

it('keeps both trail riders on the baked dune along the full marked path', () => {
  const contact = course.place(2010);
  let gap = 0;
  for (let d = 2030; d <= 2364; d += 0.5) {
    gap = Math.max(gap, Math.abs(clearance(domes, trailSurface(course, d, contact))));
  }
  expect(gap).toBeLessThan(0.041);
});

it('floats the tandem on the Colorado and reproduces each stroke after a seek', () => {
  const boat = new ColoradoKayak();
  try {
    let gap = 0;
    for (let t = 0; t < 1500; t += 3) {
      boat.update(course, 90 + t * 1.04, t);
      expect(boat.visible).toBe(true);
      gap = Math.max(gap, Math.abs(clearance(river, boat.position)));
    }
    expect(gap).toBeLessThan(0.045);
    const pose = (t: number) => {
      boat.update(course, 80, t);
      return boat.instanceMatrix.array.slice(0, boat.count * 16);
    };
    const stroke = pose(11);
    expect(pose(11)).toEqual(stroke);
    expect(pose(11.25)).not.toEqual(stroke);
    boat.update(course, 2180, 12);
    expect(boat.visible).toBe(false);
    expect(boat.paddleAngle).toBeNull();
    expect(pose(11)).toEqual(stroke);
  } finally {
    boat.release();
  }
});

it('keeps the desert below all three lanes at every change of gradient', () => {
  // The road follows the grade at four-metre intervals. The coarser
  // terrain strip must keep the same breakpoints through the troughs.
  for (const stage of course.file.stages) {
    let gap = Infinity;
    for (let d = Math.max(0, stage.from - 8); d <= stage.from + 8; d++) {
      for (const lane of [-3, 0, 3]) {
        gap = Math.min(gap, clearance(soil, course.place(d, lane)));
      }
    }
    expect.soft(gap, 'soil clearance near ' + stage.from + ' m').toBeGreaterThan(0.045);
  }
});
