import {
  BoxGeometry,
  BufferGeometry,
  type Camera,
  CanvasTexture,
  Color,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  Object3D,
  PlaneGeometry,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
} from 'three/webgpu';
import type { Course } from './course';
import { seeded } from './world-kit';

function umbrella() {
  const position: number[] = [],
    tint: number[] = [];
  for (let i = 0; i < 10; i++) {
    const a = (i * Math.PI) / 5,
      b = ((i + 1) * Math.PI) / 5,
      m = (a + b) / 2;
    const crown = [0, 0.32, 0],
      edge = [Math.cos(a) * 0.66, 0, Math.sin(a) * 0.66],
      next = [Math.cos(b) * 0.66, 0, Math.sin(b) * 0.66],
      rib = [Math.cos(m) * 0.38, 0.22, Math.sin(m) * 0.38],
      lip = [Math.cos(m) * 0.64, 0.046, Math.sin(m) * 0.64];
    for (const tri of [
      [crown, rib, edge],
      [crown, next, rib],
      [edge, rib, lip],
      [rib, next, lip],
    ]) {
      position.push(...tri.flat());
      const f = i % 2 ? 0.77 : 1;
      for (let j = 0; j < 3; j++) tint.push(f, f, f);
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute('position', new Float32BufferAttribute(position, 3));
  geometry.setAttribute('color', new Float32BufferAttribute(tint, 3));
  geometry.computeVertexNormals();
  return geometry;
}

function flags(course: Course) {
  const sites = (
    [
      [18, -1],
      [92, 1],
      [121, -1],
      [1345, 1],
      [1389, -1],
      [1422, 1],
      [1466, -1],
      [3486, 1],
      [3568, 1],
      [3610, -1],
      [6160, 1],
      [6192, -1],
      [6249, 1],
      [9110, 1],
      [9160, -1],
      [9202, 1],
      [9250, -1],
      [9261, 1],
      [9329, -1],
      [12776, 1],
      [12863, -1],
      [12991, 1],
      [13079, -1],
    ] as const
  ).map(([station, side]) => {
    const { x, y, z, heading } = course.place(station, side * 8.42);
    return { station, side, x, y: y + 0.14, z, rx: Math.cos(heading), rz: -Math.sin(heading) };
  });

  const print = document.createElement('canvas');
  print.width = 320;
  print.height = 192;
  const ink = print.getContext('2d')!;
  ink.fillStyle = '#1263b2';
  ink.fillRect(0, 0, print.width, print.height);
  ink.strokeStyle = '#fff';
  ink.lineWidth = 38;
  ink.beginPath();
  ink.moveTo(0, 0);
  ink.lineTo(print.width, print.height);
  ink.moveTo(0, print.height);
  ink.lineTo(print.width, 0);
  ink.stroke();
  const map = new CanvasTexture(print);
  map.colorSpace = SRGBColorSpace;
  const material = new MeshBasicMaterial({ map, vertexColors: true, side: DoubleSide });

  // A single cloth mesh holds the nearby flags. The unchanging index and
  // texture coordinates carry the diagonal bars over the folds.
  const cloth = new BufferGeometry();
  const panels = 14,
    rows = 4,
    stride = (panels + 1) * (rows + 1);
  const vertices = new Float32BufferAttribute(new Float32Array(3 * stride * sites.length), 3);
  const tint = new Float32BufferAttribute(new Float32Array(3 * stride * sites.length), 3);
  const faces: number[] = [],
    uv: number[] = [];
  for (let index = 0; index < sites.length; index++) {
    for (let column = 0; column <= panels; column++) {
      for (let row = 0; row <= rows; row++) {
        const v = index * stride + column * (rows + 1) + row;
        uv.push(column / panels, 1 - row / rows);
        if (column < panels && row < rows) {
          const next = v + rows + 1;
          faces.push(v, next, v + 1, next, next + 1, v + 1);
        }
      }
    }
  }
  cloth.setAttribute('position', vertices);
  cloth.setAttribute('color', tint);
  cloth.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  cloth.setIndex(faces);
  const mesh = new Mesh(cloth, material);
  mesh.frustumCulled = false;

  function billow(slot: number, mast: (typeof sites)[number], time: number) {
    const { x, y, z, side, rx, rz, station } = mast;
    const phase = station * 0.061 - time * 4.1;
    let across = 0,
      ahead = 0,
      index = slot * stride;
    for (let column = 0; column <= panels; column++) {
      const u = column / panels;
      // Integrate the heading of each strip to keep its width constant.
      // Both lateral displacement and lift are zero at the hoist.
      const angle =
        0.21 + 0.57 * Math.sin(phase + u * 7.1) + 0.19 * Math.sin(phase * 1.34 + u * 14.8);
      if (column > 0) {
        across -= side * (2.44 / panels) * Math.cos(angle);
        ahead += (2.44 / panels) * Math.sin(angle);
      }
      const light = 0.79 + 0.18 * Math.sin(phase + u * 7.1);
      const lift = u * (0.154 * Math.cos(phase + u * 5.1) - 0.105);
      for (let row = 0; row <= rows; row++) {
        const v = row / rows;
        const ripple = 0.066 * Math.sin(phase + v * 5 + u * 6) * u * v;
        vertices.setXYZ(
          index,
          x + rx * across + rz * (ahead + ripple),
          y + 4.85 + lift - v * 1.464,
          z + rz * across - rx * (ahead + ripple),
        );
        tint.setXYZ(index, light, light, light);
        index++;
      }
    }
    return vertices.getY(index - rows - 1);
  }

  return {
    mesh,
    update(metres: number, time: number, staff: (x: number, y: number, z: number) => void) {
      let active = 0,
        nearest = Infinity,
        corner = 0;
      for (const site of sites) {
        let ahead = site.station - metres;
        if (ahead < -course.length / 2) ahead += course.length;
        if (ahead > course.length / 2) ahead -= course.length;
        if (ahead < -15 || ahead > 132) continue;
        staff(site.x, site.y, site.z);
        const height = billow(active++, site, time);
        if (Math.abs(ahead) < nearest) {
          nearest = Math.abs(ahead);
          corner = height;
        }
      }
      mesh.visible = active > 0;
      if (active) {
        cloth.setDrawRange(0, active * panels * rows * 6);
        vertices.needsUpdate = tint.needsUpdate = true;
      }
      return corner;
    },
    dispose() {
      map.dispose();
      cloth.dispose();
      material.dispose();
    },
  };
}

function finishGantry() {
  const group = new Group();
  const steel = new MeshLambertMaterial({ color: 0x4a5261 });
  const beam = new BoxGeometry(1, 1, 1);
  for (const side of [-1, 1]) {
    for (const edge of [-1, 1]) {
      const post = new Mesh(beam, steel);
      post.position.set(edge * 0.44, 3.05, side * 6.1);
      post.scale.set(0.22, 6.1, 0.33);
      group.add(post);
    }
    for (let level = 0; level < 5; level++) {
      const brace = new Mesh(beam, steel);
      brace.position.set(0, level * 1.13 + 0.75, side * 6.1);
      brace.rotation.z = (level % 2 ? -1 : 1) * 0.65;
      brace.scale.set(0.13, 1.43, 0.18);
      group.add(brace);
    }
  }
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 128;
  const ctx = canvas.getContext('2d')!;
  ctx.fillStyle = '#18354c';
  ctx.fillRect(0, 0, 1024, 128);
  ctx.fillStyle = '#ffffff';
  ctx.textAlign = 'center';
  ctx.font = 'bold 68px sans-serif';
  ctx.fillText('GLASGOW  •  FINISH', 512, 69);
  ctx.font = 'bold 25px sans-serif';
  ctx.fillText('ROAD WORLD CHAMPIONSHIPS', 512, 102);
  for (const [index, tint] of ['#3898cd', '#db4545', '#202126', '#edc331', '#50a164'].entries()) {
    ctx.fillStyle = tint;
    ctx.fillRect(0, 108 + index * 4, 1024, 4);
  }
  const print = new CanvasTexture(canvas);
  print.colorSpace = SRGBColorSpace;
  const cloth = new MeshBasicMaterial({ map: print, side: DoubleSide });
  const panel = new PlaneGeometry(12.9, 1.62);
  const sign = new Mesh(panel, cloth);
  sign.rotation.y = -Math.PI / 2;
  sign.position.set(-0.45, 6.05, 0);
  group.add(sign);
  return {
    group,
    sign,
    dispose() {
      for (const owned of [steel, beam, print, cloth, panel]) owned.dispose();
    },
  };
}

export function glasgowCircuit(course: Course) {
  const group = new Group(),
    rng = seeded(2127),
    loader = new TextureLoader();
  const tenement = loader.load('courses/glasgow-tenements.webp'),
    chambers = loader.load('courses/glasgow-chambers.webp');
  tenement.colorSpace = chambers.colorSpace = SRGBColorSpace;
  tenement.anisotropy = 4;
  const wall = new MeshBasicMaterial({ map: tenement, side: DoubleSide });
  const boards = loader.load('courses/glasgow-barriers.webp');
  boards.colorSpace = SRGBColorSpace;
  const boardMaterial = new MeshBasicMaterial({ map: boards, side: DoubleSide });
  const civic = new MeshBasicMaterial({ map: chambers, side: DoubleSide, alphaTest: 0.55 });
  const faceGeometry = new PlaneGeometry(98, 32.67);
  const face = new Mesh(faceGeometry, civic);
  const start = course.place(0);
  face.position.set(start.x + 182.55, course.place(110).y + 16.47, -14);
  face.rotation.y = -Math.PI / 2;
  group.add(face);
  const banners = flags(course);
  group.add(banners.mesh);
  const finish = finishGantry();
  finish.group.position.set(start.x, start.y, start.z);
  group.add(finish.group);
  const projected = new Vector3();
  function screenX(mesh: Mesh, camera: Camera) {
    mesh.getWorldPosition(projected).project(camera);
    return Math.abs(projected.z) <= 1 ? projected.x : Infinity;
  }
  const geom = {
    body: new SphereGeometry(1, 7, 5),
    post: new CylinderGeometry(1, 1, 1, 7),
    hood: umbrella(),
  };
  const sizes = { body: 3200, post: 1300, hood: 350 };
  const lit = new MeshLambertMaterial(),
    cloth = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
  const batches = {
    body: new InstancedMesh(geom.body, lit, sizes.body),
    post: new InstancedMesh(geom.post, lit, sizes.post),
    hood: new InstancedMesh(geom.hood, cloth, sizes.hood),
  };
  const scratch = new Object3D(),
    colour = new Color(),
    count = { body: 0, post: 0, hood: 0 };
  for (const batch of Object.values(batches)) {
    batch.frustumCulled = false;
    group.add(batch);
  }
  const people: {
    station: number;
    x: number;
    y: number;
    z: number;
    h: number;
    rx: number;
    rz: number;
    phase: number;
    height: number;
    cover: boolean;
    coat: number;
    shade: number;
    skin: number;
  }[] = [];
  for (const [from, to] of [
    [-190, 169],
    [1320, 1490],
    [3460, 3670],
    [6090, 6285],
    [9090, 9410],
    [12680, 12890],
  ]) {
    for (let d = from!; d < to!; d += 1.6 + rng() * 1.6) {
      for (const side of [-1, 1]) {
        const station = (d + course.length) % course.length,
          lane = side * (6.47 + rng() * 1.18);
        const at = course.place(station, lane);
        const h = at.heading + side * 1.51;
        people.push({
          station,
          x: at.x,
          y: at.y + 0.14,
          z: at.z,
          h,
          rx: Math.cos(h),
          rz: -Math.sin(h),
          phase: rng() * 6,
          height: 0.85 + 0.24 * rng(),
          cover: rng() > 0.25,
          coat: [0x165c8e, 0xb13b32, 0x246b69, 0xe5af33, 0x393e5b][Math.floor(rng() * 5)]!,
          shade: [0x164e92, 0xb63047, 0xe0b74e, 0x13726f, 0x3d4250][Math.floor(rng() * 5)]!,
          skin: [0xb68668, 0xce9f81, 0x967157][Math.floor(rng() * 3)]!,
        });
      }
    }
  }
  function part(
    kind: keyof typeof batches,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    depth: number,
    yaw: number,
    roll: number,
    tone: number,
  ) {
    if (count[kind] >= sizes[kind]) return -1;
    const i = count[kind]++;
    scratch.position.set(x, y, z);
    scratch.rotation.set(0, yaw, roll, 'YXZ');
    scratch.scale.set(w, h, depth);
    scratch.updateMatrix();
    batches[kind].setMatrixAt(i, scratch.matrix);
    batches[kind].setColorAt(i, colour.setHex(tone));
    return i;
  }
  function staff(x: number, y: number, z: number) {
    part('post', x, y + 2.52, z, 0.039, 5.04, 0.039, 0, 0, 0x253640);
    part('body', x, y + 5.04, z, 0.072, 0.096, 0.072, 0, 0, 0xc59855);
  }
  const drops = new SphereGeometry(1, 5, 3),
    water = new MeshBasicMaterial({
      color: 0xc1cbd0,
      transparent: true,
      opacity: 0.33,
      depthWrite: false,
    });
  const spray = new InstancedMesh(drops, water, 54);
  spray.frustumCulled = false;
  group.add(spray);
  const state = {
      umbrellaHeight: 0,
      saltireHeight: 0,
      umbrellaGripGap: Infinity,
      sprayHeight: 0,
      gantryX: Infinity,
      chambersX: Infinity,
    },
    wheel = course.place(0);
  const up = new Vector3(0, 1, 0),
    axis = new Vector3();
  const shoulder = new Vector3(),
    elbow = new Vector3(),
    hand = new Vector3(),
    tip = new Vector3(),
    heel = new Vector3();
  // A sleeve is one half of a bent arm. The same operation stretches the
  // umbrella shaft between the bottom of the handle and the ferrule.
  function join(kind: 'body' | 'post', from: Vector3, to: Vector3, radius: number, tint: number) {
    if (count[kind] >= sizes[kind]) return -1;
    const i = count[kind]++;
    axis.subVectors(to, from);
    const length = axis.length();
    scratch.position.lerpVectors(from, to, 0.5);
    scratch.quaternion.setFromUnitVectors(up, axis.normalize());
    scratch.scale.set(radius, kind === 'body' ? length * 0.5 + radius * 0.55 : length, radius);
    scratch.updateMatrix();
    batches[kind].setMatrixAt(i, scratch.matrix);
    batches[kind].setColorAt(i, colour.setHex(tint));
    return i;
  }

  // Work from the submitted transforms so that an undersized pole or a
  // detached hand also shows up when following the spectator from the bike.
  function gripGap(palm: number, pole: number) {
    if (palm < 0 || pole < 0) return Infinity;
    batches.body.getMatrixAt(palm, scratch.matrix);
    hand.setFromMatrixPosition(scratch.matrix);
    batches.post.getMatrixAt(pole, scratch.matrix);
    tip.set(0, 0.5, 0).applyMatrix4(scratch.matrix);
    heel.set(0, -0.5, 0).applyMatrix4(scratch.matrix);
    axis.subVectors(tip, heel);
    hand.sub(heel);
    const fraction = Math.max(0, Math.min(1, hand.dot(axis) / axis.lengthSq()));
    return hand.addScaledVector(axis, -fraction).length();
  }
  type Spectator = (typeof people)[number];

  // Right and forward are relative to a person looking in at the road.
  function joint(out: Vector3, p: Spectator, right: number, lift: number, forward: number) {
    const { x, y, z, rx, rz, height: a } = p;
    return out.set(
      x + a * (rx * right + rz * forward),
      y + lift * a,
      z + a * (rz * right - rx * forward),
    );
  }

  function fan(p: Spectator, time: number, reduced: boolean, measure: boolean, close: boolean) {
    const { y, h, height: a, coat, skin, phase } = p;
    const move = reduced ? 0 : Math.sin(time * 2 + phase);
    const cheer = !p.cover && phase < 4.6;
    const breeze = reduced ? 0 : Math.sin(time * 2.45 + phase);
    for (const arm of [-1, 1]) {
      joint(heel, p, 0.111 * arm, 0, 0);
      part('post', heel.x, y + 0.39 * a, heel.z, 0.068 * a, 0.67 * a, 0.078 * a, h, 0, 0x334153);
      joint(heel, p, 0.111 * arm, 0.063, 0.045);
      part(
        'body',
        heel.x,
        heel.y,
        heel.z,
        0.083 * a,
        0.065 * a,
        0.157 * a,
        h,
        -arm * 0.02,
        0x242a33,
      );

      joint(shoulder, p, 0.191 * arm, 1.305, 0.061);
      if (arm === 1 && p.cover) {
        joint(elbow, p, 0.274, 1.033, 0.054);
        joint(hand, p, 0.294, 1.22 + 0.042 * move, 0.262);
      } else if (arm === -1 && cheer) {
        joint(elbow, p, -0.43, 1.43, 0.11);
        joint(hand, p, -0.48 + 0.102 * breeze, 1.715, 0.18 + 0.05 * move);
      } else {
        joint(elbow, p, 0.261 * arm, 1.052, 0.07);
        joint(hand, p, 0.239 * arm, 0.836 + 0.024 * move, 0.198);
      }
      join('body', shoulder, elbow, 0.091 * a, coat);
      join('body', elbow, hand, 0.079 * a, coat);
      const palm = part(
        'body',
        hand.x,
        hand.y,
        hand.z,
        0.068 * a,
        0.082 * a,
        0.063 * a,
        h,
        arm * 0.12,
        skin,
      );
      if (arm !== 1 || !p.cover) continue;

      const tilt = 0.11 + 0.08 * breeze;
      axis.set(-p.rx * Math.sin(tilt), Math.cos(tilt), -p.rz * Math.sin(tilt));
      tip.copy(hand).addScaledVector(axis, 1.075 * a);
      heel.copy(hand).addScaledVector(axis, -0.159 * a);
      const pole = join('post', heel, tip, 0.014 * a, 0x3d423f);
      part('body', heel.x, heel.y, heel.z, 0.032 * a, 0.078 * a, 0.032 * a, h, tilt, 0x7a4d31);
      part('body', tip.x, tip.y, tip.z, 0.029 * a, 0.057 * a, 0.029 * a, h, tilt, 0x393e44);
      // The cloth starts at the rim and rises 32 cm to its central rib.
      elbow.lerpVectors(hand, tip, 1 - 0.32 / 1.075);
      part('hood', elbow.x, elbow.y, elbow.z, a, a, a, h, tilt, p.shade);
      if (measure) {
        state.umbrellaHeight = elbow.y;
        state.umbrellaGripGap = gripGap(palm, pole);
      }
    }
    joint(shoulder, p, 0, 1.05, 0.034);
    part('body', shoulder.x, shoulder.y, shoulder.z, 0.24 * a, 0.407 * a, 0.17 * a, h, 0, coat);
    joint(shoulder, p, 0, 0.842, 0.02);
    part('body', shoulder.x, shoulder.y, shoulder.z, 0.228 * a, 0.154 * a, 0.166 * a, h, 0, coat);
    joint(shoulder, p, 0, 1.392, 0.053);
    part(
      'body',
      shoulder.x,
      shoulder.y,
      shoulder.z,
      0.201 * a,
      0.09 * a,
      0.168 * a,
      h,
      0.06,
      p.shade,
    );
    joint(shoulder, p, 0, 1.545, 0.079);
    part('body', shoulder.x, shoulder.y, shoulder.z, 0.133 * a, 0.167 * a, 0.136 * a, h, 0, skin);
    if (close) {
      joint(shoulder, p, 0, 1.517, 0.2);
      part('body', shoulder.x, shoulder.y, shoulder.z, 0.029 * a, 0.038 * a, 0.046 * a, h, 0, skin);
      for (const sign of [-1, 1]) {
        joint(shoulder, p, 0.048 * sign, 1.557, 0.203);
        part(
          'body',
          shoulder.x,
          shoulder.y,
          shoulder.z,
          0.016 * a,
          0.012 * a,
          0.014 * a,
          h,
          0,
          0x382e2d,
        );
      }
    }
    joint(shoulder, p, 0, 1.652, 0.064);
    part(
      'body',
      shoulder.x,
      shoulder.y,
      shoulder.z,
      0.149 * a,
      0.105 * a,
      0.157 * a,
      h,
      0.091,
      coat,
    );
    joint(shoulder, p, 0, 1.627, 0.188);
    part(
      'body',
      shoulder.x,
      shoulder.y,
      shoulder.z,
      0.138 * a,
      0.028 * a,
      0.101 * a,
      h,
      0.082,
      coat,
    );
  }

  function update(time: number, metres: number, speed: number, reduced: boolean) {
    count.body = count.post = count.hood = 0;
    const s = ((metres % course.length) + course.length) % course.length;
    let nearest = Infinity;
    state.umbrellaGripGap = Infinity;
    for (const person of people) {
      let ahead = person.station - s;
      if (ahead < -course.length / 2) ahead += course.length;
      if (ahead > course.length / 2) ahead -= course.length;
      if (ahead < -15 || ahead > 123) continue;
      const gap = Math.abs(ahead);
      const closest = person.cover && gap < nearest;
      if (closest) nearest = gap;
      fan(person, time, reduced, closest, gap < 30);
    }
    state.saltireHeight = banners.update(s, reduced ? 0 : time, staff);
    for (const kind of ['body', 'post', 'hood'] as const) {
      const batch = batches[kind];
      batch.count = count[kind];
      batch.instanceMatrix.needsUpdate = true;
      if (batch.instanceColor) batch.instanceColor.needsUpdate = true;
    }
    spray.visible = !reduced && speed > 1;
    if (spray.visible) {
      course.place(metres - 0.55, 0, wheel);
      spray.position.set(wheel.x, wheel.y + 0.035, wheel.z);
      spray.rotation.y = wheel.heading;
      // Tiny droplets leave the contact patch on different arcs and stretch
      // in their direction of flight. Faster wheels throw a longer plume.
      const pace = Math.min(1, speed / 40);
      for (let i = 0; i < spray.count; i++) {
        const phase = (time * (3.05 + 0.43 * Math.cos(i * 4.7)) + i * 0.618) % 1;
        const spread = 0.093 + 0.042 * Math.sin(i * 2.31);
        const lift = (0.66 + 0.29 * Math.sin(i * 3.7)) * (0.56 + pace * 0.68);
        const trail = (0.59 + 0.38 * Math.cos(i * 1.48)) * (0.73 + 0.99 * pace);
        const drop = 0.004 + 0.003 * (1 - phase) + 0.001 * Math.sin(i * 3.19);
        scratch.position.set(
          Math.sin(i * 13.1) * phase * spread,
          phase * (1 - phase) * lift,
          phase * trail,
        );
        scratch.scale.set(drop, drop * 2.31, drop);
        scratch.rotation.set(Math.atan2(trail, lift * (1 - 2 * phase)), 0, 0);
        scratch.updateMatrix();
        spray.setMatrixAt(i, scratch.matrix);
        if (i === 0) state.sprayHeight = scratch.position.y;
      }
      spray.instanceMatrix.needsUpdate = true;
    }
  }
  update(0, 0, 0, false);
  return {
    group,
    measure(camera: Camera) {
      state.gantryX = screenX(finish.sign, camera);
      state.chambersX = screenX(face, camera);
      return state;
    },
    wall,
    boardMaterial,
    update,
    dispose() {
      banners.dispose();
      finish.dispose();
      boards.dispose();
      boardMaterial.dispose();
      group.removeFromParent();
      for (const b of Object.values(batches)) b.dispose();
      spray.dispose();
      for (const g of Object.values(geom)) g.dispose();
      for (const owned of [drops, water, lit, cloth, faceGeometry, civic, wall, chambers, tenement])
        owned.dispose();
      group.clear();
    },
  };
}
