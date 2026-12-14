import { aimAtLandmark } from './road-view';
import {
  BoxGeometry,
  CylinderGeometry,
  Color,
  DoubleSide,
  Group,
  InstancedMesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MeshStandardMaterial,
  Object3D,
  RepeatWrapping,
  Sprite,
  SpriteMaterial,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
  type Texture,
} from 'three/webgpu';
import { color, mix, positionWorld, sin, smoothstep, texture, uv, vec4 } from 'three/tsl';
import type { Course, CoursePlace } from './course';

const scratch = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const views = [
  [120, 136, 0, 2.36],
  [2180, 2198, -5.99, 9.64],
  [4290, 4306, 17.4, 12.2],
  [6580, 6581.32, -5.56, 1.16],
  [8710, 8727, 2.3, 3.8],
  [11790, 11813, -4.6, 4.6],
] as const;
export class LiffeyParade {
  readonly root = new Group();
  readonly materials = {
    DublinShops: new MeshBasicMaterial({ side: DoubleSide }),
    PostOffice: new MeshBasicNodeMaterial({ side: DoubleSide }),
    ConnellBronze: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.48 }),
    LiffeySpectators: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.48 }),
    DublinWetRoad: new MeshBasicNodeMaterial({ side: DoubleSide }),
  };
  private readonly geometry = new SphereGeometry(1, 8, 6);
  private readonly board = new BoxGeometry();
  private readonly paint = new MeshStandardMaterial({ roughness: 0.81 });
  private readonly cloth = new MeshBasicMaterial();
  private readonly bodies = new InstancedMesh(this.geometry, this.paint, 820);
  private readonly props = new InstancedMesh(this.board, this.cloth, 612);
  private readonly puppetFace = new SpriteMaterial({ transparent: true, alphaTest: 0.33 });
  private readonly figure = new Sprite(this.puppetFace);
  private readonly shell = new CylinderGeometry(1, 1, 1, 18);
  private readonly drums = new InstancedMesh(this.shell, this.cloth, 24);
  private rings = 0;
  private readonly actor = new Object3D();
  private readonly part = new Object3D();
  private readonly tint = new Color();
  private readonly axis = new Vector3(0, 1, 0);
  private readonly line = new Vector3();
  private readonly point = scratch();
  private readonly target = scratch();
  private curves = 0;
  private blocks = 0;
  private readonly poses = {
    drumStroke: null as number | null,
    puppetNod: null as number | null,
    flagWave: null as number | null,
  };
  static async load(course: Course) {
    const loader = new TextureLoader();
    const result = await Promise.allSettled(
      [
        'dublin-shops',
        'dublin-spectators',
        'galibier-tarmac',
        'dublin-portico',
        'dublin-bronze',
        'dublin-puppet',
      ].map((n) => loader.loadAsync('courses/' + n + '.webp')),
    );
    const maps = result.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : [])),
      error = result.find((r) => r.status === 'rejected');
    if (error) {
      for (const m of maps) m.dispose();
      throw error.reason;
    }
    return new LiffeyParade(course, maps);
  }
  private constructor(
    private readonly course: Course,
    private readonly maps: Texture[],
  ) {
    for (const m of maps) {
      m.colorSpace = SRGBColorSpace;
      m.flipY = false;
    }
    const [shops, spectators, road] = maps as [Texture, Texture, Texture];
    road.wrapS = road.wrapT = RepeatWrapping;
    // The portico occupies the unit square. Higher U values carry parade
    // inks and the changing bands of sky reflected in the Spire. Strong
    // linear primaries preserve the saturated textiles after tone mapping.
    let ink = texture(maps[3]!).rgb;
    const swatches = [
      new Color(-0.07, 0.58, 0.063),
      new Color(1.27, 1.3, 1.25),
      new Color(1.34, 0.137, -0.042),
      new Color(0x142537),
      new Color(0xffbd20),
      new Color(0x96dc71),
      new Color(0xb4cbd5),
      new Color(2.12, 2.28, 2.52),
      new Color(0x58656e),
      new Color(0xb6997b),
      new Color(1.12, 0.01, 0.02),
      new Color(0x126bc9),
      new Color(1.21, 0.79, 0.43),
      new Color(1.44, 0.99, 0.61),
    ];
    for (const [i, tint] of swatches.entries()) {
      ink = mix(ink, color(tint), smoothstep(1.25 + i, 1.75 + i, uv().x));
    }
    this.materials.PostOffice.fragmentNode = vec4(ink, 1);
    this.materials.ConnellBronze.map = maps[4]!;
    this.puppetFace.map = maps[5]!;
    this.puppetFace.map.flipY = true;
    this.figure.scale.set(2.72, 4.34, 1);
    this.figure.center.set(0.5, 0);
    this.root.add(this.figure);
    this.materials.DublinShops.map = shops;
    this.materials.LiffeySpectators.map = spectators;
    const grain = texture(road, positionWorld.xz.mul(0.21)).rgb;
    const sheen = smoothstep(
      0.4,
      0.94,
      sin(positionWorld.z.mul(0.53).add(sin(positionWorld.x.mul(0.075))))
        .mul(0.65)
        .add(sin(positionWorld.x.mul(0.28)).mul(0.32)),
    );
    this.materials.DublinWetRoad.colorNode = mix(
      grain.mul(color(0xaab0b8)),
      color(0x8ba5b5),
      sheen.mul(0.34),
    );
    this.bodies.frustumCulled = this.props.frustumCulled = this.drums.frustumCulled = false;
    this.root.add(this.bodies, this.props, this.drums);
    this.actor.add(this.part);
    this.update(0, 0);
  }
  private locate(d: number, lane: number, yaw: number, base = 0.06) {
    const p = this.course.place(d, lane, this.point);
    this.actor.position.set(p.x, p.y + base, p.z);
    this.actor.rotation.set(0, p.heading + yaw, 0);
    this.actor.updateMatrixWorld();
  }
  private write(c: number, box = false) {
    this.part.updateWorldMatrix(false, false);
    const batch = box ? this.props : this.bodies,
      i = box ? this.blocks++ : this.curves++;
    batch.setMatrixAt(i, this.part.matrixWorld);
    batch.setColorAt(i, this.tint.setHex(c));
  }
  private shape(
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    l: number,
    c: number,
    box = false,
  ) {
    this.part.position.set(x, y, z);
    this.part.quaternion.identity();
    this.part.scale.set(w, h, l);
    this.write(c, box);
  }
  private beam(
    x: number,
    y: number,
    z: number,
    a: number,
    b: number,
    d: number,
    r: number,
    c: number,
  ) {
    this.line.set(a - x, b - y, d - z);
    const length = this.line.length();
    this.part.position.set((x + a) / 2, (y + b) / 2, (z + d) / 2);
    this.part.quaternion.setFromUnitVectors(this.axis, this.line.normalize());
    this.part.scale.set(r, length * 0.51, r);
    this.write(c);
  }
  private flag(x: number, y: number, angle: number) {
    const tip = x + 0.32 * Math.sin(angle);
    this.beam(x, y, 0, tip, y + 1.07, 0.04, 0.024, 0x79664f);
    for (const [i, c] of [0x01c34c, 0xfffdf9, 0xff6a13].entries()) {
      this.shape(
        tip + 0.147 + i * 0.285,
        y + 0.87 + 0.03 * Math.sin(angle + i * 0.46),
        0.04 + 0.084 * Math.sin(angle + i * 0.81),
        0.293,
        0.43,
        0.038,
        c,
        true,
      );
    }
  }
  private spectator(d: number, lane: number, i: number, t: number) {
    this.locate(d, lane, lane < 0 ? 1.57 : -1.57);
    const coat = [0x337554, 0x273c42, 0x527044, 0x789244][i % 4]!,
      skin = [0xe0b39a, 0xb58670, 0x99684c][i % 3]!;
    this.shape(-0.12, 0.42, 0, 0.092, 0.43, 0.11, 0x344650);
    this.shape(0.12, 0.42, 0, 0.093, 0.43, 0.11, 0x344650);
    this.shape(0, 1.08, 0, 0.26, 0.38, 0.18, coat);
    this.shape(0, 1.59, 0, 0.145, 0.19, 0.145, skin);
    this.shape(0, 1.75, 0, 0.22, 0.055, 0.19, 0x00ac44);
    this.shape(0, 1.84, 0, 0.15, 0.16, 0.145, 0x13ab41);
    this.shape(0, 1.82, 0, 0.169, 0.042, 0.161, 0x263328);
    this.shape(0, 1.82, 0.152, 0.072, 0.047, 0.022, 0xffc733, true);
    const wave = Math.sin(t * 2.5 + i);
    this.beam(0.16, 1.37, 0, 0.37, 1.46, 0.08, 0.088, coat);
    this.beam(0.37, 1.46, 0.08, 0.42 + 0.12 * wave, 1.73, 0, 0.064, skin);
    this.flag(0.42 + 0.12 * wave, 1.63, wave);
    if (i === 0) this.poses.flagWave = wave;
  }
  private drumRing(
    x: number,
    y: number,
    z: number,
    radius: number,
    length: number,
    bass: boolean,
    tint: number,
  ) {
    this.part.position.set(x, y, z);
    this.part.rotation.set(0, 0, bass ? Math.PI / 2 : 0);
    this.part.scale.set(radius, length, radius);
    this.part.updateWorldMatrix(false, false);
    this.drums.setMatrixAt(this.rings, this.part.matrixWorld);
    this.drums.setColorAt(
      this.rings++,
      tint === 0xff1231 ? this.tint.setRGB(0.63, -0.044, -0.02) : this.tint.setHex(tint),
    );
  }

  private musician(i: number, t: number) {
    // The parade passes on the left, facing the ride. Stagger the ranks
    // to leave the red instruments and the piper's drones in profile.
    const row = Math.floor(i / 3);
    const col = i % 3;
    const beat = t * 3.1 + row * 0.74 + col * 0.22;
    const conductor = i === 0;
    const drum = (col === 0 && row % 2 === 1) || (col === 0 && row === 2);
    this.locate(
      6577.1 + 3.17 * row + col * 0.78 - 0.83 * Math.sin(t * 0.21),
      -4.94 - col * 1.22,
      Math.PI + 1.21 - row * 0.076,
      0.183,
    );
    const navy = 0x172643;
    const skin = [0xdaa589, 0x9d6342, 0xf6c79d, 0xbd8268][(col + row) % 4]!;
    const silver = 0xf5eee1;
    const red = 0xff1231;
    const black = 0x0b1020;

    // A planted heel alternates with a lifted toe on the march.
    this.shape(0, 0.01, 0, 0.39, 0.014, 0.46, 0x34363d);
    for (const side of [-1, 1]) {
      const foot = Math.sin(beat) * side * 0.264;
      const lift = 0.128 * Math.max(0, Math.cos(beat) * side);
      const x = side * 0.13;
      this.beam(x, 0.746, 0, x, 0.476, foot * 0.67 - 0.068, 0.093, skin);
      this.beam(x, 0.52, foot * 0.67 - 0.068, x, 0.16 + lift, foot, 0.096, navy);
      this.beam(x, 0.389 + lift * 0.45, foot * 0.74 - 0.04, x, 0.103 + lift, foot, 0.093, silver);
      this.shape(x, 0.083 + lift, foot - 0.047, 0.1, 0.078, 0.18, black);
      this.shape(
        x + side * 0.087,
        0.426 + lift * 0.27,
        foot * 0.74 - 0.032,
        0.036,
        0.061,
        0.026,
        red,
        true,
      );
    }
    // Box pleats turn the checks around both sides of the kilt.
    this.shape(0, 0.831, 0, 0.54, 0.464, 0.419, 0x045494, true);
    for (const side of [-1, 1]) {
      for (let j = -1; j <= 1; j++) {
        this.shape(j * 0.178, 0.831, 0.214 * side, 0.021, 0.457, 0.019, 0x90e6ff, true);
        this.shape(0.275 * side, 0.831, j * 0.14, 0.016, 0.457, 0.02, 0x79c9fa, true);
        this.shape(0, 0.831 + j * 0.17, 0.217 * side, 0.541, 0.022, 0.018, 0x98dbf7, true);
        this.shape(0.277 * side, 0.831 + j * 0.17, 0, 0.017, 0.022, 0.43, 0x78cdf5, true);
      }
    }
    this.shape(0, 1.297, 0, 0.288, 0.378, 0.2, navy);
    this.shape(0, 1.081, 0, 0.282, 0.067, 0.213, black);
    for (let j = 0; j < 4; j++) this.shape(0, 1.21 + 0.093 * j, -0.197, 0.02, 0.024, 0.024, silver);
    this.shape(0, 1.704, 0, 0.153, 0.193, 0.149, skin);
    this.shape(0, 1.71, -0.147, 0.047, 0.047, 0.042, skin);
    for (const side of [-1, 1]) this.shape(side * 0.062, 1.745, -0.133, 0.017, 0.016, 0.013, black);
    this.shape(0, 1.86, 0, 0.178, 0.109, 0.169, navy);
    this.shape(0, 1.959, 0, 0.043, 0.049, 0.044, red);
    this.shape(0.091, 1.87, -0.144, 0.032, 0.032, 0.024, silver);

    if (drum) {
      const bass = row === 2;
      const radius = bass ? 0.361 : 0.275;
      const centre = bass ? 1.239 : 1.067;
      const z = bass ? -0.52 : -0.418;
      // The bass hangs vertically, while snares face upwards at the waist.
      this.drumRing(0, centre, z, radius, 0.361, bass, red);
      for (const side of [-1, 1]) {
        this.drumRing(
          bass ? 0.18 * side : 0,
          centre + (bass ? 0 : 0.18 * side),
          z,
          radius + 0.025,
          0.044,
          bass,
          silver,
        );
        this.drumRing(
          bass ? 0.204 * side : 0,
          centre + (bass ? 0 : 0.204 * side),
          z,
          radius - 0.026,
          0.01,
          bass,
          0xfff1ce,
        );
        for (let j = -1; j <= 1; j++) {
          const edge = radius * Math.cos(j * 0.78);
          const u = radius * Math.sin(j * 0.78);
          if (bass) this.shape(0, centre + u, z + edge * side, 0.318, 0.021, 0.019, 0xffc058, true);
          else this.shape(u, centre, z + edge * side, 0.018, 0.318, 0.015, 0xffc058, true);
        }
        const rise = 0.11 + 0.11 * Math.sin(beat * 2 + (side * Math.PI) / 2);
        const hand = centre + (bass ? 0.011 : 0.287 + rise * 0.23);
        const reach = bass ? 0.372 + rise * 0.25 : 0.283;
        this.beam(side * 0.204, 1.435, 0, side * 0.351, 1.254, -0.104, 0.091, navy);
        this.beam(side * 0.351, 1.254, -0.104, side * reach, hand, -0.352, 0.064, navy);
        this.shape(side * reach, hand, -0.352, 0.062, 0.076, 0.064, skin);
        const endX = side * (bass ? 0.251 + rise : 0.042);
        const endY = centre + (bass ? 0 : 0.218 + rise);
        this.beam(side * reach, hand, -0.352, endX, endY, z - 0.083, 0.023, 0xffd38a);
        if (bass) this.shape(endX, endY, z - 0.083, 0.054, 0.054, 0.054, silver);
        if (i === 3 && side === 1) this.poses.drumStroke = rise;
      }
      return;
    }
    this.shape(0, 0.944, -0.25, 0.149, 0.162, 0.049, 0xd7c399);
    this.shape(0, 1.039, -0.269, 0.144, 0.043, 0.05, silver);
    if (conductor) {
      this.shape(0, 2.037, 0.017, 0.246, 0.312, 0.239, black);
      this.shape(0.157, 2.119, -0.16, 0.063, 0.164, 0.049, red);
      this.beam(-0.215, 1.527, -0.189, 0.235, 1.064, -0.189, 0.122, red);
      const lift = 0.114 * Math.sin(beat);
      this.beam(-0.18, 1.476, 0, -0.357, 1.106, -0.093, 0.096, navy);
      this.beam(-0.357, 1.106, -0.093, -0.327, 0.942 + lift, -0.307, 0.076, navy);
      this.shape(-0.327, 0.942 + lift, -0.307, 0.079, 0.096, 0.078, silver);
      this.beam(0.207, 1.47, 0, 0.365, 1.189, -0.064, 0.092, navy);
      this.beam(0.365, 1.189, -0.064, 0.33, 1.297 + lift, -0.298, 0.084, navy);
      this.shape(0.33, 1.297 + lift, -0.298, 0.082, 0.1, 0.074, silver);
      this.beam(0.289, 0.278 + lift, -0.351, 0.341, 1.83 + lift, -0.289, 0.038, 0xe8aa5b);
      this.shape(0.341, 1.83 + lift, -0.289, 0.071, 0.086, 0.07, silver);
      return;
    }

    this.shape(-0.236, 1.237, -0.157, 0.188, 0.206, 0.243, 0x2b3548);
    this.beam(-0.19, 1.265, -0.227, -0.036, 1.624, -0.15, 0.031, black);
    this.beam(-0.057, 1.374, -0.294, 0.091, 0.955, -0.485, 0.036, black);
    for (const side of [-1, 1]) {
      const hand = 1.223 - side * 0.065;
      this.beam(side * 0.165, 1.43, 0, side * 0.351, 1.239, -0.11, 0.079, navy);
      this.beam(side * 0.351, 1.239, -0.11, side * 0.05, hand, -0.362, 0.072, navy);
      this.shape(side * 0.05, hand, -0.364, 0.055, 0.067, 0.04, skin);
    }
    for (let j = 0; j < 3; j++) {
      const x = -0.23 - j * 0.151;
      const z = 0.25 - j * 0.128;
      const top = 2.276 - j * 0.126;
      this.beam(-0.23, 1.321, -0.069, x, top, z, 0.036, black);
      this.shape(x, top, z, 0.051, 0.033, 0.051, silver);
      this.shape(
        -0.23 + (x + 0.23) * 0.74,
        1.321 + (top - 1.321) * 0.74,
        -0.069 + (z + 0.069) * 0.74,
        0.042,
        0.028,
        0.042,
        silver,
      );
      if (j) this.beam(x, top - 0.095, z, x + 0.151, top + 0.031, z + 0.128, 0.02, red);
    }
  }
  private puppet(t: number) {
    const nod = 0.16 * Math.sin(t * 1.71);
    this.poses.puppetNod = nod;
    this.locate(8727 + 2.3 * Math.sin(t * 0.14), 2.3, 0);
    this.shape(0, 0.56, 0, 2.2, 0.68, 3.8, 0x38765d, true);
    for (const side of [-1, 1])
      for (const z of [-1.04, 1.11]) this.shape(side * 1.04, 0.39, z, 0.175, 0.36, 0.36, 0x383b3b);
    this.figure.position.copy(this.actor.position);
    this.figure.position.y += 0.94 + nod * 0.18;
    this.puppetFace.rotation = nod * 0.24;
    for (const side of [-1, 1]) {
      this.shape(side * 1.12, 0.66, 0, 0.05, 0.29, 3.6, 0xd0a35c, true);
      for (let i = 0; i < 6; i++)
        this.shape(
          side * 1.15,
          0.66,
          -1.43 + 0.56 * i,
          0.055,
          0.16,
          0.27,
          i % 2 ? 0x4b9591 : 0xf0db94,
          true,
        );
    }
  }
  update(metres: number, t: number) {
    this.curves = this.blocks = this.rings = 0;
    this.poses.flagWave = this.poses.puppetNod = this.poses.drumStroke = null;
    const at = views.find((v) => Math.abs(metres - v[0]) < 165);
    if (at) {
      for (let i = 0; i < 12; i++)
        this.spectator(at[0] + 11 + Math.floor(i / 2) * 2.15, i % 2 === 0 ? -8.8 : 8.8, i, t);
    }
    if (Math.abs(metres - 6580) < 165) for (let i = 0; i < 12; i++) this.musician(i, t);
    this.figure.visible = Math.abs(metres - 8710) < 165;
    if (this.figure.visible) this.puppet(t);
    this.props.count = this.blocks;
    this.bodies.count = this.curves;
    this.drums.count = this.rings;
    for (const batch of [this.props, this.bodies, this.drums]) {
      batch.visible = batch.count > 0;
      batch.instanceMatrix.needsUpdate = true;
      if (batch.instanceColor) batch.instanceColor.needsUpdate = true;
    }
  }
  frameView(metres: number, camera: Vector3, ahead: CoursePlace) {
    for (const [at, to, lane, lift] of views) {
      const gap = Math.abs(at - metres);
      if (gap >= 68) continue;
      const rider = this.course.place(metres, 0, this.point);
      // Move the aim point at the same pace as the bike. A fixed target
      // would swing behind the rider on the way out of a close pass.
      const target = this.course.place(to + metres - at, lane, this.target);
      const t = 1 - gap / 68;
      aimAtLandmark(camera, ahead, rider, target, t * t * (3 - 2 * t), lift, 2.61, 5.2, 19.2);
      return;
    }
  }
  report() {
    return this.poses;
  }
  dispose() {
    this.root.clear();
    this.bodies.dispose();
    this.props.dispose();
    this.drums.dispose();
    for (const resource of [
      this.puppetFace,
      this.geometry,
      this.board,
      this.shell,
      this.paint,
      this.cloth,
      ...this.maps,
      ...Object.values(this.materials),
    ])
      resource.dispose();
  }
}
