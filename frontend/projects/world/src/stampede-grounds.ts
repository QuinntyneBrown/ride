import { aimAtLandmark, roadView } from './road-view';
import {
  BoxGeometry,
  CylinderGeometry,
  DoubleSide,
  Group,
  Color,
  Object3D,
  InstancedMesh,
  Float32BufferAttribute,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MeshLambertMaterial,
  RepeatWrapping,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  TorusGeometry,
  BufferGeometry,
  type Texture,
  Vector3,
} from 'three/webgpu';
import { positionWorld, texture } from 'three/tsl';
import type { Course, CoursePlace } from './course';
const views = [
  [120, 151, 0, 4.01],
  [2230, 2234.6, -7.85, 2.31],
  [4540, 4551, -7.9, 1.6],
  [6910, 6944, -42, 6.5],
  [9120, 9138, 19, 3],
  [12650, 12682, -15, 8],
] as const;
const scratch = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });

// The white hat has a dipped front, curled sides and a cattleman crease
// down the middle of its crown. The ribbon follows the same tapered shell.
function hatSurface(piece: 'brim' | 'band' | 'crown') {
  const points: number[] = [];
  const faces: number[] = [];
  const rings: [number, number][] =
    piece === 'brim'
      ? [
          [0.43, 0.04],
          [0.62, 0.01],
          [0.83, 0.02],
          [0.95, 0.05],
          [1, 0.1],
          [0.997, 0.13],
        ]
      : piece === 'band'
        ? [
            [0.493, 0.08],
            [0.48, 0.215],
          ]
        : [
            [0.49, 0.03],
            [0.46, 0.24],
            [0.43, 0.48],
            [0.38, 0.6],
            [0.32, 0.63],
            [0.17, 0.61],
            [0, 0.6],
          ];
  for (let i = 0; i < rings.length; i++) {
    const [r, h] = rings[i]!;
    for (let j = 0; j < 40; j++) {
      const a = (j * Math.PI) / 20;
      const x = r * Math.cos(a),
        z = r * Math.sin(a);
      const y =
        piece === 'brim'
          ? h + 0.35 * x ** 4 - 0.15 * z * z
          : h - 0.13 * Math.exp(-86 * x * x) * Math.max(0, (h - 0.4) * 5);
      points.push(0.88 * x, y, z);
      if (i > 0) {
        const u = i * 40 + j,
          v = i * 40 + ((j + 1) % 40);
        faces.push(u - 40, u, v, v, v - 40, u - 40);
      }
    }
  }
  const geo = new BufferGeometry();
  geo.setAttribute('position', new Float32BufferAttribute(points, 3));
  geo.setIndex(faces);
  geo.computeVertexNormals();
  return geo;
}

