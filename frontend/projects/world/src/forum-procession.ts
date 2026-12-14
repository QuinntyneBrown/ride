import { aimAtLandmark } from './road-view';
import {
  BoxGeometry,
  Color,
  DynamicDrawUsage,
  InstancedMesh,
  TorusGeometry,
  BufferGeometry,
  BufferAttribute,
  type Object3D,
  ConeGeometry,
  DoubleSide,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  RepeatWrapping,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  Vector3,
} from 'three/webgpu';
import type { Course, CoursePlace } from './course';
const lap = 14980.8333333333 / 3;
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const surface = (cutout = false) =>
  new MeshBasicMaterial({ side: DoubleSide, alphaTest: cutout ? 0.49 : 0 });
const views = [
  [80, 105, 45, 17],
  [520, 536, -57, 12],
  [910, 1185, -64, 23],
  [1370, 1386, -17.5, 9],
  [2210, 2240, 7.0, 2.5],
  [11150 - 2 * lap, 1218, -47, 19],
] as const;

export class ForumProcession {
  readonly root = new Group();
  readonly materials = {
    Sampietrini: surface(),
    RomanTravertine: new MeshLambertMaterial({ side: DoubleSide }),
    ImperialBrick: new MeshLambertMaterial({ side: DoubleSide }),
    ArchReliefs: surface(),
    RomanPines: surface(true),
    RomanWalkers: surface(true),
    RomanPalazzi: surface(),
    MarketBays: surface(),
    MarbleMonument: surface(true),
    BronzeHorse: surface(true),
  };
  private readonly paint = new MeshLambertMaterial();
  private readonly actors = new Group();
  private readonly parts: { shape: BufferGeometry; node: Group; tint: Color }[] = [];
  private readonly batches: {
    mesh: InstancedMesh;
    parts: { actor: Object3D; node: Group; tint: Color }[];
  }[] = [];
  private readonly up = new Vector3(0, 1, 0);
  private readonly axis = new Vector3();
  private readonly rim = new TorusGeometry(0.973, 0.027, 7, 40);
  private readonly box = new BoxGeometry();
  private readonly oval = new SphereGeometry(1, 14, 9);
  private readonly coloursAtGate;
  private readonly ordinary = this.makeOrdinary();
  private readonly player = this.makeViolinist();
  private readonly canopy = new ConeGeometry(0.7, 0.36, 12);
  private readonly colours = new Map<number, MeshBasicMaterial>();
  private readonly guides;
  private readonly vespa = new Group();
  private readonly taxi = new Group();
  private readonly roadPoint = point();
  private readonly sight = point();
  private readonly readings = {
    romeStation: 0,
    pedalHeight: null as number | null,
    tricolourTip: null as number | null,
    bowPosition: null as number | null,
    flockHeight: null as number | null,
    guideHand: null as number | null,
    guideUmbrella: null as number | null,
    vespaTravel: null as number | null,
    taxiTravel: null as number | null,
  };
  static async load(course: Course) {
    const loader = new TextureLoader();
    const result = await Promise.allSettled(
      [
        'setts',
        'travertine',
        'brick',
        'relief',
        'pines',
        'tourists',
        'palazzi',
        'market',
        'monument',
        'horse',
      ].map((name) => loader.loadAsync('courses/rome-' + name + '.webp')),
    );
    const textures = result.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    const failure = result.find((r) => r.status === 'rejected');
    if (failure) {
      for (const t of textures) t.dispose();
      throw failure.reason;
    }
    return new ForumProcession(course, textures);
  }
  // A part in the pose tree has only a transform. Each shape is drawn once
  // across the visible visitors, with a colour and matrix per instance.
  private pose(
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
      // Actors move between different sections of the city. Cull each at its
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

  // The festival cyclist rides laps of a short oval in the pedestrian plaza.
  // Both rims roll the same distance. The cranks are fixed to the front hub.
  private makeOrdinary() {
    const body = new Group();
    this.actors.add(body);
    const metal = 0x243644,
      tyre = 0x36291f,
      skin = 0xc87b49,
      vest = 0xc63b32,
      cotton = 0xffeed4;
    const wheels = [
      { r: 0.635, z: 0 },
      { r: 0.203, z: 0.872 },
    ].map(({ r, z }) => {
      const hub = new Group();
      hub.position.set(0, r, z);
      body.add(hub);
      this.pose(hub, tyre, 0, 0, 0, r, r, r, this.rim).rotation.y = Math.PI / 2;
      const spokes = z === 0 ? 20 : 10;
      for (let i = 0; i < spokes; i++)
        this.pose(hub, i === 0 ? 0xf5cf84 : 0x998774, 0, 0, 0, 0.007, r, 0.006).rotation.x =
          (i * Math.PI) / spokes;
      this.pose(hub, metal, 0, 0, 0, 0.125, 0.044, 0.044);
      return { hub, r };
    });
    const stay = (ay: number, az: number, by: number, bz: number, x = 0, r = 0.021, c = metal) => {
      const link = this.pose(body, c, x, 0, 0, r, 1, r);
      this.segment(link, ay, az, by, bz);
      return link;
    };
    for (const side of [-1, 1]) {
      const x = 0.066 * side;
      stay(0.635, 0, 1.29, -0.028, x);
      stay(1.31, 0.107, 1.194, 0.496, x);
      stay(1.194, 0.496, 0.926, 0.713, x);
      stay(0.926, 0.713, 0.202, 0.872, x);
      stay(0.322, 0.845, 0.322, 0.97, x);
    }
    stay(1.3, 0.11, 1.56, -0.112);
    this.pose(body, metal, 0, 1.56, -0.112, 0.63, 0.036, 0.039, this.box);
    this.pose(body, 0x6e3c24, 0, 1.34, 0.132, 0.113, 0.046, 0.159);
    this.pose(body, 0x203246, 0, 1.435, 0.118, 0.167, 0.119, 0.127);
    this.pose(body, vest, 0, 1.696, 0.074, 0.173, 0.281, 0.126).rotation.x = -0.18;
    this.pose(body, cotton, 0, 1.863, -0.031, 0.151, 0.081, 0.071);
    this.pose(body, skin, 0, 2.031, -0.011, 0.118, 0.157, 0.12);
    this.pose(body, 0x562f21, 0, 2.066, 0.04, 0.125, 0.137, 0.117);
    this.pose(body, skin, 0, 2.026, -0.129, 0.032, 0.037, 0.028);
    this.pose(body, 0x41221a, 0, 1.98, -0.122, 0.067, 0.02, 0.014);
    this.pose(body, 0xe3af53, 0, 2.132, -0.012, 0.221, 0.024, 0.201);
    this.pose(body, 0xf5c467, 0, 2.193, -0.012, 0.147, 0.094, 0.134);
    this.pose(body, 0xaf2925, 0, 2.172, -0.012, 0.154, 0.032, 0.139);
    for (const side of [-1, 1]) {
      this.pose(body, 0x231a1e, side * 0.059, 2.064, -0.117, 0.018, 0.015, 0.017);
      this.pose(body, 0x292830, side * 0.044, 1.904, -0.09, 0.046, 0.034, 0.035);
      stay(1.837, 0.034, 1.662, 0.103, side * 0.18, 0.064, cotton).rotation.z = side * 0.27;
      stay(1.667, 0.103, 1.561, -0.112, side * 0.232, 0.056, cotton);
      this.pose(body, skin, side * 0.235, 1.56, -0.112, 0.052, 0.049, 0.051);
    }
    const legs = [-1, 1].map((sign) => {
      const x = sign * 0.145;
      const rod = this.pose(body, metal, x, 0, 0, 0.018, 1, 0.018);
      const pedal = this.pose(body, 0xc39052, x, 0, 0, 0.136, 0.024, 0.071, this.box);
      const shoe = this.pose(body, tyre, x, 0, 0, 0.056, 0.046, 0.126);
      const thigh = this.pose(body, metal, x, 0, 0, 0.084, 1, 0.081);
      const shin = this.pose(body, 0x3f5166, x, 0, 0, 0.059, 1, 0.06);
      return { sign, rod, pedal, shoe, thigh, shin };
    });
    this.pose(body, 0x65584d, 0, 0.008, 0.38, 0.112, 0.009, 1.02);
    return { body, wheels, legs };
  }

  private parade(d: number, t: number) {
    const { body, legs, wheels } = this.ordinary;
    body.visible = d < 263 || d > lap - 90;
    this.readings.pedalHeight = null;
    if (!body.visible) return;
    const radius = 3.2,
      length = 44,
      side = length + Math.PI * radius;
    const travel = (t - 30) * 2.95;
    const phase = (((travel + 18) % (side * 2)) + side * 2) % (side * 2);
    const along = phase % side;
    const turn = Math.max(0, (along - length) / radius),
      out = phase < side;
    const yaw = turn + (out ? 0 : Math.PI);
    const s =
      96 + (out ? 1 : -1) * (Math.min(along, length) - length * 0.5 + radius * Math.sin(turn));
    const p = this.course.place(s, 11.88 - radius * Math.cos(yaw), this.roadPoint);
    body.position.set(p.x, p.y + 0.23, p.z);
    body.rotation.y = p.heading - yaw;
    body.rotation.z = turn > 0 ? -0.156 * Math.sin(turn) : 0;
    for (const { hub, r } of wheels) hub.rotation.x = -travel / r;
    const angle = wheels[0]!.hub.rotation.x;
    for (const { sign, rod, pedal, shoe, thigh, shin } of legs) {
      const y = 0.635 + 0.123 * sign * Math.cos(angle),
        z = 0.123 * sign * Math.sin(angle);
      this.segment(rod, 0.635, 0, y, z);
      pedal.position.setY(y).setZ(z);
      shoe.position.setY(y + 0.048).setZ(z - 0.023);
      // Solve the knee at the forward intersection of equal leg segments.
      const ay = y + 0.087,
        az = z + 0.023,
        dy = ay - 1.43,
        dz = az - 0.122;
      const span = Math.hypot(dy, dz),
        h = Math.sqrt(Math.max(0, 0.449 ** 2 - span * span * 0.25)) / span;
      const ky = 1.43 + dy * 0.5 + dz * h,
        kz = 0.122 + dz * 0.5 - dy * h;
      this.segment(thigh, 1.43, 0.122, ky, kz);
      this.segment(shin, ky, kz, ay, az);
      if (sign > 0) this.readings.pedalHeight = pedal.position.y;
    }
  }
  private makeViolinist() {
    const body = new Group();
    this.actors.add(body);
    const skin = 0x935430,
      wool = 0x357883,
      navy = 0x302f47,
      amber = 0xc16122;
    for (const i of [-1, 1]) {
      const x = i * 0.135;
      this.pose(body, navy, x, 0.461, 0.019 * i, 0.099, 0.469, 0.095);
      this.pose(body, 0x493630, x, 0.067, -0.061 + 0.019 * i, 0.079, 0.061, 0.164);
      this.pose(body, 0x201e2e, i * 1.07, 0.251, 0, 0.37, 0.502, 0.32, this.box);
      this.pose(body, 0x51495a, i * 1.07, 0.235, -0.167, 0.142, 0.142, 0.023);
    }
    this.pose(body, wool, 0, 1.119, 0, 0.231, 0.384, 0.161);
    this.pose(body, navy, 0, 0.868, 0.009, 0.226, 0.168, 0.14);
    this.pose(body, 0xe7af43, 0, 1.405, -0.043, 0.173, 0.096, 0.139);
    this.pose(body, skin, 0, 1.607, -0.04, 0.14, 0.188, 0.145).rotation.z = 0.21;
    this.pose(body, 0x261813, 0.014, 1.709, 0.014, 0.16, 0.142, 0.163);
    this.pose(body, 0x261813, 0.083, 1.737, 0.159, 0.123, 0.119, 0.114);
    this.pose(body, skin, -0.042, 1.593, -0.18, 0.03, 0.044, 0.029);
    for (const side of [-1, 1]) {
      this.pose(body, 0x2b1620, side * 0.062 - 0.034, 1.629, -0.168, 0.017, 0.014, 0.017);
    }
    this.pose(body, navy, 0, 0.067, -0.795, 0.57, 0.061, 0.223);
    this.pose(body, 0xb84633, 0, 0.111, -0.803, 0.51, 0.036, 0.186);
    this.pose(body, navy, 0, 0.218, -0.61, 0.57, 0.21, 0.048).rotation.x = 0.39;
    for (let i = 0; i < 6; i++)
      this.pose(
        body,
        0xeac569,
        (i - 2.5) * 0.103,
        0.15,
        -0.79 + 0.064 * Math.sin(i * 41),
        0.029,
        0.01,
        0.029,
      );
    const instrument = new Group();
    instrument.position.set(-0.085, 1.443, -0.138);
    instrument.rotation.y = 0.83;
    body.add(instrument);
    this.pose(instrument, amber, 0, 0, -0.058, 0.124, 0.051, 0.107);
    this.pose(instrument, amber, 0, 0, -0.165, 0.07, 0.043, 0.124);
    this.pose(instrument, amber, 0, 0, -0.251, 0.103, 0.046, 0.091);
    this.pose(instrument, 0x402424, 0, 0.049, -0.382, 0.049, 0.023, 0.375, this.box);
    this.pose(instrument, amber, 0, 0.056, -0.575, 0.032, 0.034, 0.044);
    this.pose(instrument, 0xe6b370, 0, 0.064, -0.132, 0.075, 0.042, 0.013, this.box);
    this.pose(instrument, skin, 0, 0.012, -0.466, 0.061, 0.072, 0.052);
    const arm = (c: number) => this.pose(body, c, 0, 0, 0, 0.063, 1, 0.063);
    this.connect(arm(wool), -0.169, 1.302, 0, -0.3, 1.094, -0.233);
    this.connect(arm(wool), -0.3, 1.094, -0.233, -0.429, 1.454, -0.455);
    const bow = new Group();
    instrument.add(bow);
    this.pose(bow, 0x71351a, -0.29, 0.015, 0, 0.781, 0.016, 0.015, this.box);
    this.pose(bow, 0xf4e3be, -0.29, -0.004, 0, 0.765, 0.008, 0.01, this.box);
    this.pose(bow, skin, 0, 0, 0, 0.065, 0.052, 0.05);
    this.pose(body, 0x675845, 0, 0.004, -0.06, 0.364, 0.009, 0.251);
    return { body, bow, upper: arm(wool), fore: arm(wool) };
  }

  private connect(link: Group, x: number, y: number, z: number, u: number, v: number, w: number) {
    this.axis.set(u - x, v - y, w - z);
    link.scale.y = this.axis.length() * 0.5 + 0.023;
    link.position.set((x + u) * 0.5, (y + v) * 0.5, (z + w) * 0.5);
    link.quaternion.setFromUnitVectors(this.up, this.axis.normalize());
  }

  private recital(d: number, time: number) {
    const { body, bow, upper, fore } = this.player;
    body.visible = Math.abs(d - 530) < 115;
    this.readings.bowPosition = null;
    if (!body.visible) return;
    // Draw across the strings, leaving the bridge fixed against the shoulder.
    const stroke = 0.323 + 0.222 * Math.sin(time * 4.6 + 0.47 * Math.sin(time * 2.3));
    bow.rotation.z = 0.068 * Math.sin(time * 2.3);
    bow.position.set(stroke, 0.077 + stroke * Math.tan(bow.rotation.z), -0.178);
    this.readings.bowPosition = bow.position.x;
    const x = -0.085 + stroke * Math.cos(0.83) - 0.178 * Math.sin(0.83);
    const z = -0.138 - stroke * Math.sin(0.83) - 0.178 * Math.cos(0.83);
    // Solve the free elbow on the circle between shoulder and grip.
    // Project a relaxed, outward elbow direction onto the plane of that circle.
    const dx = x - 0.176,
      dy = 1.443 + bow.position.y - 1.323,
      dz = z;
    const square = dx * dx + dy * dy + dz * dz;
    const dot = (0.95 * dx - 0.47 * dy) / square;
    const px = 0.95 - dot * dx,
      py = -0.47 - dot * dy,
      pz = -dot * dz;
    const offset = Math.sqrt(Math.max(0, 0.358 ** 2 - square * 0.25)) / Math.hypot(px, py, pz);
    const ex = 0.176 + dx * 0.5 + px * offset,
      ey = 1.323 + dy * 0.5 + py * offset,
      ez = dz * 0.5 + pz * offset;
    this.connect(upper, 0.176, 1.323, 0, ex, ey, ez);
    this.connect(fore, ex, ey, ez, x, 1.443 + bow.position.y, z);
  }
  private hangColours(side: number) {
    const cloth = new Group();
    this.actors.add(cloth);
    this.place(cloth, 105, 45);
    const strips: Group[] = [];
    for (let i = 0; i < 24; i++) {
      const color = i < 8 ? 0x157348 : i < 16 ? 0xfff8ea : 0xd53427;
      const strip = this.pose(cloth, color, -17, 18.39, -side * 33.4, 0.095, 3.42, 0.272, this.box);
      strips.push(strip);
    }
    return { cloth, strips, side };
  }

  private tricolours(d: number, t: number) {
    this.readings.tricolourTip = null;
    for (const { cloth, strips, side } of this.coloursAtGate) {
      cloth.visible = d < 340 || d > lap - 144;
      if (!cloth.visible) continue;
      let u = -17,
        v = -side * 33.4;
      for (const [i, strip] of strips.entries()) {
        const s = (i + 0.5) / 24;
        const yaw = 0.19 + 0.81 * s * Math.sin(8 * s - 3.24 * t + side) + 0.24 * Math.sin(t * 2.12);
        const dx = 0.253 * Math.sin(yaw),
          dz = 0.253 * Math.cos(yaw);
        strip.rotation.y = yaw;
        strip.position.set(
          u + 0.5 * dx,
          18.25 + s * (0.24 * Math.sin(7 * s - 2.53 * t) - 0.38),
          v + 0.5 * dz,
        );
        u += dx;
        v += dz;
      }
      this.readings.tricolourTip = strips[23]!.position.x;
    }
  }
  // Keep the flock in one dynamic mesh. Each bird has a body and two
  // independently lifted triangles, with a travelling compression wave.
  private readonly flights = new BufferAttribute(new Float32Array(435 * 27), 3).setUsage(
    DynamicDrawUsage,
  );
  private readonly flock = new Mesh(
    new BufferGeometry().setAttribute('position', this.flights),
    this.colour(0x302836),
  );

  private murmuration(d: number, t: number) {
    const flock = this.flock;
    flock.visible = Math.abs(d - 910) < 245;
    this.readings.flockHeight = null;
    if (!flock.visible) return;
    flock.position.set(
      1004 + 21 * Math.sin(t * 0.21),
      56 + 4.8 * Math.sin(t * 0.43),
      -17 - 17 * Math.cos(t * 0.21),
    );
    this.readings.flockHeight = flock.position.y;

    const points = this.flights;
    for (let i = 0, j = 0; i < points.count / 9; i++) {
      const a = i * 2.39996;
      const u = (((i * 0.77937) % 1) - 0.5) * 2;
      const phase = t * 1.27 - 3.5 * u;
      const radius = Math.sqrt(1 - u * u) * (4.2 + 1.78 * Math.sin(phase));
      const x = 7 * Math.sin(phase * 0.6) + 4 * Math.sin(4 * a);
      const y = 6.3 * Math.cos(phase) + radius * Math.cos(a);
      const z = 32 * u + radius * Math.sin(a);
      const bank = Math.sin(t * 2.43 + u * 4.83) * 0.46;
      const span = 0.53 + 0.08 * Math.sin(7 * a);
      const stroke = Math.sin(t * (32 + Math.cos(a) * 5) + 3 * a) * span * 0.76;
      points.setXYZ(j++, x, y, z - 0.21);
      points.setXYZ(j++, x - 0.083, y, z + 0.17);
      points.setXYZ(j++, x + 0.083, y, z + 0.17);
      for (let sign = -1; sign <= 1; sign += 2) {
        points.setXYZ(j++, x, y, z - 0.11);
        points.setXYZ(j++, x + sign * span, y + stroke + sign * bank * span, z + 0.14);
        points.setXYZ(j++, x, y, z + 0.08);
      }
    }
    points.needsUpdate = true;
  }

  private makeGuide(d: number, tint: number) {
    const g = new Group();
    this.actors.add(g);
    this.place(g, d, -10);
    g.rotation.y -= 2.17;
    const navy = 0x242741,
      skin = 0xedac73;
    for (let sign = -1; sign <= 1; sign += 2) {
      this.pose(g, navy, 0.123 * sign, 0.49, 0.048 * sign, 0.105, 0.48, 0.096);
      this.pose(g, 0x563237, 0.123 * sign, 0.074, 0.048 * sign - 0.054, 0.093, 0.069, 0.17);
      this.pose(g, skin, 0.061 * sign, 1.624, -0.138, 0.034, 0.016, 0.017);
      this.pose(g, 0x181625, 0.059 * sign, 1.624, -0.146, 0.04, 0.032, 0.021);
    }
    this.pose(g, 0x82635c, 0, 0.04, 0.012, 0.33, 0.016, 0.21);
    this.pose(g, navy, 0, 0.894, 0, 0.23, 0.194, 0.17);
    this.pose(g, 0xfbe0b4, 0, 1.195, 0, 0.245, 0.349, 0.162);
    this.pose(g, tint, 0, 1.392, 0, 0.249, 0.078, 0.18);
    this.pose(g, tint, 0.119, 1.215, -0.132, 0.051, 0.17, 0.031).rotation.z = 0.2;
    this.pose(g, skin, 0, 1.606, -0.018, 0.146, 0.189, 0.136);
    this.pose(g, 0x522f2b, 0, 1.681, 0.034, 0.163, 0.143, 0.153);
    this.pose(g, skin, 0, 1.59, -0.156, 0.029, 0.038, 0.032);
    this.pose(g, 0xefbb5a, 0, 1.748, 0, 0.246, 0.024, 0.277);
    this.pose(g, 0xdc9f42, 0, 1.77, 0, 0.155, 0.118, 0.176);
    // Raise the entire arm about the shoulder so the fingertip always
    // stays joined to the sleeve. The other hand grips the parasol pivot.
    const arm = new Group();
    g.add(arm);
    arm.position.set(0.186, 1.327, 0);
    this.pose(arm, 0xfbe0b4, 0.139, 0, 0, 0.217, 0.081, 0.079);
    this.pose(arm, skin, 0.427, 0, 0, 0.174, 0.053, 0.049);
    this.pose(arm, skin, 0.612, 0, 0, 0.079, 0.064, 0.051);
    const finger = this.pose(arm, skin, 0.696, 0.038, 0, 0.078, 0.019, 0.018);

    this.pose(g, 0xfbe0b4, -0.251, 1.228, -0.004, 0.088, 0.205, 0.077).rotation.z = -0.24;
    this.pose(g, skin, -0.314, 1.135, -0.147, 0.059, 0.063, 0.196).rotation.x = 0.44;
    this.pose(g, skin, -0.326, 1.21, -0.317, 0.065, 0.077, 0.061);
    const parasol = new Group();
    parasol.position.set(-0.326, 1.21, -0.317);
    g.add(parasol);
    this.pose(parasol, 0x533246, 0, 0.42, 0, 0.017, 0.603, 0.017);
    this.pose(parasol, tint, 0, 1.034, 0, 1, 1, 1, this.canopy);
    this.pose(parasol, 0xeeb761, 0, 1.229, 0, 0.034, 0.066, 0.034);
    for (let i = 0; i < 12; i++) {
      const a = (Math.PI * i) / 6;
      this.pose(
        parasol,
        0xffd489,
        0.693 * Math.sin(a),
        0.856,
        0.693 * Math.cos(a),
        0.028,
        0.028,
        0.028,
      );
    }
    return { g, arm, finger, parasol, d };
  }

  private showRuins(d: number, time: number) {
    this.readings.guideHand = this.readings.guideUmbrella = null;
    for (const { g, arm, finger, parasol, d: station } of this.guides) {
      g.visible = Math.abs(d - station) < 110;
      if (!g.visible) continue;
      parasol.rotation.z = 0.22 + 0.16 * Math.sin(time * 0.9 + station);
      arm.rotation.z = -0.22 + 0.86 * Math.sin(time * 0.93 + 0.52);
      this.readings.guideUmbrella = parasol.rotation.z;
      this.readings.guideHand =
        arm.position.y +
        Math.sin(arm.rotation.z) * finger.position.x +
        Math.cos(arm.rotation.z) * finger.position.y;
    }
  }

  private colour(value: number) {
    let m = this.colours.get(value);
    if (!m) {
      m = new MeshBasicMaterial({ color: value, side: DoubleSide });
      this.colours.set(value, m);
    }
    return m;
  }
  private part(
    group: Group,
    value: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    round = false,
  ) {
    const m = new Mesh(round ? this.oval : this.box, this.colour(value));
    m.position.set(x, y, z);
    m.scale.set(w, h, d);
    group.add(m);
    return m;
  }
  private place(group: Group, d: number, lane: number) {
    const p = this.course.place(d, lane, this.roadPoint);
    group.position.set(p.x, p.y + 0.2, p.z);
    group.rotation.y = p.heading;
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    Object.values(this.materials).forEach((m, i) => {
      const t = textures[i]!;
      t.colorSpace = SRGBColorSpace;
      t.flipY = false;
      if (i < 3) {
        t.wrapS = t.wrapT = RepeatWrapping;
        t.anisotropy = 4;
      }
      m.map = t;
    });
    this.materials.RomanWalkers.alphaTest = 0.76;
    this.materials.RomanWalkers.color.setHex(0xdabea0);
    this.guides = [this.makeGuide(1169, 0xd1205d), this.makeGuide(1380, 0x337bd4)];
    this.flock.frustumCulled = false;
    this.root.add(this.flock);
    const v = this.vespa;
    for (const z of [-0.63, 0.61]) {
      this.part(v, 0x36383b, 0, 0.29, z, 0.13, 0.28, 0.28, true);
      this.part(v, 0xaaa69a, 0.06, 0.29, z, 0.08, 0.16, 0.16, true);
    }
    this.part(v, 0xba3f39, 0, 0.52, 0.32, 0.35, 0.31, 0.51, true);
    this.part(v, 0xc5483e, 0, 0.72, -0.43, 0.33, 0.48, 0.2, true);
    this.part(v, 0xa8a193, 0, 0.28, -0.08, 0.5, 0.08, 0.65);
    this.part(v, 0x493e37, 0, 0.91, 0.29, 0.42, 0.12, 0.53);
    this.part(v, 0xcabdb0, 0, 1.15, -0.51, 0.69, 0.07, 0.13);
    this.part(v, 0xf3dbab, 0, 1.13, -0.61, 0.14, 0.13, 0.09, true);
    this.part(v, 0x5c6471, 0, 0.83, 0.1, 0.27, 0.24, 0.33, true);
    this.part(v, 0x735b48, 0, 1.19, 0.16, 0.27, 0.35, 0.21, true);
    this.part(v, 0xb78a6a, 0, 1.62, 0.12, 0.16, 0.19, 0.15, true);
    this.part(v, 0xeee4cd, 0, 1.72, 0.14, 0.175, 0.15, 0.17, true);
    for (const x of [-0.23, 0.23]) {
      const arm = this.part(v, 0x85634c, x, 1.2, -0.14, 0.11, 0.13, 0.39);
      arm.rotation.x = -0.31;
    }
    this.root.add(v);
    const taxi = this.taxi;
    this.part(taxi, 0xede9db, 0, 0.72, 0, 1.8, 0.7, 4.25);
    this.part(taxi, 0x5e6f77, 0, 1.24, 0.08, 1.55, 0.66, 2.31);
    this.part(taxi, 0xe4e1d6, 0, 1.59, 0.1, 1.58, 0.12, 2.19);
    this.part(taxi, 0xd7be6a, 0, 1.73, 0.11, 0.57, 0.19, 0.24);
    for (const x of [-0.88, 0.88])
      for (const z of [-1.26, 1.21]) this.part(taxi, 0x36393b, x, 0.4, z, 0.115, 0.36, 0.36, true);
    for (const x of [-0.63, 0.63]) {
      this.part(taxi, 0xebdcb2, x, 0.77, -2.14, 0.37, 0.15, 0.06);
      this.part(taxi, 0xb54b38, x, 0.79, 2.14, 0.35, 0.15, 0.06);
    }
    this.root.add(taxi);
    this.coloursAtGate = [this.hangColours(-1), this.hangColours(1)];
    this.place(this.player.body, 529, -9.68);
    this.player.body.position.y += 0.03;
    this.player.body.rotation.y -= 2.08;
    this.batchParts();
    this.update(0, 0);
  }
  update(metres: number, time: number) {
    this.readings.romeStation = metres;
    const d = ((metres % lap) + lap) % lap;
    this.tricolours(d, time);
    this.parade(d, time);
    this.recital(d, time);
    this.showRuins(d, time);
    this.murmuration(d, time);
    this.drawVisitors();
    this.readings.vespaTravel = this.readings.taxiTravel = null;
    this.vespa.visible = this.taxi.visible = Math.abs(d - 2210) < 230;
    if (this.vespa.visible) {
      // Two small service-road circuits keep the wrap continuous in position and heading.
      for (const [g, phase, length, lane] of [
        [this.vespa, time * 0.097, 48, 4.55],
        [this.taxi, time * 0.076 + 2.1, 62, -4.48],
      ] as const) {
        const s = 2218 + length * Math.sin(phase);
        this.place(g, s, lane + 1.04 * Math.cos(phase));
        g.rotation.y += Math.atan2(1.04 * Math.sin(phase), length * Math.cos(phase));
        if (g === this.vespa) this.readings.vespaTravel = s;
        else this.readings.taxiTravel = s;
      }
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    const d = ((metres % lap) + lap) % lap;
    const v = views.find((row) => Math.abs(d - row[0]) < 53);
    if (!v) return;

    const r = this.course.place(metres, 0, this.roadPoint),
      t = this.course.place(v[1], v[2], this.sight);
    if (v[0] === 910 || v === views[5]) {
      t.x = v === views[5] ? 1218 : 1190;
      t.z = v === views[5] ? -47 : -76;
      t.y = 24;
    }
    // Let the point of interest track forward on exit. A fixed point on a
    // tight bend otherwise whips round the cyclist as the bearing crosses 90°.
    const past = Math.max(0, d - v[0]);
    const carry = (past * past) / (past + 2.5);
    t.x -= Math.sin(r.heading) * carry;
    t.z -= Math.cos(r.heading) * carry;
    const u = Math.min(1, (53 - Math.abs(d - v[0])) / 38, Math.max(0, 1 - past / 48));
    const f = u * u * (3 - 2 * u);
    aimAtLandmark(camera, ahead, r, t, f, v[3], 2.21, 5.4, 16);
  }
  report() {
    return this.readings;
  }
  dispose() {
    this.root.clear();
    for (const item of [
      this.paint,
      this.rim,
      ...this.batches.map((b) => b.mesh),
      this.box,
      this.oval,
      this.canopy,
      this.flock.geometry,
      ...this.colours.values(),
      ...Object.values(this.materials),
      ...this.textures,
    ])
      item.dispose();
  }
}
