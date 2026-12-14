import { aimAtLandmark } from './road-view';
import {
  BoxGeometry,
  DynamicDrawUsage,
  MeshLambertMaterial,
  SphereGeometry,
  type BufferGeometry,
  Color,
  DoubleSide,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  Object3D,
  PlaneGeometry,
  SRGBColorSpace,
  RepeatWrapping,
  TextureLoader,
  TorusGeometry,
  type Texture,
  type Vector3,
} from 'three/webgpu';
import { mix, sin, smoothstep, uniform, uv, vec3 } from 'three/tsl';
import type { Course, CoursePlace } from './course';

const ASSETS = [
  'fan-palm',
  'leaning-palm',
  'paired-palms',
  'harbor',
  'trail',
  'skater',
  'cruiser',
  'surfer',
  'sand',
  'paving',
  'apartments',
  'hut',
] as const;
const printed = () => new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.4 });
const station = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });

const VIEWS = [
  [80, 110, -3.8, 1.45],
  [1860, 1882, -12, 3.3],
  [3210, 3245, -39, 0.2],
  [5060, 5090, 9, 6],
  [8490, 8790, -81, 20],
  [8800, 8830, 0, 9.4],
];

export class PacificPark {
  readonly root = new Group();
  readonly materials = {
    FanPalm: printed(),
    LeaningPalm: printed(),
    PairedPalms: printed(),
    HarborSign: printed(),
    BeachApartments: printed(),
    TowerBoards: printed(),
    BeachSand: new MeshBasicMaterial({ side: DoubleSide, vertexColors: true }),
    BraudeConcrete: new MeshBasicMaterial({ side: DoubleSide }),
    TrailShield: printed(),
    PacificWater: new MeshBasicNodeMaterial({ side: DoubleSide }),
  };
  private readonly clock = uniform(0);
  private readonly paint = new MeshLambertMaterial();
  private readonly actors = new Group();
  private readonly parts: { shape: BufferGeometry; node: Group; tint: Color }[] = [];
  private readonly batches: {
    mesh: InstancedMesh;
    parts: { actor: Object3D; node: Group; tint: Color }[];
  }[] = [];
  private readonly box = new BoxGeometry();
  private readonly oval = new SphereGeometry(1, 10, 7);
  private readonly tire = new TorusGeometry(0.306, 0.034, 8, 24);
  private readonly wall = new TorusGeometry(0.281, 0.019, 7, 24);
  private readonly flag = new Group();
  private readonly cloth: Group[] = [];
  private readonly cruisers = [this.buildCruiser(), this.buildCruiser()];

