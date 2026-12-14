import { aimAtLandmark, landmarkView } from './road-view';
import {
  BoxGeometry,
  BufferGeometry,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  RepeatWrapping,
  SphereGeometry,
  SRGBColorSpace,
  TextureLoader,
  type Texture,
  Vector3,
  Color,
  DynamicDrawUsage,
  InstancedMesh,
  MeshLambertMaterial,
  TorusGeometry,
  type Object3D,
} from 'three/webgpu';
import { positionWorld, sin, vertexColor } from 'three/tsl';
import type { Course, CoursePlace } from './course';

const views = [
  [80, 96, -4.411, 1.67],
  [3420, 3466, -72, 8.4],
  [6210, 6270, -74, -15],
  [10660, 10725, -90, 31],
  [15470, 15710, 0, -17],
  [20910, 20944, -13.3, 13.4],
] as const;
const point = (): CoursePlace => ({ x: 0, y: 0, z: 0, heading: 0, pitch: 0 });
const surface = () => new MeshBasicMaterial({ side: DoubleSide });
export class AndalusianRoad {
  readonly root = new Group();
  readonly materials = {
    IberianTrees: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.46 }),
    PuebloFacades: surface(),
    RondaMasonry: surface(),
    PuenteElevation: new MeshBasicMaterial({ side: DoubleSide, alphaTest: 0.45 }),
    TajoCliff: surface(),
    SierraCrag: surface(),
    ZaharaRock: surface(),
    OliveEarth: surface(),
    VillageSetts: surface(),
    SierraRoad: new MeshBasicNodeMaterial({ side: DoubleSide }),
    ZaharaWater: new MeshBasicNodeMaterial({ side: DoubleSide }),
  };
  private readonly boat = new Group();
  private readonly griffon = new Group();
  private readonly bell = new Group();
  private readonly holder = new Group();
  private readonly box = new BoxGeometry();
  private readonly oval = new SphereGeometry(1, 10, 6);
  private readonly canopy = new CylinderGeometry(1, 1, 1, 12);
  private readonly bellRim = new CylinderGeometry(0.63, 1.05, 0.59, 18);
  private readonly bellCrown = new CylinderGeometry(0.24, 0.65, 0.85, 16);
  private readonly wingShape = new BufferGeometry();
  private readonly colors = new Map<number, MeshBasicMaterial>();
  private readonly wings: Mesh[] = [];
  private readonly p = point();
  private readonly q = point();
  private readonly readings = {
    pueblosStation: 0,
    muzzleHeight: null as number | null,
    clothEdge: null as number | null,
    boatTravel: null as number | null,
    griffonFlight: null as number | null,
    bellAngle: null as number | null,
  };
  static async load(course: Course) {
    const loader = new TextureLoader(),
      results = await Promise.allSettled(
        ['trees', 'walls', 'masonry', 'gorge', 'sierra', 'soil', 'cobbles', 'puente'].map((key) =>
          loader.loadAsync('courses/pueblos-' + key + '.webp'),
        ),
      );
    const textures = results.flatMap((r) => (r.status === 'fulfilled' ? [r.value] : []));
    const failure = results.find((r) => r.status === 'rejected');
    if (failure) {
      for (const t of textures) t.dispose();
      throw failure.reason;
    }
    return new AndalusianRoad(course, textures);
  }
  private readonly cloth = new MeshLambertMaterial();
  private readonly actors = new Group();
  private readonly parts: { shape: BufferGeometry; node: Group; tint: Color }[] = [];
  private readonly batches: {
    mesh: InstancedMesh;
    parts: { actor: Object3D; node: Group; tint: Color }[];
  }[] = [];

  private readonly axis = new Vector3();
  private readonly rim = new TorusGeometry(0.973, 0.027, 7, 40);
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
      const mesh = new InstancedMesh(shape, this.cloth, parts.length);
      mesh.setColorAt(0, parts[0]!.tint);
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      // Actors move between different sections of the route. Cull each at its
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

  private readonly donkey = new Group();
  private readonly neck = new Group();
  private readonly tail = new Group();
  private readonly ears: Group[] = [];
  private readonly eyes: Group[] = [];
  private readonly rug: Group[] = [];
  private readonly rail = new Group();
  private readonly muzzle: Group;
  private readonly ripple: Group;

  private millYard() {
    // The pack stands square on the stone apron. Animate from a fixed shoulder
    // so the load, four hooves and the water line do not slide as the head dips.
    const pack = this.donkey;
    const p = this.course.place(88, -5.8, this.p);
    pack.position.set(p.x, p.y + 0.096, p.z);
    pack.rotation.y = p.heading - 0.5;
    const grey = 0x958879,
      dark = 0x382d27,
      pale = 0xefe2cb,
      leather = 0x0d6e62;
    this.pose(pack, grey, 0, 1.04, 0, 0.343, 0.425, 0.84);
    this.pose(pack, 0x706054, 0, 0.795, -0.01, 0.284, 0.16, 0.61);
    this.pose(pack, 0xa59789, 0, 1.095, -0.5, 0.339, 0.384, 0.372);
    this.pose(pack, 0xa99d91, 0, 1.096, 0.48, 0.283, 0.38, 0.338);
    for (const s of [-1, 1]) {
      for (const rear of [false, true]) {
        const z = rear ? -0.53 : 0.52,
          x = s * 0.177;
        this.pose(pack, grey, x, 0.79, z, 0.116, 0.34, 0.129).rotation.x = rear ? 0.2 : -0.08;
        this.pose(pack, 0x696159, x, 0.528, z - (rear ? 0.053 : 0), 0.08, 0.099, 0.085);
        this.pose(pack, 0xbfb5a7, x, 0.308, z - (rear ? 0.02 : 0), 0.063, 0.23, 0.058).rotation.x =
          rear ? -0.146 : 0;
        this.pose(pack, dark, x, 0.068, z + 0.028, 0.085, 0.068, 0.113, this.canopy);
      }
      for (let j = 0; j < 10; j++) {
        const z = -0.43 + 0.082 * j,
          stripe = [0x763621, 0xf6dfbe, 0x502c22, 0xeeae45, 0x783d26][j % 5]!;
        this.pose(pack, stripe, s * 0.331, 1.222, z, 0.057, 0.68, 0.083, this.box).rotation.z =
          s * 0.105;
        this.pose(pack, stripe, s * 0.156, 1.514, z, 0.325, 0.114, 0.083, this.box);
        this.pose(pack, pale, s * 0.367, 0.857, z, 0.011, 0.076, 0.012, this.canopy);
      }
      // Woven esparto panniers, round mouths, leather straps and a rope handle.
      for (let i = 0; i < 5; i++)
        this.pose(
          pack,
          i % 2 ? 0xac7036 : 0xe4b960,
          s * 0.427,
          1.019 + i * 0.06,
          -0.036,
          0.114 + 0.011 * i,
          0.062,
          0.248 + 0.017 * i,
          this.canopy,
        );
      this.pose(pack, 0x5e482d, s * 0.427, 1.293, -0.036, 0.136, 0.01, 0.281, this.canopy);
      for (const z of [-0.25, 0.194])
        this.pose(pack, dark, s * 0.534, 1.185, z, 0.046, 0.35, 0.031, this.box).rotation.z =
          s * 0.14;
    }
    this.tail.position.set(0, 1.287, -0.778);
    pack.add(this.tail, this.neck);
    this.pose(this.tail, 0x7e746b, 0, -0.3, -0.109, 0.056, 0.344, 0.056).rotation.x = 0.32;
    this.pose(this.tail, dark, 0, -0.673, -0.218, 0.069, 0.21, 0.061);
    this.neck.position.set(0, 1.32, 0.52);
    this.pose(this.neck, grey, 0, 0.155, 0.313, 0.208, 0.223, 0.511).rotation.x = -0.52;
    this.pose(this.neck, dark, 0, 0.391, 0.237, 0.044, 0.067, 0.344).rotation.x = -0.52;
    this.pose(this.neck, grey, 0, 0.38, 0.65, 0.198, 0.221, 0.221);
    this.pose(this.neck, 0xb5a692, 0, 0.243, 0.887, 0.129, 0.136, 0.297).rotation.x = 0.62;
    const nose = this.pose(this.neck, pale, 0, 0.08, 1.08, 0.141, 0.138, 0.156);
    this.pose(this.neck, leather, 0, 0.161, 0.972, 0.152, 0.153, 0.036, this.canopy).rotation.x =
      -0.94;
    for (const s of [-1, 1]) {
      this.pose(this.neck, 0x493932, s * 0.081, 0.132, 1.199, 0.024, 0.027, 0.021);
      this.pose(this.neck, pale, s * 0.154, 0.426, 0.76, 0.048, 0.067, 0.081);
      this.eyes.push(this.pose(this.neck, 0x201e1e, s * 0.181, 0.43, 0.771, 0.033, 0.038, 0.042));
      this.pose(
        this.neck,
        leather,
        s * 0.156,
        0.257,
        0.79,
        0.013,
        0.022,
        0.247,
        this.box,
      ).rotation.x = 0.51;
      this.pose(this.neck, leather, s * 0.174, 0.379, 0.623, 0.019, 0.326, 0.039, this.box);
      this.pose(this.neck, 0xdea754, s * 0.196, 0.257, 0.653, 0.018, 0.041, 0.043);
      const ear = new Group();
      ear.position.set(s * 0.08, 0.507, 0.56);
      this.neck.add(ear);
      this.ears.push(ear);
      this.pose(ear, grey, 0, 0.164, 0, 0.064, 0.221, 0.046);
      this.pose(ear, 0x5b4441, 0, 0.172, 0.031, 0.039, 0.158, 0.019);
      this.pose(ear, dark, 0, 0.363, 0, 0.026, 0.038, 0.02);
    }
    const ripple = this.pose(pack, 0xccebec, 0, 0.464, 1.33, 1, 1, 1, this.rim);
    ripple.rotation.x = Math.PI / 2;
    return { nose, ripple };
  }

  private drink(time: number) {
    const dip = (1 + Math.sin(time * 1.27)) * 0.5;
    this.neck.rotation.x = 0.801 - 0.99 * (1 - dip) ** 2;
    this.tail.rotation.z = 0.37 * Math.sin(time * 2.25);
    this.ears.forEach((e, i) => {
      e.rotation.z = (i ? 1 : -1) * (0.321 + 0.105 * Math.sin(time * 3 + i * 4));
      e.rotation.x = -0.31 - 0.42 * dip;
    });
    for (const eye of this.eyes)
      eye.scale.y = 0.038 * (1 - 0.91 * Math.max(0, Math.sin(time * 2.7)) ** 95);
    const y = this.muzzle.getWorldPosition(this.axis).y - this.donkey.position.y;
    this.readings.muzzleHeight = y;
    const radius = 0.001 + 0.206 * Math.max(0, 1 - (y - 0.59) * 11);
    this.ripple.scale.set(radius, radius, 0.027);
  }

  private balconyRug() {
    const p = this.course.place(3432, -10.21, this.p);
    this.rail.position.set(p.x, p.y + 4.32, p.z);
    this.rail.rotation.y = p.heading;
    // Segments hinge from the one above. The hem billows while both top
    // corners remain pinned to the horizontal balcony rail.
    let parent = this.rail;
    for (let i = 0; i < 11; i++) {
      const fold = new Group();
      fold.position.y = i ? -0.146 : 0;
      parent.add(fold);
      this.rug.push(fold);
      this.pose(
        fold,
        [1, 9].includes(i) ? 0xf3a622 : 0xb81432,
        0,
        -0.073,
        0,
        0.034,
        0.153,
        2.18,
        this.box,
      );
      for (const z of [-0.91, 0.91])
        this.pose(fold, 0xf0bd50, 0.02, -0.073, z, 0.008, 0.153, 0.07, this.box);
      if (i === 10)
        for (let j = -10; j <= 10; j++)
          this.pose(fold, 0xefbe60, 0, -0.201, j * 0.103, 0.017, 0.142, 0.017, this.canopy);
      parent = fold;
    }
  }
  private paint(color: number) {
    let material = this.colors.get(color);
    if (!material) {
      material = new MeshBasicMaterial({ color, side: DoubleSide });
      this.colors.set(color, material);
    }
    return material;
  }
  private part(
    group: Group,
    geometry: BufferGeometry,
    color: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
  ) {
    const mesh = new Mesh(geometry, this.paint(color));
    mesh.scale.set(w, h, d);
    mesh.position.set(x, y, z);
    group.add(mesh);
    return mesh;
  }
  private constructor(
    private readonly course: Course,
    private readonly textures: Texture[],
  ) {
    for (const [i, t] of textures.entries()) {
      t.flipY = false;
      t.colorSpace = SRGBColorSpace;
      if (i >= 2 && i <= 6) {
        t.wrapS = t.wrapT = RepeatWrapping;
        t.anisotropy = 4;
      }
    }
    const m = this.materials;
    m.IberianTrees.map = textures[0]!;
    m.PuebloFacades.map = textures[1]!;
    m.RondaMasonry.map = textures[2]!;
    m.PuenteElevation.map = textures[7]!;
    m.TajoCliff.map = textures[3]!;
    m.SierraCrag.map = m.ZaharaRock.map = textures[4]!;
    m.OliveEarth.vertexColors = true;
    m.OliveEarth.map = textures[5]!;
    m.VillageSetts.map = textures[6]!;
    m.SierraRoad.colorNode = vertexColor().rgb.mul(
      sin(positionWorld.x.mul(72).add(positionWorld.z.mul(89)))
        .mul(0.035)
        .add(0.966),
    );
    const ripples = sin(positionWorld.z.mul(2.97).add(sin(positionWorld.x.mul(0.87)).mul(2.4)))
      .add(sin(positionWorld.x.mul(2.1).add(positionWorld.z.mul(5.3))))
      .smoothstep(0.4, 1.67);
    m.ZaharaWater.colorNode = vertexColor().rgb.mul(ripples.mul(0.24).add(0.87));
    this.part(this.boat, this.oval, 0xeee6ce, 0, 0.06, 0, 1.08, 0.46, 3.24);
    this.part(this.boat, this.box, 0x8b715b, 0, 0.33, 0, 1.32, 0.16, 3.58);
    for (const z of [-1.06, 0.9])
      for (const x of [-0.58, 0.58])
        this.part(this.boat, this.canopy, 0x475450, x, 0.97, z, 0.035, 1.36, 0.035);
    this.part(this.boat, this.box, 0xd7ae60, 0, 1.66, -0.1, 1.57, 0.17, 2.7);
    this.part(this.boat, this.oval, 0x517f8d, 0, 0.73, 0.66, 0.28, 0.4, 0.25);
    this.part(this.boat, this.oval, 0xbd9a80, 0, 1.16, 0.66, 0.17, 0.21, 0.17);
    const wingPoints = [
      0, 0, 0, 1.1, 0.18, 0.29, 1.58, 0.09, 0.36, 1.39, 0.12, -0.03, 1.57, 0.06, -0.12, 1.3, 0.13,
      -0.25, 0.55, 0.12, -0.37, 0, 0.01, -0.3,
    ];
    this.wingShape.setAttribute('position', new Float32BufferAttribute(wingPoints, 3));
    this.wingShape.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7]);
    this.part(this.griffon, this.oval, 0x654d39, 0, 0, 0, 0.17, 0.13, 0.49);
    this.part(this.griffon, this.oval, 0xc6ac85, 0, 0.09, 0.45, 0.095, 0.11, 0.15);
    for (const side of [-1, 1])
      this.wings.push(
        this.part(this.griffon, this.wingShape, 0x564438, side * 0.08, 0, 0.08, side, 1, 1),
      );
    this.part(this.bell, this.bellCrown, 0x716443, 0, -0.44, 0, 1, 1, 1);
    this.part(this.bell, this.bellRim, 0x756746, 0, -1.1, 0, 1, 1, 1);
    this.part(this.bell, this.oval, 0x423e35, 0, -1.44, 0, 0.14, 0.28, 0.14);
    this.part(this.holder, this.box, 0x6e5541, 0, 0.12, 0, 3.6, 0.23, 0.22);
    this.holder.add(this.bell);
    const t = course.place(20944, -13.3, this.p);
    this.holder.position.set(t.x, t.y + 18.6, t.z);
    this.holder.rotation.y = t.heading;
    const { nose, ripple } = this.millYard();
    this.muzzle = nose;
    this.ripple = ripple;
    this.balconyRug();
    this.actors.add(this.donkey, this.rail);
    this.batchParts();
    this.root.add(this.boat, this.griffon, this.holder);
  }
  update(metres: number, time: number) {
    this.readings.pueblosStation = metres;
    this.readings.boatTravel = this.readings.griffonFlight = this.readings.bellAngle = null;
    this.readings.muzzleHeight = this.readings.clothEdge = null;
    this.donkey.visible = Math.abs(metres - 88) < 76;
    this.rail.visible = Math.abs(metres - 3432) < 86;
    if (this.donkey.visible) this.drink(time);
    if (this.rail.visible) {
      this.rug.forEach(
        (fold, j) =>
          (fold.rotation.z = (j ? 0.019 : 0.055) + 0.063 * Math.sin(2.95 * time - j * 0.17)),
      );
      this.readings.clothEdge = this.rug[this.rug.length - 1]!.getWorldPosition(this.axis).x;
    }
    this.drawVisitors();
    this.boat.visible = Math.abs(metres - 6245) < 230;
    if (this.boat.visible) {
      const angle = time * 0.072;
      const p = this.course.place(6264 + 12 * Math.sin(angle), -69 - 5 * Math.cos(angle), this.p);
      this.boat.position.set(p.x, 472.25 + 0.046 * Math.sin(time * 1.3), p.z);
      this.boat.rotation.y = p.heading + angle;
      this.readings.boatTravel = this.boat.position.x;
    }
    this.griffon.visible = Math.abs(metres - 15540) < 180;
    if (this.griffon.visible) {
      const angle = time * 0.18;
      const p = this.course.place(15497 + 9 * Math.sin(angle), 14 + 5 * Math.cos(angle), this.p);
      this.griffon.position.set(p.x, p.y + 2.4 + 1.46 * Math.sin(angle * 0.85), p.z);
      this.griffon.rotation.y = p.heading + angle;
      for (const [i, wing] of this.wings.entries())
        wing.rotation.z = (i ? 1 : -1) * (0.12 + 0.17 * Math.sin(time * 2.3));
      this.readings.griffonFlight = this.griffon.position.x;
    }
    this.holder.visible = Math.abs(metres - 20944) < 170;
    if (this.holder.visible) {
      this.bell.rotation.x = 0.47 * Math.sin(time * 2.07);
      this.readings.bellAngle = this.bell.rotation.x;
    }
  }
  sightline(metres: number, camera: Vector3, ahead: CoursePlace) {
    const view = views.find((v) => Math.abs(metres - v[0]) < 71);
    if (!view) return;
    // Carry the focus point forward on exit so a nearby landmark does
    // not pull the camera around behind the rider as the bearing closes.
    const past = Math.max(0, metres - view[0]);
    const carry = (past * past) / (past + 1.5);
    const u = Math.min(1, (71 - Math.abs(metres - view[0])) / 52, Math.max(0, 1 - past / 55));
    const f = u * u * (3 - 2 * u);
    const r = this.course.place(metres, 0, this.p),
      t = this.course.place(view[1], view[2], this.q);
    t.x -= Math.sin(r.heading) * carry;
    t.z -= Math.cos(r.heading) * carry;
    if (view[0] === 3420) {
      // The keep rises above the white village on the 51 m limestone crag.
      landmarkView(camera, ahead, r, t, f, 7.17, 0.04, false);
    } else {
      aimAtLandmark(camera, ahead, r, t, f, view[3], 2.3, 5, 18);
    }
  }
  report() {
    return this.readings;
  }
  dispose() {
    this.root.clear();
    for (const x of [
      this.rim,
      this.cloth,
      ...this.batches.map(({ mesh }) => mesh),
      this.oval,
      this.box,
      this.wingShape,
      this.canopy,
      this.bellRim,
      this.bellCrown,
      ...this.colors.values(),
      ...Object.values(this.materials),
      ...this.textures,
    ])
      x.dispose();
  }
}
