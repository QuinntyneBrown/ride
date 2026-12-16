/// <reference types="node" />
import { readFileSync } from 'node:fs';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { InstancedMesh, Mesh, Texture, Vector3 } from 'three/webgpu';
import { expect, it } from 'vitest';
import { Course } from './course';
import { TrafficLane, trafficStreams } from './avenida-vehicles';

const path = 'projects/ride/public/courses/nuevedejulio';
const course = new Course(JSON.parse(readFileSync(path + '.course.json', 'utf8')));

it('keeps the opera, Ministry end wall, station and illuminated Obelisco on their own blocks', async () => {
  const { scene } = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(Uint8Array.from(readFileSync(path + '.glb')).buffer, '');
  scene.updateMatrixWorld();
  const vertex = new Vector3();
  const bounds = [
    {
      label: 'Teatro Colón',
      type: 'TeatroColon',
      at: course.place(9828, -94.92),
      radius: 36,
      minimum: 25,
    },
    {
      label: 'south relief',
      type: 'EvitaSteel',
      at: course.place(6846, 55),
      radius: 14,
      minimum: 80,
    },
    {
      label: 'Perón platform name',
      type: 'PortenoBoards',
      at: course.place(3229, -20.52),
      radius: 5.1,
      minimum: 4,
    },
    { label: 'summit', type: 'Glow', at: course.place(17699, -47.6), radius: 5, minimum: 68 },
  ];
  const tops = bounds.map(() => -Infinity);
  scene.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    bounds.forEach(({ type, at, radius }, j) => {
      if (!object.name.startsWith(type)) return;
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

it('runs the two bus lines on opposite sides of the island and outside the plaza', () => {
  const sheet = new Texture(),
    shade = new Texture();
  const point = new Vector3();
  for (const line of ['59', '67']) {
    const stream = trafficStreams.find(([kind]) => kind === line)!;
    const lane = new TrafficLane(stream, sheet, shade);
    try {
      const bus = lane.vehicles[0]!;
      lane.place(course, 3210, 0);
      const start = lane.station;
      lane.place(course, 3210, 0.1);
      const dir = line === '59' ? 1 : -1;
      expect((lane.station - start) * dir).toBeGreaterThan(0);
      const axle = course.place(lane.station);
      // A point on the right of the bus must be closer to the platform (lane -24).
      bus.updateMatrixWorld(true);
      point.set(0, 0, 1.29).applyMatrix4(bus.matrixWorld);
      const side =
        (point.x - axle.x) * Math.cos(axle.heading) - (point.z - axle.z) * Math.sin(axle.heading);
      expect(Math.abs(side + 24)).toBeLessThan(Math.abs(stream[1] + 24));
      let left = Infinity,
        right = -Infinity;
      for (const station of [3247, 13683, 17699]) {
        for (let d = station - 32; d <= station + 32; d += 0.5) {
          bus.drive(course, d, stream[1], dir < 0);
          bus.updateMatrixWorld(true);
          const p = course.place(d);
          bus.traverse((obj) => {
            if (!(obj instanceof InstancedMesh) || !obj.count) return;
            obj.computeBoundingBox();
            const box = obj.boundingBox!;
            for (const x of [box.min.x, box.max.x])
              for (const z of [box.min.z, box.max.z]) {
                point.set(x, 0, z).applyMatrix4(obj.matrixWorld);
                const offset =
                  (point.x - p.x) * Math.cos(p.heading) - (point.z - p.z) * Math.sin(p.heading);
                left = Math.min(left, offset);
                right = Math.max(right, offset);
              }
          });
        }
      }
      expect(left).toBeGreaterThan(dir === 1 ? -31.5 : -20);
      expect(right).toBeLessThan(dir === 1 ? -28 : -16.5);
    } finally {
      lane.dispose();
    }
  }
  sheet.dispose();
  shade.dispose();
});

it('ties taxi speed and wheel rotation to ride time even when the bicycle moves', () => {
  const sheet = new Texture(),
    shade = new Texture();
  const lane = new TrafficLane(
    trafficStreams.find(([kind]) => kind === 'taxi')!,
    sheet,
    shade,
  );
  try {
    lane.place(course, 80, 30);
    const initial = lane.station,
      rotation = lane.wheelAngle;
    lane.place(course, 84, 30);
    expect(lane.station).toBe(initial);
    expect(lane.wheelAngle).toBe(rotation);
    lane.place(course, 87, 30.5);
    expect(lane.station).toBeGreaterThan(initial);
    expect((rotation - lane.wheelAngle) * 0.31).toBeCloseTo(lane.station - initial, 6);
  } finally {
    lane.dispose();
    sheet.dispose();
    shade.dispose();
  }
});