  private readonly card = new PlaneGeometry(1, 1);
  private readonly rimGeometry = new TorusGeometry(1, 0.012, 5, 64);
  private readonly cream = new MeshBasicMaterial({ color: 0xf4dcb6 });
  private readonly blue = new MeshBasicMaterial({ color: 0x497088 });
  private readonly red = new MeshBasicMaterial({ color: 0xcb5046 });
  private readonly wheel = new Group();
  private readonly cabins = new InstancedMesh(this.box, this.cream, 20);
  private readonly roofs = new InstancedMesh(this.box, this.cream, 20);
  private readonly spokes = new InstancedMesh(this.box, this.cream, 40);
  private readonly train = new InstancedMesh(this.box, this.red, 4);
  private readonly dummy = new Object3D();
  private readonly rider = station();
  private readonly people = [printed(), printed(), printed()];
  private readonly beachgoers: Mesh[] = [];
  private readonly sampled = station();
  private readonly reads = {
    santamonicaStation: 0,
    crankAngle: 0,
    flagTip: 0,
    skaterStride: 0,
    gondolaRise: 0,
    coasterTravel: 0,
  };
  static async load(course: Course) {
    const loader = new TextureLoader();
    const results = await Promise.allSettled(
      ASSETS.map((n) => loader.loadAsync('courses/santamonica-' + n + '.webp')),
    );
    const textures = results.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    const failure = results.find((r) => r.status === 'rejected');
    if (failure) {
      for (const texture of textures) texture.dispose();
      throw failure.reason;
    }
    return new PacificPark(course, textures);
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    const park = course.file.pacificPark!;
    const faces = [
      this.materials.FanPalm,
      this.materials.LeaningPalm,
      this.materials.PairedPalms,
      this.materials.HarborSign,
      this.materials.TrailShield,
      ...this.people,
      this.materials.BeachSand,
      this.materials.BraudeConcrete,
      this.materials.BeachApartments,
      this.materials.TowerBoards,
    ];
    for (const [i, material] of faces.entries()) {
      const texture = textures[i]!;
      texture.colorSpace = SRGBColorSpace;
      texture.flipY = i >= 5 && i <= 7;
      if (i === 8 || i === 9) {
        texture.wrapS = texture.wrapT = RepeatWrapping;
        texture.anisotropy = 4;
      }
      material.map = texture;
    }
    const offshore = uv().y.oneMinus();
    const swell = sin(
      offshore
        .mul(0.74)
        .add(sin(uv().x.mul(0.16)))
        .sub(this.clock.mul(1.25)),
    );
    const foam = smoothstep(0.79, 0.99, swell).mul(smoothstep(1, 32, offshore).oneMinus());
    this.materials.PacificWater.colorNode = mix(
      mix(vec3(0.19, 0.45, 0.48), vec3(0.08, 0.29, 0.38), smoothstep(0, 52, offshore)),
      vec3(0.83, 0.88, 0.8),
      foam,
    );
    this.wheel.position.set(...park.wheelCentre);
    this.root.add(this.wheel);
    this.wheel.rotation.y = Math.PI / 2;
    const rim = new Mesh(this.rimGeometry, this.cream);
    rim.scale.setScalar(park.wheelRadius);
    this.wheel.add(rim, this.spokes, this.cabins, this.roofs);
    const hub = new Mesh(this.box, this.blue);
    hub.scale.set(2.1, 2.1, 2.7);
    this.wheel.add(hub);
    for (let i = 0; i < 20; i++) {
      const tint = new Color([0xc8544c, 0xe9b553, 0x51a8a2, 0x6199b6, 0xd78878][i % 5]!);
      this.cabins.setColorAt(i, tint);
      this.roofs.setColorAt(i, tint);
    }
    this.root.add(this.train);
    for (let i = 0; i < 6; i++) {
      const m = new Mesh(this.card, this.people[i % 3]!);
      this.root.add(m);
      this.beachgoers.push(m);
    }
    for (const m of [this.spokes, this.cabins, this.roofs, this.train]) m.frustumCulled = false;
    this.makeFlag();
    this.batchParts();
    this.update(0, 0);
  }
  // A part in the pose tree has only a transform. Each shape is drawn once
  // across the visible visitors, with a colour and matrix per instance.
  private part(
    parent: Group,
    tint: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    shape: BufferGeometry = this.oval,
  ) {
    const node = new Group();
    node.position.set(x, y, z);
    node.scale.set(w, h, d);
    parent.add(node);
    this.parts.push({ node, tint: new Color(tint), shape });
    return node;
  }

  private batchParts() {
    for (const shape of new Set(this.parts.map((part) => part.shape))) {
      const parts = this.parts
        .filter((part) => part.shape === shape)
        .map(({ node, tint }) => {
          let actor: Object3D = node;
          while (actor.parent && actor.parent !== this.actors) actor = actor.parent;
          return { actor, node, tint };
        });
      const mesh = new InstancedMesh(shape, this.paint, parts.length);
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      // Actors move between different sections of the beach. Cull each at its
      // home station below, independently of the batch's initial bounds.
      mesh.frustumCulled = false;
      this.root.add(mesh);
      this.batches.push({ mesh, parts });
    }
    this.parts.length = 0;
  }

  private drawVisitors() {
    for (const actor of this.actors.children) if (actor.visible) actor.updateMatrixWorld();
    for (const { mesh, parts } of this.batches) {
      let n = 0;
      for (const { actor, node, tint } of parts) {
        if (!actor.visible) continue;
        mesh.setMatrixAt(n, node.matrixWorld);
        mesh.setColorAt(n++, tint);
      }
      mesh.count = n;
      mesh.visible = n > 0;
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    }
  }

  // Fit a segment between its joints in the actor's vertical plane.
  private segment(node: Group, ay: number, az: number, by: number, bz: number) {
    node.position.y = (ay + by) * 0.5;
    node.position.z = (az + bz) * 0.5;
    node.scale.y = Math.hypot(by - ay, bz - az) * 0.5 + 0.015;
    node.rotation.x = Math.atan2(bz - az, by - ay);
  }

