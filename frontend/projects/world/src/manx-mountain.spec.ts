/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { ManxMountain } from './manx-mountain';
import { mountainCar } from './manx-tram';

const path = 'projects/ride/public/courses/isleofman';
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

it('carries both Bungalow wires over the A18 with clearance for the riders', () => {
  // The two tracks are 3.6 m apart, measured square to the rails. Each wire
  // crosses the crown of the road on a diagonal over the centre of its track.
  const centre = course.place(3592);
  const along = new Vector3(-Math.sin(centre.heading), 0, -Math.cos(centre.heading));
  const spacing = Math.hypot(1, 0.47) * 3.6;
  for (const shift of [0, spacing]) {
    const here = new Vector3().copy(centre).addScaledVector(along, shift);
    const hits = new Raycaster(here.clone().addScaledVector(down, -7), down, 0, 8)
      .intersectObjects(sceneMeshes, false)
      .map((hit) => hit.point.y - centre.y);
    expect
      .soft(
        hits.some((y) => y > 5.35 && y < 5.56),
        `wire at ${shift}`,
      )
      .toBe(true);
    expect.soft(hits.some((y) => y > 0.35 && y < 4.95)).toBe(false);
    expect
      .soft(hits.some((y) => Math.abs(y - course.place(3592 + shift).y + centre.y) < 0.08))
      .toBe(true);
  }
});

it('takes the rider between the cottage and the hill and under the open bridge', () => {
  expect.soft(height(5550, 8.4)).toBeGreaterThan(5.8);
  expect.soft(height(6138, 17)).toBeGreaterThan(6.2);
  for (const lane of [-3, 0, 3]) {
    const at = new Vector3().copy(course.place(3920, lane));
    const bridge = new Raycaster(at, down.clone().negate(), 1, 10).intersectObjects(
      sceneMeshes,
      false,
    )[0];
    expect.soft(bridge?.distance ?? 0).toBeGreaterThan(4.9);
  }
  for (const m of [80, 3592, 3596, 3920, 5550, 6100, 6121, 6138, 7410]) {
    const p = course.place(m);
    const across = new Vector3(Math.cos(p.heading), 0, -Math.sin(p.heading));
    for (const rise of [0.35, 1.6, 2.35]) {
      const start = new Vector3().copy(p).addScaledVector(across, -3.5);
      start.y += rise;
      expect(new Raycaster(start, across, 0, 7).intersectObjects(sceneMeshes, false)).toHaveLength(
        0,
      );
    }
  }
});

it('meets the tarmac with a grass shoulder on both sides, even where the grade breaks', () => {
  for (const m of [26, 1080, 1722, 1961, 2730, 3150, 4420, 5090, 7310, 7912]) {
    for (const lane of [-3.65, 3.65]) {
      const diff = height(m, lane);
      expect.soft(Math.abs(diff), `shoulder at ${m}, lane ${lane}`).toBeLessThan(0.075);
    }
  }
});

async function ride(check: (cast: ManxMountain) => void) {
  vi.stubGlobal('document', {
    createElement: () => ({ width: 0, height: 0, getContext: () => null }),
  });
  const loader = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  let cast: ManxMountain | undefined;
  try {
    cast = await ManxMountain.load(course);
    check(cast);
  } finally {
    cast?.dispose();
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
}

it('approaches the platform, stops clear of the road and rolls away on the same line', () =>
  ride((race) => {
    function at(metres: number, time: number) {
      race.update(metres, time, 0, 0, 0);
      return race.report().tramPosition;
    }
    // Position is the signed distance to the centre of the road in the crossing frame.
    const positions = Array.from({ length: 721 }, (_, i) => Math.abs(at(3540, i / 10)!));
    expect(positions.every(Number.isFinite)).toBe(true);
    const near = Math.min(...positions);
    const first = positions.indexOf(near);
    expect.soft(near).toBeGreaterThan(9);
    expect.soft(near).toBeLessThan(13);
    expect.soft(positions[first - 35]!).toBeGreaterThan(near + 0.5);
    expect.soft(positions[first + 20]).toBe(near);
    expect.soft(positions[first + 88]!).toBeGreaterThan(near + 0.5);
    expect.soft(Math.max(...positions)).toBeGreaterThan(21);
    for (const t of [0, 7.25, 23, 40]) {
      const held = at(3540, t);
      expect.soft(at(3592, t)).toBe(held);
      expect.soft(at(3650, t)).toBe(held);
      expect(at(7410, t)).toBeNull();
      expect(at(3540, t)).toBe(held);
    }
  }));

it('returns to the lane without a snap as each landmark passes the rider', () =>
  ride((race) => {
    for (const centre of [1810, 3540, 3870, 5520, 6100, 7410]) {
      const last = new Vector3(),
        view = new Vector3(),
        camera = new Vector3();
      let maxTurn = 0;
      for (let m = Math.max(0, centre - 130); m <= centre + 130; m += 0.25) {
        camera.copy(course.place(m - 4.45));
        camera.y += 1.8;
        const ahead = course.place(m + 14);
        race.frameView(m, camera, ahead);
        view.copy(ahead).sub(camera).normalize();
        if (last.lengthSq()) maxTurn = Math.max(maxTurn, last.angleTo(view));
        last.copy(view);
      }
      expect.soft((maxTurn * 180) / Math.PI).toBeLessThan(0.72);
    }
  }));

it('places the collector shoes above the clerestory, in contact with the wire', () => {
  const car = mountainCar();
  try {
    const p = car.geometry.getAttribute('position');
    expect(p.array.every(Number.isFinite)).toBe(true);
    car.geometry.computeBoundingBox();
    const bounds = car.geometry.boundingBox!;
    // The rail head is 6 cm above road level. The 5.45 m contact is 57 mm thick.
    expect(bounds.min.y).toBeCloseTo(0, 3);
    expect(Math.abs(bounds.max.y + 0.058 - 5.45)).toBeLessThan(0.029);
    for (const end of [-1, 1]) {
      expect(
        Array.from({ length: p.count }, (_, i) => i).some(
          (i) => p.getX(i) * end > 3 && p.getY(i) > 4.7 && p.getY(i) < 5.2,
        ),
      ).toBe(true);
    }
  } finally {
    car.geometry.dispose();
    car.material.dispose();
  }
});

it('keeps the Victory Café and the shelter off the approach to each platform', () => {
  const at = course.place(3592);
  const u = new Vector3(-Math.sin(at.heading), 0.024, -Math.cos(at.heading));
  const v = new Vector3(-Math.cos(at.heading), 0, Math.sin(at.heading));
  const direction = v.clone().addScaledVector(u, 0.47).normalize();
  for (const side of [-1, 1]) {
    for (const track of [0, 3.6]) {
      for (const shift of [-1.1, 0, 1.1]) {
        const start = new Vector3()
          .copy(at)
          .addScaledVector(u, (track + shift) * Math.hypot(1, 0.47) + side * 6 * 0.47)
          .addScaledVector(v, side * 6);
        start.y += 2.2;
        const view = new Raycaster(start, direction.clone().multiplyScalar(side), 0, 39);
        expect
          .soft(
            view.intersectObjects(sceneMeshes, false).length,
            `side ${side}, line ${track} at ${shift}`,
          )
          .toBe(0);
      }
    }
  }
});
