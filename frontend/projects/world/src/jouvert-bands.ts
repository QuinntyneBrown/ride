import { roadView } from './road-view';
import { texture, positionWorld, uniform, uv, vec2 } from 'three/tsl';
import type { Vector3 } from 'three/webgpu';
import {
  BoxGeometry,
  Color,
  ConeGeometry,
  CylinderGeometry,
  DoubleSide,
  Group,
  InstancedMesh,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MeshLambertMaterial,
  MirroredRepeatWrapping,
  Object3D,
  PlaneGeometry,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  TorusGeometry,
  type BufferGeometry,
  type Material,
  type Texture,
} from 'three/webgpu';
import type { Course, CoursePlace } from './course';
import { canvasTexture } from './world-kit';

const COUNT = 60;
const COATS = [0x9c4635, 0x683229, 0xbd6840, 0xb45c36, 0x824037, 0xcc784c, 0x70302d];
const SHIRTS = [0xff902a, 0xb863fa, 0xffe67c, 0x00d8b5, 0xffedd3, 0xff3250];
const pose = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
interface Batch {
  mesh: InstancedMesh;
  used: number;
}

export class JouvertBands {
  readonly group = new Group();
  readonly road = new MeshBasicNodeMaterial({ side: DoubleSide });
  readonly horizon: Mesh<SphereGeometry, MeshBasicNodeMaterial>;
  private readonly morning = uniform(0.46);
  private readonly scratch = pose();
  private readonly rider = pose();
  private readonly target = pose();
  private readonly joint = new Object3D();
  private readonly colour = new Color();
  private readonly coat = new MeshLambertMaterial({ emissive: 0x1b0d14 });
  private readonly rods = this.batch(new CylinderGeometry(0.83, 1, 1, 7), 820);
  private readonly boxes = this.batch(new BoxGeometry(), 624);
  private readonly bodies = this.batch(new SphereGeometry(1, 8, 6), COUNT * 20 + 780);
  private readonly rings = this.batch(new TorusGeometry(1, 0.15, 5, 15), 390);
  private readonly horns = this.batch(new ConeGeometry(1, 1, 7), 120);
  private readonly pans = this.batch(new CylinderGeometry(0.94, 0.76, 1, 15), 28);
  private readonly mist = new MeshBasicMaterial({
    transparent: true,
    depthWrite: false,
    side: DoubleSide,
  });
  private readonly puffs = this.batch(new PlaneGeometry(), 20, this.mist);
  private readonly batches = [
    this.boxes,
    this.rods,
    this.bodies,
    this.rings,
    this.horns,
    this.pans,
    this.puffs,
  ];
  private readonly dirt = canvasTexture(512, 512, (g) => {
    let seed = 2145;
    const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
    g.fillStyle = '#433b41';
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 15000; i++) {
      g.fillStyle = i % 2 ? 'rgba(24,23,29,.28)' : 'rgba(191,161,137,.23)';
      g.fillRect(rand() * 512, rand() * 512, rand() * 2.4 + 0.5, rand() * 1.8 + 0.5);
    }
    for (let i = 0; i < 38; i++) {
      const x = rand() * 512,
        y = rand() * 512,
        scale = 1 + rand() * 9;
      g.fillStyle = ['#745457', '#5d6964', '#705977', '#7d6e54', '#51453e'][i % 5]!;
      for (let j = 0; j < 23; j++) {
        const a = rand() * Math.PI * 2,
          r = rand() * scale * 1.8;
        g.beginPath();
        g.ellipse(
          x + r * Math.cos(a),
          y + r * Math.sin(a),
          rand() * scale * 0.5 + 0.35,
          rand() * scale * 0.3 + 0.24,
          a,
          0,
          Math.PI * 2,
        );
        g.fill();
      }
    }
  });
  private readonly dust = canvasTexture(96, 96, (g) => {
    const fade = g.createRadialGradient(48, 48, 2, 48, 48, 46);
    fade.addColorStop(0, 'rgba(255,255,255,.58)');
    fade.addColorStop(0.37, 'rgba(255,255,255,.34)');
    fade.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = fade;
    g.fillRect(0, 0, 96, 96);
  });
  private readonly details: Record<string, number | null> = {};
  report() {
    return this.details;
  }
  speakerTruck = 0;
  chainSwing = 0;
  panMallet = 0;
  crowdClearance = 0;
  static async load(course: Course) {
    const hills = await new TextureLoader().loadAsync('courses/jouvert-hills.webp');
    return new JouvertBands(course, hills);
  }
  private constructor(
    private readonly course: Course,
    private readonly hills: Texture,
  ) {
    hills.colorSpace = SRGBColorSpace;
    hills.wrapS = MirroredRepeatWrapping;
    const sky = new MeshBasicNodeMaterial({
      side: DoubleSide,
      depthWrite: false,
      fog: false,
    });
    sky.colorNode = texture(
      hills,
      vec2(uv().x.mul(5), uv().y.sub(0.5).mul(5.5).add(0.26).clamp(0.01, 0.99)),
    ).rgb.mul(this.morning);
    this.horizon = new Mesh(new SphereGeometry(9600, 80, 30), sky);
    const mid = course.place(course.length / 2);
    this.horizon.position.set(mid.x, mid.y, mid.z);
    this.horizon.renderOrder = -0.5;
    this.dirt.wrapS = this.dirt.wrapT = MirroredRepeatWrapping;
    this.road.colorNode = texture(this.dirt, positionWorld.xz.mul(0.135)).rgb.mul(
      this.morning.mul(0.8).add(0.48),
    );
    this.mist.map = this.dust;
    for (const b of this.batches) {
      b.mesh.frustumCulled = false;
      b.mesh.setColorAt(0, this.colour);
      this.group.add(b.mesh);
    }
  }
  private batch(geometry: BufferGeometry, capacity: number, material: Material = this.coat): Batch {
    return { mesh: new InstancedMesh(geometry, material, capacity), used: 0 };
  }
  private shape(
    batch: Batch,
    p: CoursePlace,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    c: number,
    roll = 0,
    yaw = 0,
    pitch = 0,
  ) {
    const a = p.heading + Math.PI / 2,
      cs = Math.cos(a),
      sn = Math.sin(a);
    this.joint.position.set(p.x + x * cs + z * sn, p.y + y, p.z - x * sn + z * cs);
    this.joint.rotation.set(pitch, a + yaw, roll, 'YXZ');
    this.joint.scale.set(w, h, d);
    this.joint.updateMatrix();
    batch.mesh.setMatrixAt(batch.used, this.joint.matrix);
    batch.mesh.setColorAt(batch.used++, this.colour.setHex(c));
  }
  /** Span a limb or brace from joint to joint in the actor's own coordinates. */
  private link(
    p: CoursePlace,
    x: number,
    y: number,
    z: number,
    u: number,
    v: number,
    w: number,
    r: number,
    c: number,
  ) {
    const dx = u - x,
      dy = v - y,
      dz = w - z;
    this.shape(
      this.rods,
      p,
      (x + u) * 0.5,
      (y + v) * 0.5,
      (z + w) * 0.5,
      r,
      Math.hypot(dx, dy, dz),
      r,
      c,
      -Math.atan2(dx, Math.hypot(dy, dz)),
      0,
      Math.atan2(dz, dy),
    );
  }
  private face(
    p: CoursePlace,
    x: number,
    y: number,
    z: number,
    skin: number,
    band: number,
    id: number,
    devil: boolean,
  ) {
    const hair = devil ? 0x111c45 : [0x2b1e28, 0x281620, 0x512734][id % 3]!;
    this.shape(this.bodies, p, x, y, z, 0.124, 0.155, 0.121, skin);
    this.shape(this.bodies, p, x, y + 0.08, z - 0.023, 0.14, 0.119, 0.144, hair);
    this.shape(this.bodies, p, x, y + 0.09, z, 0.144, 0.041, 0.149, band);
    if (!devil && id % 3 !== 0) {
      for (let i = -1; i <= 1; i++)
        this.shape(
          this.bodies,
          p,
          x + i * 0.077,
          y + 0.164 - Math.abs(i) * 0.045,
          z - 0.048,
          0.088,
          0.09,
          0.105,
          hair,
        );
      if (id % 3 === 2) this.shape(this.bodies, p, x, y + 0.24, z - 0.04, 0.105, 0.114, 0.11, hair);
    }
    for (const s of [-1, 1]) {
      const ear = x + s * 0.121;
      this.shape(this.bodies, p, ear, y - 0.005, z, 0.023, 0.043, 0.024, skin);
      this.shape(this.bodies, p, ear, y - 0.041, z + 0.007, 0.014, 0.018, 0.014, 0xffce73);
      if (!devil && id % 4 === 0) {
        this.shape(
          this.bodies,
          p,
          x + s * 0.053,
          y + 0.025,
          z + 0.109,
          0.054,
          0.041,
          0.02,
          0x140f28,
        );
        this.shape(
          this.bodies,
          p,
          x + s * 0.045,
          y + 0.038,
          z + 0.129,
          0.03,
          0.005,
          0.005,
          0x74dcff,
          -0.37,
        );
      } else {
        this.shape(
          this.bodies,
          p,
          x + s * 0.049,
          y + 0.024,
          z + 0.11,
          0.029,
          0.015,
          0.011,
          devil ? 0xffdf71 : 0xffffdf,
        );
        this.shape(
          this.bodies,
          p,
          x + s * 0.043,
          y + 0.023,
          z + 0.119,
          0.011,
          0.014,
          0.009,
          0x161325,
        );
      }
      this.shape(
        this.bodies,
        p,
        x + s * 0.053,
        y + 0.054,
        z + 0.105,
        0.043,
        0.008,
        0.012,
        hair,
        s * (devil ? 0.38 : 0.08),
      );
      this.shape(
        this.bodies,
        p,
        x + s * 0.072,
        y - 0.016,
        z + 0.094,
        0.036,
        0.014,
        0.012,
        band,
        s * 0.43,
      );
      if (devil) {
        this.link(
          p,
          x + s * 0.09,
          y + 0.13,
          z,
          x + s * 0.186,
          y + 0.268,
          z - 0.069,
          0.049,
          0xf59644,
        );
        this.shape(
          this.horns,
          p,
          x + s * 0.165,
          y + 0.35,
          z - 0.055,
          0.047,
          0.223,
          0.048,
          0xffe5a7,
          s * 0.2,
          0,
          0.23,
        );
      }
    }
    this.shape(this.bodies, p, x, y - 0.01, z + 0.118, 0.022, 0.033, 0.035, skin);
    this.shape(this.bodies, p, x, y - 0.068, z + 0.103, 0.052, 0.027, 0.013, 0x591930);
    this.shape(this.bodies, p, x, y - 0.062, z + 0.114, 0.04, 0.011, 0.009, 0xffefe1);
  }
  private revellers(metres: number, time: number) {
    const st =
      this.course.file.stages.find((s) => metres < s.to) ?? this.course.file.stages.at(-1)!;
    const open =
      st.level >= 24 ? Math.max(0, Math.min(1, (metres - st.from) / 16, (st.to - metres) / 16)) : 0;
    this.crowdClearance = Infinity;
    this.details['biscuitStick'] = null;
    let firstChain = true;
    const first = Math.floor((metres - 10) / 2.6);
    for (let i = 0; i < COUNT; i++) {
      const id = first + i,
        k = Math.abs(id),
        side = id % 2 ? 1 : -1;
      const d = id * 2.6;
      const phase = time * (2.9 + (k % 5) * 0.14) + id * 0.83,
        wave = Math.sin(phase);
      const drum = id === 551,
        devil = d > 1280 && d < 1570 && id % 3 !== 0 && !drum;
      const lane = side * (2.04 + open * 1.02 + (k % 5) * 0.34 + 0.063 * wave);
      if (d >= metres && d < metres + 40)
        this.crowdClearance = Math.min(this.crowdClearance, Math.abs(lane));
      const p = this.course.place(d, lane, this.scratch);
      p.heading += (side > 0 ? Math.PI + 0.72 : -0.72) + 0.19 * wave;
      const skin = devil ? 0x2372e5 : COATS[k % COATS.length]!;
      const cloth = devil ? 0x1447c1 : SHIRTS[k % SHIRTS.length]!;
      const band = devil ? 0xff8524 : [0xffcf23, 0x38f4d8, 0xef347a, 0xfc7748, 0xa77aff][k % 5]!;
      const pants = devil ? 0x101537 : 0x2d2541;
      const close = d - metres < 34;
      const lean = (devil ? 0.095 : 0.052) * wave;
      const hip = 0.823 + 0.036 * Math.cos(2 * phase) - (devil ? 0.073 : 0);
      const chest = hip + 0.426,
        head = chest + 0.323,
        front = devil ? 0.108 : 0.038;
      this.shape(this.bodies, p, 0, hip, 0, 0.187, 0.157, 0.137, pants);
      this.shape(
        this.bodies,
        p,
        lean * 0.5,
        hip + 0.23,
        front * 0.5,
        0.186,
        0.296,
        0.132,
        cloth,
        -lean,
      );
      this.shape(this.bodies, p, lean, chest, front, 0.222, 0.167, 0.153, cloth);
      this.shape(this.bodies, p, lean, head - 0.161, front, 0.079, 0.103, 0.078, skin);
      if (close) {
        this.face(p, lean, head, front + 0.025, skin, band, k, devil);
        this.shape(this.bodies, p, 0, hip + 0.077, 0, 0.192, 0.036, 0.144, band, 0.062 * wave);
        for (let j = 0; j < 4; j++) {
          this.shape(
            this.bodies,
            p,
            lean + 0.045 * (j - 2),
            chest - 0.085 + 0.075 * Math.sin(j + k),
            front + 0.132,
            0.038,
            0.069,
            0.021,
            j % 3 ? band : 0xfff2be,
            0.76 + j * 0.17,
          );
        }
        this.shape(this.bodies, p, 0, 0.017, 0, 0.384, 0.011, 0.267, 0x302534);
      } else this.shape(this.bodies, p, lean, head, front, 0.131, 0.173, 0.133, skin);
      for (const s of [-1, 1]) {
        const step = Math.max(0, s * wave),
          foot = s * (devil ? 0.249 : 0.186),
          knee = s * 0.175 + 0.043 * wave;
        const kneeZ = 0.088 + 0.097 * step + (devil ? 0.077 : 0);
        const heelY = 0.111 + 0.084 * step,
          heelZ = 0.094 * s + 0.061 * step;
        this.link(p, s * 0.093, hip, 0, knee, 0.47, kneeZ, 0.105, pants);
        this.link(p, knee, 0.47, kneeZ, foot, heelY, heelZ, 0.064, skin);
        this.shape(this.bodies, p, knee, 0.47, kneeZ, 0.097, 0.1, 0.092, pants);
        this.shape(
          this.bodies,
          p,
          foot,
          heelY - 0.032,
          heelZ + 0.053,
          0.082,
          0.075,
          0.15,
          0x201d36,
          0,
          0,
          0.22 * step,
        );
        if (close)
          this.shape(this.bodies, p, foot, heelY - 0.053, heelZ + 0.061, 0.087, 0.028, 0.157, band);
        const up = drum
          ? 0.16 + Math.cos(time * 8.1 + s) * 0.13
          : devil
            ? 0.079 * wave
            : 0.15 + 0.36 * Math.sin(phase + s * 0.82);
        const sx = lean + s * 0.183,
          ex = lean + s * (drum ? 0.286 : 0.341);
        const ey = chest - 0.18 + up * 0.5;
        const hx = lean + s * (drum ? 0.137 : 0.444),
          hy = chest + (drum ? up - 0.093 : up),
          hz = front + (drum ? 0.354 : 0.232);
        this.link(p, sx, chest, front, ex, ey, front + 0.119, 0.082, cloth);
        this.shape(this.bodies, p, ex, ey, front + 0.119, 0.076, 0.079, 0.074, skin);
        this.link(p, ex, ey, front + 0.119, hx, hy, hz, 0.061, skin);
        this.shape(this.bodies, p, hx, hy, hz, 0.071, 0.082, 0.066, skin);
        if (drum) {
          const strike = chest - 0.11 + 0.15 * (1 + Math.cos(time * 8.1 + s));
          this.link(p, hx, hy, hz - 0.062, hx * 0.78, strike, hz + 0.147, 0.016, 0xffdda0);
          this.shape(this.bodies, p, hx * 0.78, strike, hz + 0.147, 0.031, 0.03, 0.03, band);
          if (s > 0) this.details['biscuitStick'] = strike;
        } else if (devil && s > 0) {
          const swing = Math.sin(phase + 0.43);
          for (let j = 0; j < 8; j++) {
            this.shape(
              this.rings,
              p,
              hx + 0.037 * j * swing,
              hy - 0.05 - 0.104 * j,
              hz,
              0.047,
              0.068,
              0.051,
              0xcad7ee,
              0.34 * swing,
              (j % 2) * 1.15,
            );
          }
          if (firstChain) {
            this.chainSwing = swing;
            firstChain = false;
          }
        }
      }
      if (drum) {
        this.shape(this.pans, p, 0, chest - 0.288, 0.496, 0.272, 0.319, 0.272, 0xd94238);
        this.shape(this.pans, p, 0, chest - 0.122, 0.496, 0.273, 0.018, 0.273, 0xffedba);
        for (const h of [-0.423, -0.203, -0.146])
          this.shape(
            this.rings,
            p,
            0,
            chest + h,
            0.496,
            0.24,
            0.24,
            0.112,
            0xe9bf61,
            0,
            0,
            Math.PI / 2,
          );
        for (const s of [-1, 1])
          this.link(
            p,
            lean + s * 0.16,
            chest + 0.07,
            front,
            s * 0.224,
            chest - 0.176,
            0.45,
            0.019,
            pants,
          );
      }
    }
  }
  private valance(metres: number, time: number) {
    this.details['frederickHem'] = null;
    if (Math.abs(metres - 91) > 130) return;
    const p = this.course.place(91, -6.16, this.scratch);
    for (let i = 0; i < 18; i++) {
      const x = (i - 8.5) * 0.44;
      const colour = i % 2 ? 0xfff3c6 : 0xff485f;
      this.shape(this.boxes, p, x, 3.12, -0.858, 0.444, 0.05, 1.84, colour, 0, 0, 0.203);
      const angle = 0.28 + 0.27 * Math.sin(time * 2.11 + i * 0.39);
      const tip = 2.94 - 0.345 * Math.cos(angle);
      this.shape(
        this.boxes,
        p,
        x,
        (tip + 2.94) * 0.5,
        0.173 * Math.sin(angle),
        0.444,
        0.355,
        0.026,
        colour,
        0,
        0,
        -angle,
      );
      this.shape(this.bodies, p, x, tip, 0.345 * Math.sin(angle), 0.224, 0.119, 0.024, colour);
      if (i === 4) this.details['frederickHem'] = tip;
    }
  }
  private truck(metres: number, time: number) {
    const station = 2706 + 18 * Math.sin(time * 0.035);
    if (Math.abs(metres - station) > 230) return;
    const p = this.course.place(station, 2.62, this.scratch);
    const box = (x: number, y: number, z: number, w: number, h: number, l: number, c: number) =>
      this.shape(this.boxes, p, x, y, z, w, h, l, c);
    box(0, 0.94, 0, 8.5, 0.44, 2.35, 0x515062);
    box(3.16, 1.52, 0, 2, 1.23, 2.18, 0xbb774e);
    box(3.1, 2.28, 0, 1.77, 0.72, 2.05, 0x524c62);
    box(3.11, 2.7, 0, 2.05, 0.15, 2.23, 0xddae70);
    for (const s of [-1, 1]) {
      for (const x of [-3.0, -1.89, 3.15])
        this.shape(this.rings, p, x, 0.57, s * 1.11, 0.43, 0.43, 1.15, 0x33303c);
      box(-0.85, 2.53, s * 1.06, 5.85, 2.89, 0.19, 0x433d4a);
      for (let j = 0; j < 4; j++)
        for (let k = 0; k < 2; k++) {
          const x = -3 + j * 1.41,
            y = 1.92 + k * 1.14;
          box(x, y, s * 1.16, 1.27, 1.05, 0.16, 0x69616b);
          this.shape(this.bodies, p, x, y, s * 1.29, 0.47, 0.47, 0.06, 0x2a2733);
          this.shape(this.rings, p, x, y, s * 1.33, 0.395, 0.395, 0.33, 0x86818c);
          this.shape(this.bodies, p, x, y, s * 1.35, 0.17, 0.17, 0.045, 0x48434e);
        }
      for (const x of [-3.7, -1.2, 1.55]) box(x, 4.28, s * 0.99, 0.085, 0.72, 0.085, 0xbaabba);
      box(-1.05, 4.58, s * 0.99, 5.4, 0.07, 0.07, 0xb8a9c3);
      for (let j = 0; j < 8; j++)
        box(-3.55 + j * 0.74, 4.03, s * 1.2, 0.26, 0.15, 0.12, j % 2 ? 0xda689e : 0x70bfca);
    }
    box(-0.95, 3.95, 0, 5.9, 0.17, 2.43, 0x705472);
    for (let j = 0; j < 4; j++) {
      const yy = 1.88 + Math.floor(j / 2) * 1.08,
        zz = ((j % 2) - 0.5) * 1.06;
      this.shape(this.rings, p, -3.96, yy, zz, 0.44, 0.44, 0.32, 0xa69aa3, 0, Math.PI / 2);
      this.shape(this.bodies, p, -3.94, yy, zz, 0.075, 0.4, 0.4, 0x393540);
    }
    this.speakerTruck = p.x;
  }
  private steelband(metres: number, time: number) {
    const d = 3688 + 5 * Math.sin(time * 0.072);
    if (Math.abs(metres - d) > 180) return;
    const p = this.course.place(d, -2.86, this.scratch);
    for (let row = 0; row < 4; row++) {
      const x = (row - 1.5) * 1.62;
      for (const z of [-0.66, 0.66]) {
        this.shape(this.rings, p, x - 0.51, 0.2, z, 0.15, 0.15, 0.25, 0x43424a);
        this.shape(this.boxes, p, x, 0.43, z, 1.58, 0.09, 0.09, 0x9098a3);
        this.shape(this.boxes, p, x - 0.54, 0.78, z, 0.075, 0.76, 0.075, 0xbcb8b8);
      }
      for (const z of [-0.35, 0.37]) {
        this.shape(this.pans, p, x, 1.08, z, 0.65, row === 3 ? 0.77 : 0.44, 0.65, 0x8e929c);
        this.shape(this.pans, p, x, 1.32, z, 0.57, 0.023, 0.57, 0x515b72);
        this.shape(this.rings, p, x, 1.34, z, 0.315, 0.315, 0.42, 0xd9d7d4, 0, 0, Math.PI / 2);
      }
      this.shape(this.bodies, p, x, 1.13, 0.94, 0.22, 0.32, 0.16, 0xd6ad45);
      this.shape(this.bodies, p, x, 1.56, 0.94, 0.13, 0.157, 0.12, 0x9e7059);
      this.shape(this.bodies, p, x, 1.69, 0.94, 0.165, 0.072, 0.16, 0xeac155);
      for (const s of [-1, 1]) {
        this.shape(this.bodies, p, x + s * 0.12, 0.45, 0.94, 0.08, 0.4, 0.1, 0x535871);
        const lift = 0.13 * Math.sin(time * 8.5 + s * 1.2 + row);
        this.shape(this.bodies, p, x + s * 0.27, 1.24 + lift, 0.7, 0.081, 0.185, 0.12, 0xad7c5b);
        this.shape(this.boxes, p, x + s * 0.27, 1.43 + lift, 0.47, 0.035, 0.036, 0.27, 0xcdad89);
        this.shape(this.bodies, p, x + s * 0.27, 1.43 + lift, 0.32, 0.048, 0.046, 0.05, 0xeeeecc);
        if (!row && s === 1) this.panMallet = 1.43 + lift;
      }
    }
  }
  update(metres: number, time: number) {
    for (const b of this.batches) b.used = 0;
    this.morning.value = 0.44 + 1.3 * Math.min(1, metres / this.course.length);
    this.revellers(metres, time);
    this.valance(metres, time);
    this.truck(metres, time);
    this.steelband(metres, time);
    if ((metres > 1250 && metres < 1600) || (metres > 2490 && metres < 2875)) {
      for (let i = 0; i < 17; i++) {
        const offset = i * 7.5,
          span = 150;
        const d = offset + span * Math.ceil((metres - 15 - offset) / span),
          phase = (time * 0.28 + i * 0.17) % 1;
        const p = this.course.place(d, (i % 2 ? 1 : -1) * (2.95 + 0.84 * phase), this.scratch);
        const size = Math.sin(Math.PI * phase) * 3.8;
        const pigment = [0xff2c85, 0xffc524, 0x22eeff][i % 3]!;
        for (let grain = 0; grain < 9; grain++) {
          const theta = grain * 2.41;
          const particle = size * (0.005 + grain * 0.0016);
          this.shape(
            this.bodies,
            p,
            size * 0.18 * Math.cos(theta),
            1.6 + phase * (2.8 + Math.sin(theta)) + 0.22 * Math.sin(theta) - phase * phase * 0.62,
            size * 0.163 * Math.sin(theta),
            particle,
            particle * 1.44,
            particle,
            pigment,
          );
        }
        this.shape(
          this.puffs,
          p,
          0,
          1.7 + phase * 2.2,
          0,
          size,
          size,
          1,
          [0xf43479, 0xffbc38, 0x08dfff][i % 3]!,
          0,
          Math.PI / 2,
        );
      }
    }
    for (const b of this.batches) {
      b.mesh.count = b.used;
      b.mesh.visible = b.used > 0;
      b.mesh.instanceMatrix.needsUpdate = true;
      if (b.mesh.instanceColor) b.mesh.instanceColor.needsUpdate = true;
    }
  }
  aim(metres: number, camera: Vector3, ahead: CoursePlace) {
    if (Math.abs(metres - 4820) > 95) return;
    const q = this.course.place(metres, 0, this.rider),
      t = this.course.place(4875, -32, this.target);
    const share = Math.min(1, (1 - Math.abs(metres - 4820) / 95) * 1.5);
    roadView(camera, ahead, q, t.x, t.z, share, 0, 1.05, 5.3);
  }
  dispose() {
    for (const b of this.batches) {
      b.mesh.geometry.dispose();
      b.mesh.dispose();
    }
    this.coat.dispose();
    this.mist.dispose();
    this.dust.dispose();
    this.road.dispose();
    this.dirt.dispose();
    this.horizon.geometry.dispose();
    this.horizon.material.dispose();
    this.hills.dispose();
    this.group.clear();
  }
}
