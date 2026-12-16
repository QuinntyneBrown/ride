import {
  AdditiveBlending,
  BoxGeometry,
  BufferGeometry,
  Color,
  CylinderGeometry,
  DoubleSide,
  DynamicDrawUsage,
  Float32BufferAttribute,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  Object3D,
  SphereGeometry,
  TorusGeometry,
} from 'three/webgpu';
import type { Course } from './course';

interface Motion {
  fanAngle?: number;
  wheelTurn?: number;
  eqHeight?: number;
  spiderPan?: number;
  ribbonEdge?: number;
  vaneAngle?: number;
}
const palette = [
  '#ffaa27',
  '#ee3665',
  '#88c331',
  '#08b0bf',
  '#bf6cd8',
  '#fff094',
  '#e55227',
  '#3571de',
].map((c) => new Color(c));
const lit = palette.map((c) => c.clone().multiplyScalar(2));
const tau = 2 * Math.PI;

export function festivalShow(course: Course, root: Group, owned: { dispose(): void }[]) {
  const state: Motion = {};
  // The light rigs and the temporary decks use the same centreline station
  // and yaw. Local -Z points down the track and +X is the rider's right.
  function rig(station: number, lane: number, yaw = 0, deck = 0) {
    const group = new Group(),
      p = course.place(station, lane);
    group.position.set(p.x, p.y + deck, p.z);
    group.rotation.y = p.heading + yaw;
    root.add(group);
    return group;
  }
  const pyramid = rig(214, 42, 0.28, 1.51),
    holts = rig(3532, 48, -0.86, 2.48),
    arcadia = rig(5741, 45, -0.43, 1.8),
    tower = rig(7936, -20),
    bus = rig(10422, -12.6);
  const box = new BoxGeometry(),
    sphere = new SphereGeometry(1, 9, 7),
    tube = new CylinderGeometry(1, 1, 1, 9);
  const solid = new MeshLambertMaterial({ flatShading: true }),
    glow = new MeshBasicMaterial();
  const pose = new Object3D();
  owned.push(box, sphere, tube, solid, glow);
  function batch(
    group: Group,
    geometry: BufferGeometry,
    n: number,
    material: MeshLambertMaterial | MeshBasicMaterial = solid,
  ) {
    const instance = new InstancedMesh(geometry, material, n);
    instance.frustumCulled = false;
    group.add(instance);
    owned.push(instance);
    return instance;
  }
  function part(
    mesh: InstancedMesh,
    i: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    l: number,
    rx = 0,
    ry = 0,
    rz = 0,
    colour?: Color,
  ) {
    pose.position.set(x, y, z);
    pose.scale.set(w, h, l);
    pose.rotation.set(rx, ry, rz, 'YXZ');
    pose.updateMatrix();
    mesh.setMatrixAt(i, pose.matrix);
    if (colour) mesh.setColorAt(i, colour);
  }
  // Fade the cones along their length. All seven fixtures share a draw call.
  const cone = new CylinderGeometry(1, 0.035, 1, 10, 1, true).translate(0, 0.5, 0);
  const heights = cone.getAttribute('position'),
    alpha = new Float32BufferAttribute(heights.count * 4, 4);
  for (let i = 0; i < heights.count; i++) alpha.setXYZW(i, 1, 1, 1, (1 - heights.getY(i)) * 0.36);
  cone.setAttribute('color', alpha);
  const beamMat = new MeshBasicMaterial({
    vertexColors: true,
    transparent: true,
    blending: AdditiveBlending,
    depthWrite: false,
    side: DoubleSide,
  });
  owned.push(cone, beamMat);
  const fans = batch(pyramid, cone, 7, beamMat),
    spider = batch(arcadia, cone, 6, beamMat),
    eq = batch(holts, box, 29, glow);
  for (let i = 0; i < 7; i++) fans.setColorAt(i, lit[i % 2 === 0 ? 0 : 1]!);
  for (let i = 0; i < 6; i++) spider.setColorAt(i, lit[i % 2 === 0 ? 3 : 4]!);
  for (let i = 0; i < 29; i++) eq.setColorAt(i, lit[Math.floor(i / 4) % 8]!);

  // Woven willow roof with a skirt of independently waved ribbons.
  const stream = new BufferGeometry(),
    bands = 60,
    segments = 12,
    vertices = bands * (segments + 1) * 2;
  const positions = new Float32BufferAttribute(vertices * 3, 3).setUsage(DynamicDrawUsage);
  const colors = new Float32BufferAttribute(vertices * 3, 3);
  const triangles: number[] = [];
  for (let i = 0; i < bands; i++) {
    const c = lit[(i * 3) % lit.length]!;
    for (let j = 0; j <= segments; j++) {
      const start = (i * (segments + 1) + j) * 2;
      if (j !== segments)
        triangles.push(start, start + 1, start + 2, start + 1, start + 3, start + 2);
      for (let k = 0; k < 2; k++) {
        const fold = k === 0 ? 0.93 : 0.57;
        colors.setXYZ(start + k, c.r * fold, c.g * fold, c.b * fold);
      }
    }
  }
  const satin = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
  stream.setAttribute('position', positions);
  stream.setAttribute('color', colors);
  stream.setIndex(triangles);
  const strips = new Mesh(stream, satin);
  strips.frustumCulled = false;
  tower.add(strips);
  owned.push(stream, satin);
  const rotor = batch(bus, box, 10, glow);
  rotor.position.set(1, 7, 4.6);
  for (let i = 0; i < 10; i++) {
    const a = (tau * i) / 10;
    part(
      rotor,
      i,
      0.99 * Math.cos(a),
      0.99 * Math.sin(a),
      0,
      1.46,
      0.39,
      0.21,
      0,
      0.08,
      a + 0.2,
      palette[i % 8]!,
    );
  }
  const hub = batch(bus, sphere, 1);
  part(hub, 0, 1, 7, 4.67, 0.41, 0.41, 0.35, 0, 0, 0, lit[0]!);

  // The camper pushes a trolley around a flattened oval on the camp side of
  // the track. Integrate the ellipse once, so wheel rotation follows travel
  // through the tight turns and is deterministic after a clock seek.
  const camp = rig(1588, -5.66),
    p = course.place(1588, -5.66);
  const rubber = new Color(0x263238),
    cream = new Color(0xf4ebc7),
    skin = new Color(0xa56343);
  const steel = new Color(0x84a2b0),
    leaf = new Color(0x27674e),
    jeans = new Color(0x235474);
  const wheelRadius = 0.21,
    ry = 1.01,
    rx = 4.7,
    steps = 256;
  const path = new Float32Array(steps + 1);
  for (let i = 1; i <= steps; i++) {
    const phi = (tau * (i - 0.5)) / steps;
    path[i] = path[i - 1]! + (tau / steps) * Math.hypot(rx * Math.cos(phi), ry * Math.sin(phi));
  }
  const tyre = new TorusGeometry(0.163, 0.047, 6, 16);
  owned.push(tyre);
  const frame = batch(camp, box, 15),
    load = batch(camp, tube, 4),
    tyres = batch(camp, tyre, 2);
  const spoke = batch(camp, box, 8),
    body = batch(camp, sphere, 15);
  part(frame, 0, 0, 0.25, 0, 0.79, 0.095, 0.84, 0, 0, 0, steel);
  part(frame, 1, 0, 0.45, 0, 0.67, 0.32, 0.71, 0, 0, 0, palette[7]!);
  part(frame, 2, 0, 0.655, 0, 0.69, 0.09, 0.74, 0, 0, 0, cream);
  part(frame, 3, 0, 0.791, 0, 0.62, 0.21, 0.66, 0, 0, 0, palette[1]!);
  part(frame, 4, 0, 0.98, 0.736, 0.74, 0.055, 0.06, 0, 0, 0, rubber);
  for (let i = 0; i < 2; i++) {
    const s = i * 2 - 1;
    part(frame, 5 + i, s * 0.315, 0.61, 0.55, 0.043, 0.82, 0.043, 0.47, 0, 0, steel);
    part(frame, 7 + i, s * 0.2, 0.604, -0.376, 0.056, 0.64, 0.02, 0, 0, 0, rubber);
    part(frame, 9 + i, s * 0.2, 0.604, 0.376, 0.056, 0.64, 0.02, 0, 0, 0, rubber);
    part(frame, 11 + i, s * 0.2, 0.908, 0, 0.056, 0.025, 0.76, 0, 0, 0, rubber);
    part(frame, 13 + i, s * 0.454, wheelRadius, 0, 0.078, 0.078, 0.078, 0, 0, 0, steel);
    part(tyres, i, s * 0.422, wheelRadius, 0, 1, 1, 1, 0, Math.PI / 2, 0, rubber);
    for (let j = 0; j < 4; j++) spoke.setColorAt(i * 4 + j, cream);
  }
  part(load, 0, 0, 1.063, 0, 0.153, 0.92, 0.153, 0, 0, Math.PI / 2, palette[0]!);
  for (let i = 0; i < 2; i++)
    part(
      load,
      i + 1,
      (i * 2 - 1) * 0.285,
      1.063,
      0,
      0.161,
      0.064,
      0.161,
      0,
      0,
      Math.PI / 2,
      rubber,
    );
  part(load, 3, 0, 1.836, 1.29, 0.237, 0.036, 0.237, 0, 0, 0, palette[0]!);
  part(body, 0, 0, 1.163, 1.31, 0.274, 0.419, 0.205, -0.08, 0, 0, palette[3]!);
  part(body, 1, 0, 1.645, 1.27, 0.155, 0.19, 0.151, 0, 0, 0, skin);
  part(body, 2, 0, 1.86, 1.29, 0.172, 0.105, 0.159, 0, 0, 0, palette[0]!);
  part(body, 3, 0, 1.208, 1.55, 0.254, 0.315, 0.14, -0.08, 0, 0, palette[1]!);
  part(body, 4, 0, 0.869, 1.34, 0.236, 0.185, 0.183, 0, 0, 0, jeans);
  for (let i = 0; i < 2; i++) {
    const side = 2 * i - 1;
    part(body, 5 + i, side * 0.253, 1.187, 1.026, 0.092, 0.345, 0.091, 0.925, 0, 0, palette[3]!);
    part(body, 7 + i, side * 0.253, 0.987, 0.768, 0.079, 0.086, 0.089, 0, 0, 0, skin);
  }
  const mud = new Color(0x412e22);
  part(body, 13, 0, 0.012, 0, 0.53, 0.018, 0.61, 0, 0, 0, mud);
  part(body, 14, 0, 0.013, 1.31, 0.32, 0.019, 0.47, 0, 0, 0, mud);
  function push(t: number) {
    const phase = 0.23 * t + 8;
    const cycle = phase / tau,
      progress = (cycle - Math.floor(cycle)) * steps,
      step = Math.floor(progress);
    const metres =
      Math.floor(cycle) * path[steps]! +
      path[step]! +
      (path[step + 1]! - path[step]!) * (progress - step);
    const turn = -metres / wheelRadius;
    const a = Math.cos(phase),
      b = Math.sin(phase);
    course.place(1588 + rx * b, -5.66 + ry * a, p);
    camp.position.set(p.x, p.y + 0.015, p.z);
    const angle = Math.atan2(ry * b, rx * a);
    camp.rotation.set(
      p.pitch * Math.cos(angle),
      p.heading + angle,
      p.pitch * Math.sin(angle),
      'YXZ',
    );
    for (let i = 0; i < 2; i++) {
      const side = i * 2 - 1;
      for (let j = 0; j < 4; j++)
        part(
          spoke,
          i * 4 + j,
          side * 0.428,
          wheelRadius,
          0,
          0.026,
          0.324,
          0.026,
          turn + (j * Math.PI) / 4,
        );
      const stride = metres * 5.17 + Math.PI * i;
      const lift = Math.max(0, Math.sin(stride)) * 0.114;
      const offset = 0.26 * Math.cos(stride);
      part(
        body,
        9 + i,
        side * 0.119,
        0.539 + lift * 0.49,
        1.338 + offset * 0.45,
        0.094,
        0.389 - lift * 0.42,
        0.108,
        -offset * 1.19,
        0,
        0,
        jeans,
      );
      part(
        body,
        11 + i,
        side * 0.119,
        0.181 + lift,
        1.296 + offset,
        0.107,
        0.188,
        0.152,
        -offset * 0.3,
        0,
        0,
        leaf,
      );
    }
    spoke.instanceMatrix.needsUpdate = true;
    body.instanceMatrix.needsUpdate = true;
    return turn;
  }

  function nearby(s: number, metres: number) {
    const gap = Math.abs(metres - s);
    return Math.min(gap, course.length - gap) < 325;
  }
  function update(t: number, s: number) {
    pyramid.visible = nearby(s, 214);
    holts.visible = nearby(s, 3532);
    camp.visible = nearby(s, 1588);
    tower.visible = nearby(s, 7936);
    arcadia.visible = nearby(s, 5741);
    bus.visible = nearby(s, 10422);
    state.wheelTurn = camp.visible ? push(t) : undefined;
    state.fanAngle =
      state.spiderPan =
      state.eqHeight =
      state.ribbonEdge =
      state.vaneAngle =
        undefined;
    if (bus.visible) {
      rotor.rotation.z = t * 1.66 + 0.41 * Math.sin(1.26 * t);
      state.vaneAngle = rotor.rotation.z;
    }
    if (pyramid.visible) {
      state.fanAngle = 0.42 + 0.25 * Math.sin(t * 1.54);
      for (let i = 0; i < 7; i++) {
        const tilt = (state.fanAngle * (i - 3)) / 2;
        part(fans, i, 2.21 * (i - 3), 13.58, 7.04, 3.2, 24, 3.2, 0.85, 0, tilt);
      }
      fans.instanceMatrix.needsUpdate = true;
    }
    if (holts.visible) {
      for (let i = 0; i < 29; i++) {
        const height =
          1.22 + 0.75 * Math.sin(t * 4 + i * 0.66) + 0.39 * Math.sin(t * 5.7 + i * 0.36);
        part(eq, i, (i - 14) * 0.73, 3.24 + height / 2, 8.42, 0.59, height, 0.19);
        if (i === 14) state.eqHeight = height;
      }
      eq.instanceMatrix.needsUpdate = true;
    }
    if (arcadia.visible) {
      state.spiderPan = 0.82 * Math.sin(0.97 * t);
      for (let i = 0; i < 6; i++) {
        const a = (tau * i) / 6;
        part(
          spider,
          i,
          3.7 * Math.sin(a),
          7.84,
          3.7 * Math.cos(a),
          1.85,
          14,
          1.85,
          2.04,
          a + state.spiderPan,
        );
      }
      spider.instanceMatrix.needsUpdate = true;
    }
    if (tower.visible) {
      let vertex = 0;
      for (let i = 0; i < bands; i++) {
        const length = 11.27 + 2.48 * Math.cos(2.48 * i);
        for (let j = 0; j <= segments; j++) {
          const f = j / segments;
          const wave = Math.sin(0.65 * i + 2.75 * t - 6.3 * f);
          const radius = 4.29 + 0.41 * wave * f;
          for (let k = 0; k < 2; k++) {
            const theta = (tau * (i + 0.86 * k)) / bands + 0.056 * wave * f;
            const x = radius * Math.cos(theta) + 1.32 * f * f;
            const y = 15.56 - length * f + 0.27 * wave * f * f;
            positions.setXYZ(vertex++, x, y, radius * Math.sin(theta));
            if (i === 14 && j === segments && k === 0) state.ribbonEdge = x;
          }
        }
      }
      positions.needsUpdate = true;
    }
  }
  return { update, state };
}