export class StampedeGrounds {
  readonly root = new Group();
  readonly materials = {
    RodeoStand: new MeshBasicMaterial({ side: DoubleSide }),
    WesternShops: new MeshBasicMaterial({ side: DoubleSide }),
    WhiteHats: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.46 }),
    CalgarySkyline: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.38 }),
    RiverCamp: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.4 }),
    ParadeRoad: new MeshBasicNodeMaterial({ side: DoubleSide }),
  };
  private readonly float = new Group();
  private readonly team = new Group();
  private readonly midway = new Group();
  private readonly wheel = new Group();
  private readonly cabins: Group[] = [];
  private readonly legs: Group[] = [];
  private readonly floatWheels: Group[] = [];
  private readonly wagonWheels: Group[] = [];
  private readonly box = new BoxGeometry();
  private readonly cylinder = new CylinderGeometry(1, 1, 1, 12);
  private readonly ball = new SphereGeometry(1, 8, 6);
  private readonly rim = new TorusGeometry(1, 0.075, 6, 20);
  private readonly band = new Group();
  private readonly hat = new Group();
  private readonly mallets: Group[] = [];
  private readonly boots: Group[] = [];
  private readonly brim = hatSurface('brim');
  private readonly crown = hatSurface('crown');
  private readonly ribbon = hatSurface('band');
  private readonly bell = new CylinderGeometry(1, 0.25, 1, 12, 1, true);
  private readonly paint = new MeshLambertMaterial({ side: DoubleSide });
  private readonly pending = new Map<BufferGeometry, { node: Object3D; colour: number }[]>();
  private readonly batches: { rig: Group; parts: Object3D[]; batch: InstancedMesh }[] = [];
  private readonly assemblies = [this.band, this.float, this.team, this.midway];
  private readonly point = scratch();
  private readonly target = scratch();
  private readonly poses = {
    bassMallet: null as number | null,
    hatTip: null as number | null,
    floatAxle: null as number | null,
    horseStride: null as number | null,
    wheelAngle: null as number | null,
  };
  static async load(course: Course) {
    const loader = new TextureLoader();
    const result = await Promise.allSettled(
      [
        'stampede-fronts',
        'stampede-crowd',
        'stampede-skyline',
        'stampede-riders',
        'fishhill-tarmac',
        'stampede-stand',
      ].map((n) => loader.loadAsync('courses/' + n + '.webp')),
    );
    const maps = result.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    const error = result.find((r) => r.status === 'rejected');
    if (error) {
      for (const m of maps) m.dispose();
      throw error.reason;
    }
    return new StampedeGrounds(course, maps);
  }
  private constructor(
    private readonly course: Course,
    private readonly maps: Texture[],
  ) {
    for (const m of maps) {
      m.colorSpace = SRGBColorSpace;
      m.flipY = false;
    }
    const [shop, hats, sky, camp, road, stand] = maps as [
      Texture,
      Texture,
      Texture,
      Texture,
      Texture,
      Texture,
    ];
    this.materials.WesternShops.map = shop;
    this.materials.WhiteHats.map = hats;
    this.materials.CalgarySkyline.map = sky;
    this.materials.RiverCamp.map = camp;
    this.materials.RodeoStand.map = stand;
    road.wrapS = road.wrapT = RepeatWrapping;
    this.materials.ParadeRoad.colorNode = texture(road, positionWorld.xz.mul(0.13)).rgb;
    this.buildBand();
    this.batch(this.band);
    this.buildFloat();
    this.batch(this.float);
    this.buildTeam();
    this.batch(this.team);
    this.buildWheel();
    this.batch(this.midway);
    this.place(this.midway, 12682, -17);
    this.update(0, 0);
  }
  private part(
    g: Group,
    geo: BufferGeometry,
    c: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
  ) {
    const node = new Object3D();
    node.position.set(x, y, z);
    node.scale.set(w, h, d);
    g.add(node);
    let list = this.pending.get(geo);
    if (!list) {
      list = [];
      this.pending.set(geo, list);
    }
    list.push({ node, colour: c });
    return node;
  }

  // Each moving assembly submits one draw per shape, including the small
  // fittings. Update only visible rigs and keep the colour buffers static.
  private batch(rig: Group) {
    const ink = new Color();
    for (const [geo, items] of this.pending) {
      const batch = new InstancedMesh(geo, this.paint, items.length);
      items.forEach(({ colour }, i) => batch.setColorAt(i, ink.setHex(colour)));
      batch.frustumCulled = false;
      this.batches.push({ rig, parts: items.map(({ node }) => node), batch });
      this.root.add(batch);
    }
    this.pending.clear();
  }

  private rod(
    g: Group,
    c: number,
    x: number,
    y: number,
    z: number,
    u: number,
    v: number,
    w: number,
    r: number,
  ) {
    const dir = new Vector3(u - x, v - y, w - z);
    const p = this.part(
      g,
      this.cylinder,
      c,
      (x + u) * 0.5,
      (y + v) * 0.5,
      (z + w) * 0.5,
      r,
      dir.length(),
      r,
    );
    p.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), dir.normalize());
    return p;
  }

  private whiteHat(g: Group, x: number, y: number, z: number, size: number) {
    this.part(g, this.brim, 0xfff9e9, x, y, z, size, size, size);
    this.part(g, this.crown, 0xfffaee, x, y, z, size, size, size);
    this.part(g, this.ribbon, 0x962828, x, y, z, size, size, size);
  }
  private axle(g: Group, x: number, y: number, z: number, r: number) {
    const hub = new Group();
    hub.position.set(x, y, z);
    g.add(hub);
    this.part(hub, this.rim, 0x483b32, 0, 0, 0, r, r, r).rotation.y = Math.PI / 2;
    for (let i = 0; i < 5; i++)
      this.part(hub, this.box, 0xae8a57, 0, 0, 0, 0.075, 0.06, 1.91 * r).rotation.x =
        (i * Math.PI) / 5;
    return hub;
  }
  private cowboy(g: Group, x: number, y: number, z: number, shirt: number) {
    this.part(g, this.ball, shirt, x, y + 0.38, z, 0.24, 0.36, 0.17);
    this.part(g, this.ball, 0xa47355, x, y + 0.86, z, 0.14, 0.18, 0.14);
    this.part(g, this.ball, 0xf0dfbd, x, y + 1, z, 0.245, 0.043, 0.23);
    this.part(g, this.ball, 0xeee1cb, x, y + 1.07, z, 0.15, 0.115, 0.15);
  }
  private buildBand() {
    const ink = 0x172030,
      red = 0xc32525,
      gold = 0xf7bb42,
      cream = 0xfff4dd;
    for (const side of [-1, 1]) {
      for (let j = 0; j < 8; j++) {
        const x = side * (5.88 + 1.08 * (j % 2)),
          z = 6 - 2.1 * Math.floor(j / 2);
        const player = new Group();
        this.band.add(player);
        player.position.set(x, 0.136, z);
        player.rotation.y = Math.PI + side * 0.36;
        this.part(player, this.ball, 0x735444, 0, 0.012, 0, 0.47, 0.008, 0.31);
        const skin = [0x9b6243, 0xcd946c, 0xe6ae87, 0x754735][(j + side + 2) % 4]!;
        this.part(player, this.ball, red, 0, 1.18, 0, 0.217, 0.37, 0.151);
        this.part(player, this.cylinder, ink, 0, 0.948, 0, 0.19, 0.094, 0.134);
        this.part(player, this.box, gold, 0, 0.955, -0.133, 0.085, 0.067, 0.015);
        this.part(player, this.ball, skin, 0, 1.62, -0.014, 0.125, 0.172, 0.132);
        this.part(player, this.cylinder, ink, 0, 1.476, 0, 0.113, 0.077, 0.113);
        this.whiteHat(player, 0, 1.746, -0.019, 0.28);
        for (const s of [-1, 1]) {
          const boot = new Group();
          player.add(boot);
          boot.position.set(0.1 * s, 0.92, 0);
          this.boots.push(boot);
          this.part(boot, this.cylinder, ink, 0, -0.404, 0, 0.084, 0.83, 0.093);
          this.part(boot, this.ball, 0x2a2426, 0, -0.847, -0.043, 0.089, 0.069, 0.144);
          this.part(boot, this.box, gold, 0.081 * s, -0.4, 0, 0.01, 0.69, 0.024);
          this.rod(player, red, 0.158 * s, 1.39, 0, 0.248 * s, 1.16, -0.11, 0.076);
        }
        if (j % 4 < 2) {
          this.part(player, this.cylinder, ink, 0, 1.14, -0.483, 0.308, 0.364, 0.308).rotation.z =
            Math.PI / 2;
          for (const s of [-1, 1]) {
            this.part(
              player,
              this.cylinder,
              cream,
              0.184 * s,
              1.14,
              -0.483,
              0.291,
              0.018,
              0.291,
            ).rotation.z = Math.PI / 2;
            this.part(
              player,
              this.rim,
              red,
              0.191 * s,
              1.14,
              -0.483,
              0.294,
              0.294,
              0.25,
            ).rotation.y = Math.PI / 2;
            this.rod(player, cream, 0.248 * s, 1.16, -0.11, 0.253 * s, 1.038, -0.32, 0.052);
            const mount = new Group();
            player.add(mount);
            mount.position.set(0.26 * s, 1.038, -0.32);
            this.mallets.push(mount);
            this.rod(mount, gold, 0, 0, 0, 0, 0.172, -0.227, 0.019);
            this.part(mount, this.ball, cream, 0, 0.172, -0.227, 0.063, 0.062, 0.063);
          }
        } else {
          for (const s of [-1, 1])
            this.rod(player, cream, 0.248 * s, 1.16, -0.11, 0.046 * s, 1.54, -0.31, 0.052);
          this.rod(player, gold, 0, 1.57, -0.143, 0, 1.61, -0.57, 0.032);
          this.part(player, this.rim, gold, 0, 1.493, -0.34, 0.091, 0.148, 0.18).rotation.y =
            Math.PI / 2;
          this.part(player, this.bell, gold, 0, 1.62, -0.614, 0.156, 0.24, 0.156).rotation.x =
            -1.49;
          this.part(
            player,
            this.cylinder,
            0x8e5319,
            0,
            1.63,
            -0.714,
            0.128,
            0.022,
            0.128,
          ).rotation.x = Math.PI / 2;
        }
      }
    }
    this.place(this.band, 133, 0);
    this.band.rotation.order = 'YXZ';
    this.band.rotation.x = this.point.pitch;
  }

  private buildFloat() {
    const red = 0xcd3436,
      gold = 0xf9bb40,
      cream = 0xffeecc;
    this.part(this.float, this.ball, 0x56473e, 0, 0.142, 0, 1.64, 0.012, 3.43);
    this.part(this.float, this.box, 0x8c2723, 0, 0.93, 0, 2.51, 0.62, 6.46);
    this.part(this.float, this.box, gold, 0, 1.25, 0, 2.74, 0.134, 6.69);
    this.part(this.float, this.box, 0x26788a, 0, 1.38, 0, 2.58, 0.15, 6.5);
    this.part(this.float, this.cylinder, red, 0, 1.625, 0, 1.17, 0.38, 1.4);
    this.part(this.float, this.cylinder, gold, 0, 1.84, 0, 1.19, 0.072, 1.44);
    this.hat.position.y = 1.86;
    this.hat.rotation.y = -0.42;
    this.whiteHat(this.hat, 0, 0, 0, 2.57);
    this.float.add(this.hat);
    for (const s of [-1, 1]) {
      for (const z of [-2.12, 2.12])
        this.floatWheels.push(this.axle(this.float, s * 1.316, 0.71, z, 0.54));
      for (let j = -12; j <= 12; j++) {
        const z = j * 0.251;
        this.part(
          this.float,
          this.ball,
          j % 2 ? cream : red,
          s * 1.295,
          1.346,
          z,
          0.142,
          0.17,
          0.14,
        );
        this.part(this.float, this.ball, gold, s * 1.265, 0.824, z, 0.043, 0.047, 0.048);
      }
      for (let k = -1; k <= 1; k++) {
        this.rod(this.float, gold, k * 0.951, 1.38, 3 * s, k * 0.951, 2.21, 3 * s, 0.04);
        this.part(this.float, this.ball, 0xf99f20, k * 0.951, 2.24, 3 * s, 0.143, 0.143, 0.143);
        for (let j = 0; j < 10; j++) {
          const a = (j * Math.PI) / 5;
          this.part(
            this.float,
            this.ball,
            cream,
            k * 0.951 + 0.199 * Math.cos(a),
            2.24 + 0.199 * Math.sin(a),
            3 * s,
            0.123,
            0.066,
            0.054,
          ).rotation.z = a;
        }
      }
    }
  }
  private buildTeam() {
    this.part(this.team, this.box, 0x91572e, 0, 0.92, 1.35, 1.69, 0.76, 2.87);
    this.part(this.team, this.ball, 0xded1b5, 0, 1.69, 1.55, 0.87, 0.85, 1.38);
    for (const z of [0.43, 1.4, 2.32]) {
      const hoop = this.part(this.team, this.rim, 0x9e7954, 0, 1.63, z, 0.88, 0.87, 0.86);
      hoop.scale.z = 0.33;
    }
    for (const side of [-1, 1])
      for (const z of [0.25, 2.37])
        this.wagonWheels.push(this.axle(this.team, side * 0.91, 0.63, z, 0.61));
    this.cowboy(this.team, 0, 1.16, -0.23, 0xa93e37);
    for (let i = 0; i < 4; i++) {
      const x = i % 2 === 0 ? -0.65 : 0.65,
        z = -2.35 - Math.floor(i / 2) * 2.28;
      const coat = [0x77523a, 0x78492f, 0x5d4537, 0xac7651][i]!;
      this.part(this.team, this.ball, coat, x, 1.18, z, 0.32, 0.43, 0.81);
      const neck = this.part(this.team, this.ball, coat, x, 1.57, z - 0.57, 0.24, 0.48, 0.29);
      neck.rotation.x = -0.44;
      this.part(this.team, this.ball, coat, x, 1.86, z - 0.83, 0.203, 0.24, 0.39);
      for (const side of [-1, 1])
        this.part(this.team, this.ball, coat, x + 0.103 * side, 2.09, z - 0.7, 0.057, 0.136, 0.071);
      this.part(this.team, this.ball, 0x493b34, x, 1.07, z + 0.78, 0.12, 0.47, 0.15);
      this.part(this.team, this.box, 0x3f3830, x, 1.53, z, 0.67, 0.086, 0.22);
      for (const side of [-1, 1])
        for (const end of [-1, 1]) {
          const leg = new Group();
          leg.position.set(x + side * 0.17, 1.04, z + end * 0.47);
          this.team.add(leg);
          this.legs.push(leg);
          this.part(leg, this.cylinder, coat, 0, -0.28, 0, 0.077, 0.61, 0.082);
          this.part(leg, this.cylinder, coat, 0, -0.72, 0.028, 0.052, 0.36, 0.055);
          this.part(leg, this.ball, 0x332d2a, 0, -0.93, 0.018, 0.077, 0.085, 0.095);
        }
      this.part(this.team, this.box, 0x4f3b2a, x + 0.23, 0.98, z + 1.42, 0.036, 0.037, 2.35);
    }
  }
  private buildWheel() {
    this.midway.add(this.wheel);
    this.wheel.position.y = 8.6;
    this.wheel.rotation.y = 0.52;
    for (const side of [-1, 1]) {
      const leg = this.part(
        this.midway,
        this.box,
        0xb84c3c,
        side * 2.25,
        4.25,
        0,
        0.27,
        9.55,
        0.31,
      );
      leg.rotation.z = side * 0.48;
    }
    this.part(this.wheel, this.rim, 0xe2bc68, 0, 0, 0, 7.4, 7.4, 1.1);
    for (let j = 0; j < 12; j++) {
      const a = (j * Math.PI) / 6;
      this.part(
        this.wheel,
        this.box,
        0xe4c99c,
        3.7 * Math.cos(a),
        3.7 * Math.sin(a),
        0,
        7.4,
        0.1,
        0.12,
      ).rotation.z = a;
      const cab = new Group();
      cab.position.set(7.35 * Math.cos(a), 7.35 * Math.sin(a), 0);
      this.wheel.add(cab);
      this.cabins.push(cab);
      this.part(
        cab,
        this.box,
        [0xb94038, 0xc7a73a, 0x467b8e][j % 3]!,
        0,
        -0.62,
        0,
        1.19,
        0.61,
        1.05,
      );
      this.part(cab, this.box, 0xe1d2a5, 0, 0.05, 0, 1.26, 0.09, 1.12);
    }
  }
  private place(g: Group, d: number, lane: number) {
    const p = this.course.place(d, lane, this.point);
    g.position.set(p.x, p.y, p.z);
    g.rotation.y = p.heading;
  }
  update(metres: number, time: number) {
    this.float.visible = Math.abs(metres - 2243) < 190;
    this.team.visible = Math.abs(metres - 4558) < 210;
    this.midway.visible = Math.abs(metres - 12682) < 265;
    if (this.float.visible) {
      // Let the flatbed advance with the procession. The hat rocks on its pivot.
      const travel = 22 * Math.tanh((metres - 2230) / 130) + 0.57 * Math.sin(time * 0.8);
      this.place(this.float, 2234.6 + travel, -7.85);
      this.float.rotation.order = 'YXZ';
      this.float.rotation.x = this.point.pitch;
      this.hat.rotation.z = 0.11 + 0.197 * Math.sin(time * 1.55);
      for (const axle of this.floatWheels) axle.rotation.x = -travel / 0.54;
    }
    if (this.team.visible) {
      this.place(this.team, 4552 + 4.4 * Math.sin(time * 0.2), -7.9);
      this.legs.forEach((leg, j) => {
        leg.rotation.x =
          0.53 * Math.sin(time * 5.6 + Math.floor(j / 4) * 0.46 + (j % 3) * Math.PI * 0.64);
      });
      for (const axle of this.wagonWheels) axle.rotation.x = -19.7 * Math.sin(time * 0.2);
    }
    this.wheel.rotation.z = time * 0.073;
    for (const cab of this.cabins) cab.rotation.z = -this.wheel.rotation.z;
    this.band.visible = Math.abs(metres - 133) < 135;
    if (this.band.visible) {
      const beat = Math.sin(time * 6.6);
      for (let i = 0; i < this.mallets.length; i++)
        this.mallets[i]!.rotation.z = (i % 2 ? 1 : -1) * (0.17 + (i % 2 ? 1 : -1) * 0.16 * beat);
      for (let i = 0; i < this.boots.length; i++)
        this.boots[i]!.rotation.x = (i % 2 ? 1 : -1) * 0.265 * beat;
    }
    this.poses.bassMallet = this.band.visible ? this.mallets[0]!.rotation.z : null;
    this.poses.hatTip = this.float.visible ? this.hat.rotation.z : null;
    for (const rig of this.assemblies) if (rig.visible) rig.updateMatrixWorld(true);
    for (const { rig, parts, batch } of this.batches) {
      batch.visible = rig.visible;
      if (!rig.visible) continue;
      for (let i = 0; i < parts.length; i++) batch.setMatrixAt(i, parts[i]!.matrixWorld);
      batch.instanceMatrix.needsUpdate = true;
    }
    this.poses.floatAxle = this.float.visible ? this.floatWheels[0]!.rotation.x : null;
    this.poses.horseStride = this.team.visible ? this.legs[0]!.rotation.x : null;
    this.poses.wheelAngle = this.midway.visible ? this.wheel.rotation.z : null;
  }
  frameView(metres: number, camera: Vector3, ahead: CoursePlace) {
    const d = metres;
    for (const [at, to, lane, lift] of views) {
      const gap = Math.abs(at - d);
      if (at === 120 || at === 2230) {
        if (gap >= 72) continue;
        // Turn towards the procession, keeping its bearing relative to the
        // rider. A fixed point can pull the camera backwards as we pass.
        const rider = this.course.place(metres, 0, this.point);
        const p = this.course.place(to + metres - at, lane, this.target);
        const t = 1 - gap / 72;
        roadView(camera, ahead, rider, p.x, p.z, t * t * (3 - 2 * t), 0.59, lift, 7.14);
        return;
      }
      if (gap > 49) continue;
      const r = this.course.place(metres, 0, this.point),
        p = this.course.place(to, lane, this.target);
      const w = Math.min(1, (49 - gap) / 24);
      aimAtLandmark(
        camera,
        ahead,
        r,
        p,
        w,
        lift,
        2.35,
        4.8,
        18.8,
        at === 4540 ? 'alongside' : 'forward',
      );
    }
  }
  get sideLandmark() {
    return this.team.position;
  }
  report() {
    return this.poses;
  }
  dispose() {
    this.root.clear();
    for (const { batch } of this.batches) batch.dispose();
    this.batches.length = 0;
    for (const resource of [
      this.box,
      this.cylinder,
      this.ball,
      this.rim,
      ...this.maps,
      this.paint,
      this.brim,
      this.crown,
      this.ribbon,
      this.bell,
      ...Object.values(this.materials),
    ])
      resource.dispose();
  }
}
