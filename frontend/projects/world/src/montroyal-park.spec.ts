/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { DoubleSide, Mesh, Raycaster, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';
import { MontrealOverlook, ParkVisitor } from './montroyal-motion';

const path = 'projects/ride/public/courses/montroyal';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));

it('keeps the summit lattice, lake house roof folds and road cut in the shipped scenery', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const vertex = new Vector3();
  // At the chalet approach the left verge remains almost level until
  // the retaining wall. A steep bank here exposes the underside of the terrace.
  const ground: Mesh[] = [];
  scene.traverse((object) => {
    if (!(object instanceof Mesh) || !object.name.startsWith('Land_')) return;
    ground.push(object);
    for (const material of [object.material].flat()) material.side = DoubleSide;
  });
  const down = new Raycaster(new Vector3(), new Vector3(0, -1, 0), 0, 25);
  for (let at = 24500; at <= 24532; at += 4) {
    const point = course.place(at, -8.5);
    down.ray.origin.set(point.x, point.y + 1, point.z);
    const hit = down.intersectObjects(ground, false)[0];
    expect(hit?.distance, 'verge at ' + at + ' m').toBeCloseTo(1.1, 0);
  }
  const bounds = [
    { label: 'summit lattice', at: course.place(18696, 21), radius: 2.1, minimum: 29.5 },
    { label: 'upper terrace roof', at: course.place(13076, -69), radius: 4.4, minimum: 5.4 },
    { label: 'limestone at the bend', at: course.place(4444, 10), radius: 2.6, minimum: 6.5 },
  ];
  const tops = bounds.map(() => -Infinity);
  scene.traverse((object) => {
    if (!(object instanceof Mesh) || object.name.startsWith('RoyalWoods')) return;
    bounds.forEach(({ at, radius }, j) => {
      const points = object.geometry.getAttribute('position');
      for (let i = 0; i < points.count; i++) {
        vertex.fromBufferAttribute(points, i).applyMatrix4(object.matrixWorld);
        if (Math.hypot(vertex.x - at.x, vertex.z - at.z) <= radius)
          tops[j] = Math.max(tops[j]!, vertex.y - at.y);
      }
    });
  });
  bounds.forEach(({ label, minimum }, j) => expect.soft(tops[j], label).toBeGreaterThan(minimum));
});

it('turns the Place Ville Marie beacon once in 32 seconds and does not advance the flag during pause', () => {
  const view = new MontrealOverlook(course);
  try {
    view.update(24560, 0);
    expect(view.beaconTurn).toBe(0);
    const start = view.flagWave;
    view.update(24560, 8);
    expect(view.beaconTurn).toBeCloseTo(Math.PI / 2, 6);
    const wave = view.flagWave;
    expect(wave).not.toBe(start);
    view.update(24580, 8);
    expect(view.flagWave).toBe(wave);
    view.update(24560, 32);
    expect(view.beaconTurn).toBeCloseTo(Math.PI * 2, 6);
    view.update(8190, 32);
    expect(view.visible).toBe(false);
    expect(view.flagWave).toBeNull();
    expect(view.beaconTurn).toBeNull();
  } finally {
    view.dispose();
  }
});

it('holds the model yacht on the lake as the camera moves, and resets it when the ride restarts', () => {
  const view = new MontrealOverlook(course);
  try {
    view.update(13030, 0);
    const first = view.sailHeading;
    expect(first).not.toBeNull();
    view.update(13030, 33);
    const next = view.sailHeading;
    expect(next).not.toBe(first);
    view.update(13063, 33);
    expect(view.sailHeading).toBe(next);
    view.update(24560, 33);
    expect(view.sailHeading).toBeNull();
    view.update(13030, 0);
    expect(view.sailHeading).toBe(first);
  } finally {
    view.dispose();
  }
});

it('moves a runner and a walker with different strides without adding draw calls per limb', () => {
  const runner = new ParkVisitor(0xf4b703, true);
  const walker = new ParkVisitor(0x527db4, false);
  try {
    const stride = () => Array.from(runner.instanceMatrix.array);
    for (const actor of [walker, runner]) {
      const p = course.place(8204, 9);
      actor.position.set(p.x, p.y, p.z);
      actor.rotation.y = p.heading;
      actor.updateMatrixWorld(true);
      expect(new Vector3().setFromMatrixPosition(actor.matrixWorld).toArray()).toEqual([
        p.x,
        p.y,
        p.z,
      ]);
    }
    runner.pose(0);
    const start = stride();
    runner.pose(1.18);
    walker.pose(1.18);
    const running = stride();
    expect(running).not.toEqual(start);
    expect(running).not.toEqual(Array.from(walker.instanceMatrix.array));
    runner.pose(1.18);
    expect(stride()).toEqual(running);
    expect(runner.count).toBeLessThanOrEqual(runner.instanceMatrix.count);
    expect(runner.children).toHaveLength(0);
  } finally {
    runner.release();
    walker.release();
  }
});
