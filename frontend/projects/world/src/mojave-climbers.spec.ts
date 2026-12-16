/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Texture, TextureLoader, Vector3 } from 'three/webgpu';
import { afterAll, beforeAll, expect, it, vi } from 'vitest';
import { Course } from './course';
import { MojaveClimbers } from './mojave-climbers';

const path = 'projects/ride/public/courses/joshuatree';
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

it('leaves the carriageway open beside the entrance marker and the Jumbo Rocks camper', () => {
  expect.soft(height(105, 9)).toBeGreaterThan(2.1);
  expect.soft(height(12395, 10)).toBeGreaterThan(2.5);
  for (const m of [105, 4272, 9818, 12395, 17652, 22310]) {
    const p = course.place(m);
    const across = new Vector3(Math.cos(p.heading), 0, -Math.sin(p.heading));
    for (const rise of [0.35, 1.6, 2.35]) {
      const start = new Vector3().copy(p).addScaledVector(across, -3.62);
      start.y += rise;
      expect(
        new Raycaster(start, across, 0, 7.24).intersectObjects(sceneMeshes, false),
      ).toHaveLength(0);
    }
  }
});

it('keeps the pavement above the sand across the last grade change', () => {
  for (let d = course.length - 12; d <= course.length + 2; d += 0.5) {
    for (const lane of [-3, 0, 3]) {
      const error = Math.abs(height(d, lane));
      expect.soft(error, `surface at ${d}, lane ${lane}`).toBeLessThan(0.025);
    }
  }
});

it('closes both ends of each climbing wall and keeps the belayer on the ground', () => {
  for (const m of [4272, 12396]) {
    const p = course.place(m, -13);
    const along = new Vector3(-Math.sin(p.heading), 0, -Math.cos(p.heading));
    for (const side of [-1, 1]) {
      const origin = new Vector3().copy(p).addScaledVector(down, -3.2);
      const face = new Raycaster(
        origin,
        along.clone().multiplyScalar(side),
        1,
        12,
      ).intersectObjects(sceneMeshes, false)[0];
      expect.soft(face?.distance ?? 0).toBeGreaterThan(3.5);
    }
    expect.soft(Math.abs(height(m + 2.1, -8.94))).toBeLessThan(0.12);
  }
  expect.soft(height(4282, -35)).toBeGreaterThan(22);
});

it('carves two separate eye sockets at different levels and a lower notch into Skull Rock', () => {
  const p = course.place(9818, -12.3);
  const heading = p.heading + Math.PI / 8;
  const gaze = new Vector3(-Math.sin(heading), 0, -Math.cos(heading));
  const right = new Vector3(Math.cos(heading), 0, -Math.sin(heading));
  const depth = (x: number, y: number) => {
    const origin = new Vector3()
      .copy(p)
      .addScaledVector(gaze, -11)
      .addScaledVector(right, x)
      .addScaledVector(down, -y);
    const hit = new Raycaster(origin, gaze, 0, 13).intersectObjects(sceneMeshes, false)[0];
    expect(hit).toBeDefined();
    return hit!.distance;
  };
  const nose = depth(0, 5);
  const left = depth(-1.7, 5.95);
  const rightEye = depth(1.65, 5.15);
  expect.soft(left - nose).toBeGreaterThan(1.35);
  expect.soft(rightEye - nose).toBeGreaterThan(1.35);
  expect.soft(left - depth(-1.7, 4.65)).toBeGreaterThan(0.85);
  expect.soft(rightEye - depth(1.65, 6.6)).toBeGreaterThan(0.85);
  expect.soft(depth(0.25, 3.45) - nose).toBeGreaterThan(0.8);
  expect.soft(height(9818, -12.3)).toBeGreaterThan(10);
});

it('keeps the timber crossing level above a hollow in the cholla wash', () => {
  const deck = height(17652, 10);
  expect.soft(Math.abs(height(17652, 12) - deck)).toBeLessThan(0.1);
  for (const m of [17650, 17654]) {
    expect.soft(deck - height(m, 10)).toBeGreaterThan(0.3);
  }
});

async function ride(check: (cast: MojaveClimbers) => void) {
  vi.stubGlobal('document', {
    createElement: () => ({ width: 0, height: 0, getContext: () => null }),
  });
  const loader = vi
    .spyOn(TextureLoader.prototype, 'loadAsync')
    .mockImplementation(async () => new Texture());
  let cast: MojaveClimbers | undefined;
  try {
    cast = await MojaveClimbers.load(course);
    check(cast);
  } finally {
    cast?.dispose();
    loader.mockRestore();
    vi.unstubAllGlobals();
  }
}

it('banks around a complete circuit, freezes on pause and clears moving poses between sites', () =>
  ride((cast) => {
    function pose(m: number, t: number) {
      cast.update(m, t);
      return {
        raven: cast.ravenHeading,
        grip: cast.handHeight,
        rope: cast.belayHand,
      };
    }
    for (const m of [80, 22310]) {
      const first = pose(m, 12.25);
      expect.soft(first.raven).toEqual(expect.any(Number));
      const angles = Array.from({ length: 201 }, (_, i) => pose(m, 12.25 + i / 10).raven);
      expect.soft(angles.every(Number.isFinite)).toBe(true);
      const headings = angles.map(Number);
      expect.soft(Math.max(...headings) - Math.min(...headings)).toBeGreaterThan(Math.PI);
      expect.soft(pose(2000, 5).raven).toBeNull();
      expect.soft(pose(m, 12.25)).toEqual(first);
    }
    for (const m of [4250, 12370]) {
      const first = pose(m, 13.6);
      expect(pose(m, 13.6)).toEqual(first);
      const later = pose(m, 15.1);
      expect.soft(later.grip).not.toBe(first.grip);
      expect.soft(later.rope).not.toBe(first.rope);
      expect.soft(pose(2000, 15)).toEqual({ raven: null, grip: null, rope: null });
      expect.soft(pose(m, 13.6)).toEqual(first);
    }
  }));

it('returns to the lane without a snap as each landmark passes the rider', () =>
  ride((race) => {
    for (const centre of [80, 4250, 9780, 12370, 17630, 22310]) {
      const last = new Vector3(),
        view = new Vector3(),
        camera = new Vector3();
      let maxTurn = 0;
      for (let m = Math.max(0, centre - 130); m <= centre + 130; m += 0.25) {
        camera.copy(course.place(m - 4.45));
        camera.y += 1.8;
        const ahead = course.place(m + 14);
        race.aim(m, camera, ahead);
        view.copy(ahead).sub(camera).normalize();
        if (last.lengthSq()) maxTurn = Math.max(maxTurn, last.angleTo(view));
        last.copy(view);
      }
      expect.soft((maxTurn * 180) / Math.PI).toBeLessThan(0.72);
    }
  }));