  private buildCruiser() {
    const body = new Group();
    this.actors.add(body);
    const teal = 0x57cdbe,
      cream = 0xfff2ce,
      skin = 0xc48058,
      hair = 0x34231b,
      peach = 0xef664a,
      navy = 0x213349;
    const rod = (
      ay: number,
      az: number,
      by: number,
      bz: number,
      r: number,
      tint: number,
      x = 0,
    ) => {
      const part = this.part(body, tint, x, 0, 0, r, 1, r);
      this.segment(part, ay, az, by, bz);
      return part;
    };
    const wheels = [-0.584, 0.584].map((z) => {
      const hub = new Group();
      hub.position.set(0, 0.341, z);
      body.add(hub);
      for (const [surface, color] of [
        [this.tire, 0x443938],
        [this.wall, cream],
      ] as const) {
        const ring = this.part(hub, color, 0, 0, 0, 1, 1, 1, surface);
        ring.rotation.y = Math.PI / 2;
      }
      this.part(hub, navy, 0, 0, 0, 0.083, 0.05, 0.05);
      for (let i = 0; i < 6; i++)
        this.part(hub, i ? 0xa8baba : cream, 0, 0, 0, 0.006, 0.275, 0.006).rotation.x =
          (i * Math.PI) / 6;
      this.part(hub, 0xff8e27, 0, 0.186, 0, 0.012, 0.047, 0.016);
      return hub;
    });
    const crank = this.part(body, navy, 0, 0.31, 0, 0.062, 0.127, 0.127);
    rod(0.341, -0.584, 0.31, 0, 0.022, teal);
    rod(0.341, -0.584, 0.815, -0.164, 0.02, teal);
    rod(0.31, 0, 0.94, -0.214, 0.027, teal);
    rod(0.31, 0, 0.782, 0.405, 0.039, teal);
    rod(0.655, -0.11, 0.536, 0.129, 0.024, teal);
    rod(0.536, 0.129, 0.817, 0.395, 0.024, teal);
    rod(0.341, 0.584, 0.994, 0.31, 0.026, teal);
    rod(0.994, 0.31, 1.176, 0.287, 0.022, cream);
    this.part(body, cream, 0, 1.174, 0.287, 0.301, 0.019, 0.019);
    this.part(body, 0x7b462e, 0, 0.942, -0.182, 0.134, 0.041, 0.172);
    this.part(body, 0xc58747, 0, 0.937, 0.572, 0.398, 0.231, 0.306, this.box);
    for (const h of [0.842, 0.932, 1.043])
      this.part(body, 0xe6b06c, 0, h, 0.572, 0.412, 0.022, 0.324, this.box);
    this.part(body, peach, 0, 1.242, -0.119, 0.224, 0.319, 0.159).rotation.x = 0.27;
    this.part(body, navy, 0, 1.004, -0.197, 0.206, 0.143, 0.161);
    this.part(body, skin, 0, 1.601, -0.024, 0.115, 0.151, 0.121);
    this.part(body, hair, 0, 1.672, -0.062, 0.126, 0.132, 0.147);
    this.part(body, cream, 0, 1.732, -0.031, 0.147, 0.117, 0.157);
    this.part(body, teal, 0, 1.771, -0.026, 0.147, 0.068, 0.156);
    this.part(body, navy, 0, 1.633, 0.073, 0.127, 0.029, 0.037);
    this.part(body, skin, 0, 1.589, 0.093, 0.021, 0.028, 0.02);
    const legs = [-1, 1].map((sign) => {
      rod(1.408, -0.061, 1.202, 0.053, 0.065, skin, 0.222 * sign);
      rod(1.202, 0.053, 1.174, 0.25, 0.052, skin, 0.241 * sign);
      rod(1.408, -0.061, 1.294, 0.003, 0.076, peach, 0.212 * sign);
      rod(1.174, 0.292, 1.174, 0.181, 0.023, navy, 0.245 * sign);
      this.part(body, skin, 0.245 * sign, 1.175, 0.235, 0.046, 0.043, 0.053);
      const x = sign * 0.12;
      return {
        sign,
        arm: rod(0, 0, 0, 0, 0.016, cream, 0.08 * sign),
        pedal: this.part(body, navy, x, 0, 0, 0.11, 0.021, 0.102, this.box),
        thigh: rod(0, 0, 0, 0, 0.087, navy, x),
        shin: rod(0, 0, 0, 0, 0.061, skin, x),
        shoe: this.part(body, cream, x, 0, 0, 0.056, 0.045, 0.126),
      };
    });
    this.part(body, 0x7b6757, 0.043, 0.013, -0.012, 0.207, 0.008, 0.903);
    return { body, wheels, crank, legs };
  }

