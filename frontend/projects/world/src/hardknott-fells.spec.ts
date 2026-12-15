/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Group, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { hardknottFells } from './hardknott-fells';

const path = 'projects/ride/public/courses/hardknott';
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

it('passes the red kiosk, the two parapets and the hinged gate in that order', () => {
  expect.soft(height(108, -4.45), 'kiosk roof').toBeGreaterThan(2.1);
  for (const side of [-1, 1]) {
    expect.soft(height(128, side * 4.05), 'stone parapet').toBeGreaterThan(0.6);
  }
  expect.soft(height(194, -4.2), 'gate pier').toBeGreaterThan(0.86);
});

it('leaves two openings through the wall facing the lane at the Roman fort', () => {
  const base = course.place(3298, -9);
  const along = new Vector3(-Math.sin(base.heading), 0, -Math.cos(base.heading));
  const level = (distance: number) =>
    top(sceneMeshes, new Vector3().copy(base).addScaledVector(along, distance));
  const opening = Math.max(level(-1.65), level(1.65));
  for (const distance of [-4, 0, 4]) {
    expect.soft(level(distance) - opening, 'gate at ' + distance).toBeGreaterThan(0.76);
  }
});

it('meets both edges of the single track without a drop to the grass', () => {
  // Probe the turf below the props, 2½ metres either side of the centre.
  const verges = sceneMeshes.filter((mesh) => mesh.name.startsWith('FellVerge_'));
  for (const m of [48, 290, 918, 1760, 3298, 5298, 7370, 7864, 9850]) {
    for (const lane of [-2.5, 2.5]) {
      const p = course.place(m, lane);
      const shoulder = top(verges, new Vector3().copy(p));
      expect.soft(Math.abs(shoulder - p.y), 'verge at ' + m + ', ' + lane).toBeLessThan(0.075);
    }
  }
});

it('carries a dry-stone wall above the pasture and a cairn on the left at the pass', () => {
  expect.soft(height(1760, -4.4), 'stone wall').toBeGreaterThan(0.8);
  expect.soft(height(7890, -4.5), 'cairn').toBeGreaterThan(0.92);
  expect.soft(height(7890, -4.5) - height(7890, -3.55)).toBeGreaterThan(0.49);
});

it('leaves room for riders passing each other at the grid, gateway and hairpin', () => {
  for (const m of [80, 100, 108, 126, 130, 194, 1760, 3298, 5304, 7420, 7430, 7890, 9860]) {
    const p = course.place(m);
    const right = new Vector3(Math.cos(p.heading), 0, -Math.sin(p.heading));
    for (const lift of [0.38, 1.5, 2.25]) {
      const start = new Vector3().copy(p).addScaledVector(right, -3.4);
      start.y += lift;
      const across = new Raycaster(start, right, 0, 6.8);
      expect(across.intersectObjects(sceneMeshes, false), 'lane at ' + m).toHaveLength(0);
    }
  }
});

it('walks the ewe to the far bank and keeps the whole fleece clear of passing bikes', () => {
  vi.stubGlobal('document', {
    createElement: () => ({ width: 0, height: 0, getContext: () => null }),
  });
  const loader = vi.spyOn(TextureLoader.prototype, 'load').mockImplementation(() => new Texture());
  const animals = new Group();
  const map = new Group();
  const ewe = sceneMeshes.find((mesh) => mesh.name === 'HerdwickCross')!.clone();
  map.add(ewe);
  const fells = hardknottFells(course);
  try {
    fells.install(map, animals);
    const crossing = animals.children[0] as Mesh;
    const point = new Vector3();
    const p = course.place(5304);
    const right = new Vector3(Math.cos(p.heading), 0, -Math.sin(p.heading));
    const centre = new Vector3().copy(p);
    function limits(time: number, metres: number, reduced: boolean) {
      fells.update(time, metres, reduced);
      animals.updateMatrixWorld();
      const positions = crossing.geometry.getAttribute('position');
      let min = Infinity;
      let max = -Infinity;
      for (let i = 0; i < positions.count; i++) {
        point.fromBufferAttribute(positions, i).applyMatrix4(crossing.matrixWorld);
        const lane = point.sub(centre).dot(right);
        min = Math.min(min, lane);
        max = Math.max(max, lane);
      }
      return { min, max };
    }
    expect.soft(limits(0, 5240, false).max).toBeLessThan(-3.4);
    const passing = limits(4, 5266, false);
    expect.soft(passing.min).toBeLessThan(0);
    expect.soft(passing.max).toBeGreaterThan(0);
    const resting = limits(0, 5240, true);
    expect.soft(resting.min).toBeGreaterThan(3.4);
    for (const time of [0, 2, 15, 30, 812, 1100]) {
      expect.soft(limits(time, 5304, false).min).toBeGreaterThan(3.4);
      expect.soft(limits(time, 5304, true)).toEqual(resting);
    }
    const held = limits(4, 5266, false);
    expect(held).toEqual(passing);
  } finally {
    fells.dispose();
    expect(animals.children).toHaveLength(0);
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
});

it('keeps both tyre contact points over the paved crest at the 30% hairpin', () => {
  const road = sceneMeshes.filter((mesh) => mesh.name.startsWith('Ground_'));
  for (const m of [7418, 7419, 7420, 7421, 7422]) {
    const rider = course.pavedPlace(m, 0, course.place(m));
    for (const axle of [-0.5, 0.5]) {
      const wheel = new Vector3(
        rider.x - axle * Math.sin(rider.heading) * Math.cos(rider.pitch),
        rider.y + axle * Math.sin(rider.pitch),
        rider.z - axle * Math.cos(rider.heading) * Math.cos(rider.pitch),
      );
      const roadY = top(road, wheel);
      expect.soft(Math.abs(wheel.y - roadY), 'contact at ' + m + ', ' + axle).toBeLessThan(0.025);
    }
  }
});