  private makeFlag() {
    this.actors.add(this.flag);
    const mast = this.course.place(1882, -12.035, this.sampled);
    this.flag.position.set(
      mast.x + 1.55 * Math.sin(mast.heading),
      mast.y + 7.069,
      mast.z + 1.55 * Math.cos(mast.heading),
    );
    this.flag.rotation.y = mast.heading;
    let parent = this.flag;
    for (let n = 0; n < 10; n++) {
      const seam = new Group();
      if (n) seam.position.z = 0.194;
      parent.add(seam);
      this.cloth.push(seam);
      for (let j = 0; j < 7; j++)
        this.part(
          seam,
          n < 4 && j < 4 ? 0x224384 : j % 2 ? 0xfff8df : 0xf73435,
          0,
          -0.078 - 0.151 * j,
          0.097,
          0.023,
          0.153,
          0.196,
          this.box,
        );
      if (n < 4)
        for (let j = 0; j < 3; j++)
          this.part(
            seam,
            0xfff8df,
            0,
            -0.09 - 0.193 * j - 0.044 * (n % 2),
            0.097,
            0.018,
            0.046,
            0.046,
          );
      parent = seam;
    }
  }

  private promenade(metres: number, time: number) {
    this.flag.visible = Math.abs(1882 - metres) < 205;
    if (this.flag.visible) {
      for (const [n, seam] of this.cloth.entries()) {
        seam.rotation.y = (n ? 0 : -0.387) + 0.154 * Math.sin(time * 4.65 - n * 0.839);
        seam.rotation.x = (n ? 0 : 0.168) + 0.0401 * Math.cos(time * 3.82 - n * 0.72);
      }
      this.reads.flagTip = this.cloth[9]!.rotation.y;
    }
    // Cycle traffic follows the seaward walk. Recycle only outside its visible span.
    const pace = 3.05,
      phase = 89.5 + pace * (30 - time),
      gap = 317;
    for (const [i, { body, wheels, crank, legs }] of this.cruisers.entries()) {
      const d = phase + gap * (Math.floor((metres - phase + 62) / gap) + i);
      body.visible = d >= -30 && d <= 8880 && d - metres < 260;
      if (!body.visible) continue;
      const p = this.course.place(d, -5.403, this.sampled);
      body.position.set(p.x, p.y - 0.031, p.z);
      body.rotation.y = p.heading;
      for (const w of wheels) w.rotation.x = (time * pace) / 0.341;
      crank.rotation.x = (time * pace) / 0.637;
      this.reads.crankAngle = crank.rotation.x;
      for (const { sign, arm, pedal, thigh, shin, shoe } of legs) {
        const y = 0.31 + 0.169 * sign * Math.cos(crank.rotation.x);
        const z = 0.169 * sign * Math.sin(crank.rotation.x);
        this.segment(arm, 0.31, 0, y, z);
        pedal.position.setY(y).setZ(z);
        shoe.position.setY(y + 0.056).setZ(z + 0.018);
        // Intersect equal-radius arcs from the hip and ankle. The knee bends forward.
        const ankleY = y + 0.084,
          ankleZ = z - 0.019,
          dy = ankleY - 1.009,
          dz = ankleZ + 0.175;
        const span = Math.hypot(dy, dz);
        const rise = Math.sqrt(Math.max(0, 0.438 ** 2 - (span * 0.5) ** 2)) / span;
        const ky = 1.009 + dy * 0.5 + rise * dz,
          kz = -0.175 + dz * 0.5 - rise * dy;
        this.segment(thigh, 1.009, -0.175, ky, kz);
        this.segment(shin, ky, kz, ankleY, ankleZ);
      }
    }
  }

  private pose(
    mesh: InstancedMesh,
    i: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    angle = 0,
  ) {
    const p = this.dummy;
    p.position.set(x, y, z);
    p.rotation.set(0, 0, angle);
    p.scale.set(w, h, d);
    p.updateMatrix();
    mesh.setMatrixAt(i, p.matrix);
  }
  update(metres: number, time: number) {
    this.clock.value = time;
    this.reads.santamonicaStation = metres;
    const park = this.course.file.pacificPark!;
    this.wheel.visible = this.train.visible = metres > 7550;
    if (this.wheel.visible) {
      for (let i = 0; i < 20; i++) {
        const a = (i * Math.PI) / 10 + time * 0.064,
          x = park.wheelRadius * Math.cos(a),
          y = park.wheelRadius * Math.sin(a);
        for (let j = 0; j < 2; j++)
          this.pose(
            this.spokes,
            2 * i + j,
            x * 0.5,
            y * 0.5,
            j - 0.5,
            park.wheelRadius,
            0.12,
            0.12,
            a,
          );
        this.pose(this.cabins, i, x, y - 1, 0, 1.8, 1.05, 1.55);
        this.pose(this.roofs, i, x, y + 0.08, 0, 1.92, 0.2, 1.64);
        if (!i) this.reads.gondolaRise = y;
      }
      const track = park.track,
        count = track.length - 1;
      for (let i = 0; i < 4; i++) {
        const u = (time * 3.2 + count - i * 0.98) % count,
          index = Math.floor(u),
          a = track[index]!,
          b = track[index + 1]!,
          t = u - index;
        const p = this.dummy;
        p.position.set(
          a[0] + (b[0] - a[0]) * t,
          a[1] + (b[1] - a[1]) * t + 0.55,
          a[2] + (b[2] - a[2]) * t,
        );
        p.rotation.set(0, Math.atan2(b[0] - a[0], b[2] - a[2]), 0);
        p.rotateX(-Math.atan2(b[1] - a[1], Math.hypot(b[0] - a[0], b[2] - a[2])));
        p.scale.set(1.35, 1.02, 1.68);
        p.updateMatrix();
        this.train.setMatrixAt(i, p.matrix);
        if (!i) this.reads.coasterTravel = p.position.x;
      }
      for (const m of [this.spokes, this.cabins, this.roofs, this.train])
        m.instanceMatrix.needsUpdate = true;
    }
    this.promenade(metres, time);
    this.drawVisitors();
    const rider = this.course.place(metres, 0, this.rider);
    for (const [i, m] of this.beachgoers.entries()) {
      const kind = i % 3,
        interval = 177;
      const base = Math.floor((metres - 6) / interval) + Math.floor(i / 3);
      const d = base * interval + kind * 9 + 7 * Math.sin(time * 0.19 + base);
      const left = kind === 2 ? -(47 + 14 * Math.sin(d / 277)) : kind === 1 ? 7.4 : -4.1;
      const pt = this.course.place(d, left, this.sampled);
      const height = kind === 2 ? 1.07 : 1.82;
      m.position.set(
        pt.x,
        kind === 2 ? 0.75 + height * 0.5 + 0.13 * Math.sin(time + d) : pt.y + height * 0.5 + 0.08,
        pt.z,
      );
      m.rotation.set(
        0,
        Math.atan2(rider.x - pt.x, rider.z - pt.z),
        kind === 0 ? 0.055 * Math.sin(time * 3 + i) : 0,
      );
      m.scale.set(kind === 1 ? 2.1 : kind === 2 ? 2.25 : 1.16, height, 1);
      if (!i) this.reads.skaterStride = m.rotation.z;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    const view = VIEWS.find((v) => Math.abs(metres - v[0]!) < 55);
    if (!view) return;
    const [anchor, target, lane, lift] = view as [number, number, number, number];

    const r = this.course.place(metres, 0, this.rider),
      t = this.course.place(target, lane, this.sampled);
    // Carry the target forward on exit so the sightline never turns back through the bike.
    const past = Math.max(0, metres - anchor);
    const carry = (past * past) / (past + 3);
    t.x -= Math.sin(r.heading) * carry;
    t.z -= Math.cos(r.heading) * carry;
    const u = Math.min(1, (55 - Math.abs(metres - anchor)) / 32, Math.max(0, 1 - past / 48));
    const w = u * u * (3 - 2 * u);
    aimAtLandmark(camera, ahead, r, t, w, lift, 2.4, 5.1, 19);
  }
  report() {
    return this.reads;
  }
  dispose() {
    this.root.clear();
    for (const item of [
      this.box,
      this.rimGeometry,
      this.tire,
      this.wall,
      this.oval,
      this.paint,
      ...this.batches.map((b) => b.mesh),
      this.card,
      this.cream,
      this.blue,
      this.red,
      this.spokes,
      this.cabins,
      this.roofs,
      this.train,
      ...this.people,
      ...Object.values(this.materials),
      ...this.textures,
    ])
      item.dispose();
  }
}
