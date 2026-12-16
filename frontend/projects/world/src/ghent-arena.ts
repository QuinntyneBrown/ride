import {
  type Object3D,
  AdditiveBlending,
  BufferGeometry,
  CanvasTexture,
  Color,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  PlaneGeometry,
  Quaternion,
  RepeatWrapping,
  SRGBColorSpace,
  SphereGeometry,
  LatheGeometry,
  Vector2,
  BoxGeometry,
  Vector3,
} from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Course } from './course';
import { caribanaCyclists } from './caribana-cyclists';

const LAP = 166;

function trackTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 2048;
  canvas.height = 512;
  const g = canvas.getContext('2d')!;
  let seed = 166;
  const dice = () => (seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296;
  const colours = [
    '#c6854c',
    '#c88c58',
    '#d59b63',
    '#e6af75',
    '#dda363',
    '#d19457',
    '#dba065',
    '#eab775',
  ];
  // Sixteen boards per 1.92 m. Put the same piece on both sides of a repeat boundary.
  for (let row = 0; row < 16; row++) {
    const y = 32 * row;
    const start = Math.floor(300 * dice());
    let x = start;
    while (x < start + 2048) {
      const width = Math.min(start + 2048 - x, Math.floor(406 + 740 * dice()));
      g.fillStyle = colours[Math.floor(dice() * colours.length)]!;
      for (const offset of [0, -2048]) g.fillRect(x + offset, y, width, 32);
      g.fillStyle = 'rgba(68,38,21,0.51)';
      for (const offset of [0, -2048]) {
        g.fillRect(x + offset, y, 1.7, 32);
        for (const u of [-6, 6])
          for (const h of [7, 24]) g.fillRect(x + offset + u, y + h, 2.1, 2.1);
      }
      x += width;
    }
    g.fillStyle = 'rgba(53,34,25,0.43)';
    g.fillRect(0, y, 2048, 1.15);
    g.fillStyle = 'rgba(255,232,186,0.43)';
    g.fillRect(0, y + 1, 2048, 0.92);
    for (let i = 0; i < 150; i++) {
      const sx = dice() * 2048,
        sy = y + 3 + 27 * dice(),
        len = 80 + 137 * dice();
      g.lineWidth = 0.5 + 1.2 * dice();
      g.strokeStyle = i % 3 ? 'rgba(81,39,20,0.14)' : 'rgba(255,234,177,0.24)';
      g.beginPath();
      g.moveTo(sx, sy);
      g.quadraticCurveTo(sx + len * 0.43, sy - 2.5 + 5 * dice(), sx + len, sy + 0.4);
      g.stroke();
    }
  }
  for (let j = 0; j < 70; j++) {
    const x = dice() * 1940,
      y = dice() * 512;
    const length = 19 + 116 * dice();
    const skid = g.createLinearGradient(x, y, x + length, y);
    skid.addColorStop(0, 'rgba(32,21,19,0)');
    skid.addColorStop(0.67, 'rgba(32,21,19,' + (0.04 + 0.21 * dice()) + ')');
    skid.addColorStop(1, 'rgba(32,21,19,0)');
    g.strokeStyle = skid;
    g.lineWidth = 1 + 5 * dice();
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + length, y + dice() * 18 - 9);
    g.stroke();
  }
  const wood = new CanvasTexture(canvas);
  wood.colorSpace = SRGBColorSpace;
  wood.wrapS = wood.wrapT = RepeatWrapping;
  wood.anisotropy = 8;
  return wood;
}

// Use the same texture for all the wood. Bake the pools of light cast by the ceiling grid on the boards.
function lightBoards(mesh: Mesh) {
  const vertices = mesh.geometry.getAttribute('position'),
    uv = mesh.geometry.getAttribute('uv');
  const colours = [];
  for (let i = 0; i < vertices.count; i++) {
    const d = (uv.getX(i) * LAP) / 14;
    // Blender's glTF export reverses the vertical texture coordinate.
    const lane = (1 - uv.getY(i)) * 1.92;
    const reflection = 0.5 + 0.5 * Math.cos((d * 2 * Math.PI * 20) / LAP + lane * 0.56);
    const outer = Math.max(0, lane - 4.1);
    const light = 0.82 + 0.49 * reflection ** 4 - 0.153 * outer ** 2;
    colours.push(light, light * 0.98, light * 0.94);
  }
  mesh.geometry.setAttribute('color', new Float32BufferAttribute(colours, 3));
}

// Each team catches twice a cycle. Vary both riders' speeds about a shared average
// so the relief rider can accelerate past without ever backing up on the track.
function madison(time: number, i: number, point: { distance: number; lane: number }) {
  const partner = i % 2,
    team = Math.floor(i / 2);
  const phase = time * 0.42 + team * 2;
  const wave = Math.sin(phase),
    lead = Math.cos(phase);
  const gap = lead * (0.22 + 12.6 * wave * wave);
  const distance = time * 9 + team * 83 + 17 + (partner - 0.5) * gap;
  const outside = lead > 0 ? 1 : 0;
  const catching = 1.32 + (partner === outside ? 0.72 : 0);
  const resting = 1.32 + ((wave > 0 ? 0 : 1) === partner ? 2.95 : 0);
  // Wait for a bike length of clearance before changing lanes.
  const t = Math.min(1, Math.max(0, (Math.abs(wave) - 0.45) / 0.47));
  point.distance = distance;
  point.lane = catching + (resting - catching) * t * t * (3 - 2 * t);
  return point;
}

export async function ghentArena(course: Course, low: boolean, map: Object3D) {
  const group = new Group();
  const resources: { dispose(): void }[] = [];
  function own<T extends { dispose(): void }>(item: T): T {
    resources.push(item);
    return item;
  }
  const plain = own(new MeshLambertMaterial({ vertexColors: true }));
  const kit = own(await caribanaCyclists(plain, low));
  function ribbon(
    lane: number,
    lift: number,
    height: number,
    repeats: number,
    material: MeshBasicMaterial,
    baseLane = 5.8,
  ) {
    const positions: number[] = [],
      uv: number[] = [],
      indices: number[] = [];
    for (let d = 0; d <= LAP; d++) {
      const edge = course.place(d, baseLane),
        outer = course.place(d, lane);
      positions.push(outer.x, edge.y + lift, outer.z, outer.x, edge.y + lift + height, outer.z);
      uv.push((-d * repeats) / LAP, 0, (-d * repeats) / LAP, 1);
      if (d < LAP) {
        const n = d * 2;
        indices.push(n, n + 1, n + 2, n + 2, n + 1, n + 3);
      }
    }
    const geometry = own(new BufferGeometry());
    geometry.setAttribute('position', new Float32BufferAttribute(positions, 3));
    geometry.setAttribute('uv', new Float32BufferAttribute(uv, 2));
    geometry.setIndex(indices);
    group.add(new Mesh(geometry, material));
  }
  const boards = map.getObjectByName('VelodromeTimber') as Mesh;
  for (const material of [boards.material].flat()) material.dispose();
  lightBoards(boards);
  boards.material = own(
    new MeshBasicMaterial({ map: own(trackTexture()), side: DoubleSide, vertexColors: true }),
  );
  ribbon(
    -2.6,
    0.135,
    0.87,
    1,
    own(
      new MeshBasicMaterial({
        color: 0x91c5db,
        side: DoubleSide,
        transparent: true,
        depthWrite: false,
        opacity: 0.15,
        forceSinglePass: true,
      }),
    ),
    -0.69,
  );
  const sectors = document.createElement('canvas');
  sectors.width = 1280;
  sectors.height = 96;
  const lettering = sectors.getContext('2d')!;
  lettering.fillStyle = '#15374d';
  lettering.fillRect(0, 0, 1280, 96);
  lettering.fillStyle = '#ffedb5';
  lettering.textAlign = 'center';
  lettering.font = 'bold 64px system-ui';
  const labels = [2, 5, 8, 11, 14].map((sector, i) => {
    lettering.fillText('VAK ' + String.fromCharCode(65 + sector), 256 * i + 128, 70);
    const station = (sector * LAP) / 16 + 1.55;
    const at = course.place(station, 9.67);
    const plate = new PlaneGeometry(1.66, 0.63);
    const coord = plate.getAttribute('uv');
    for (let j = 0; j < coord.count; j++) coord.setX(j, (coord.getX(j) + i) / 5);
    return plate
      .rotateY(at.heading - Math.PI / 2)
      .translate(at.x, course.place(station, 5.8).y + 4.55, at.z);
  });
  const ink = own(new CanvasTexture(sectors));
  ink.colorSpace = SRGBColorSpace;
  group.add(new Mesh(own(mergeGeometries(labels)), own(new MeshBasicMaterial({ map: ink }))));
  for (const label of labels) label.dispose();
  // Print each rail panel once, including its frame, and wrap the continuous strip.
  const ad = document.createElement('canvas');
  ad.width = 4096;
  ad.height = 128;
  const signs = ad.getContext('2d')!;
  const markings = [
    ['GENT • ZESDAAGSE', '#991824', '#fff2de'],
    ['KUIPKE', '#f7efd7', '#112e49'],
    ['166  FIETSEN', '#0d6460', '#eff9fa'],
    ['VELO CLUB', '#142a46', '#ecc056'],
    ['GENT', '#1551a0', '#ffffff'],
    ['PISTE  •  166', '#ffca2f', '#18141b'],
    ['DE KOERS', '#e9e4d3', '#981a2c'],
    ['ZESDAAGSE', '#911931', '#fff3e0'],
  ] as const;
  for (const [i, [name, ground, ink]] of markings.entries()) {
    signs.save();
    signs.translate(i * 512, 0);
    signs.fillStyle = ground;
    signs.fillRect(0, 0, 512, 128);
    signs.fillStyle = ink;
    signs.textAlign = 'center';
    signs.font = i % 2 ? 'italic 900 68px system-ui' : 'bold 63px system-ui';
    if (i === 2 || i === 6) {
      signs.lineWidth = 7;
      signs.strokeStyle = ink;
      for (let n = 0; n < 2; n++) {
        signs.beginPath();
        signs.arc(60 + n * 24, 64, 29, 0, Math.PI * 2);
        signs.stroke();
      }
      signs.fillText(name, 299, 86, 354);
    } else {
      signs.fillText(name, 256, 86, 456);
      if (i === 4 || i === 1 || i === 3) {
        for (let n = 0; n < 3; n++) {
          signs.fillRect(13 + 13 * n, 25, 9, 78);
          signs.fillRect(490 - 13 * n, 25, 9, 78);
        }
      }
    }
    const fade = signs.createLinearGradient(0, 0, 0, 128);
    fade.addColorStop(0, '#0b11244a');
    fade.addColorStop(0.18, '#05133b11');
    fade.addColorStop(0.61, '#fffde500');
    fade.addColorStop(1, '#02052240');
    signs.fillStyle = fade;
    signs.fillRect(0, 0, 512, 128);
    signs.fillStyle = '#0c111f99';
    signs.fillRect(0, 0, 3, 128);
    for (const x of [9, 503]) for (const y of [10, 118]) signs.fillRect(x, y, 3.5, 3.5);
    signs.restore();
  }
  const advert = own(new CanvasTexture(ad));
  advert.colorSpace = SRGBColorSpace;
  advert.wrapS = RepeatWrapping;
  advert.anisotropy = 4;
  ribbon(5.75, 0.095, 0.96, 5, own(new MeshBasicMaterial({ map: advert, side: DoubleSide })));

  // One batch of four-lamp banks. Keep the warm glass clear of the black steel housings.
  const glow = document.createElement('canvas');
  glow.width = 512;
  glow.height = 192;
  const bulbs = glow.getContext('2d')!;
  bulbs.save();
  bulbs.scale(1.86, 1);
  const halo = bulbs.createRadialGradient(138, 96, 2, 138, 96, 92);
  halo.addColorStop(0, 'rgba(255,242,185,0.45)');
  halo.addColorStop(0.61, 'rgba(255,222,148,0.10)');
  halo.addColorStop(1, 'rgba(255,194,99,0)');
  bulbs.fillStyle = halo;
  bulbs.fillRect(0, 0, 276, 192);
  bulbs.restore();
  bulbs.shadowColor = '#ffce66';
  bulbs.shadowBlur = 25;
  bulbs.fillStyle = '#fffce5';
  for (let i = 0; i < 4; i++) bulbs.fillRect(128 + 67 * i, 62, 56, 68);
  const lamps: PlaneGeometry[] = [];
  for (let x = -28; x <= 28; x += 4) {
    for (const side of [-1, 1]) {
      lamps.push(
        new PlaneGeometry(5.51, 2.07).rotateX(-Math.PI / 2).translate(x, 11.046, side * 14),
      );
    }
  }
  // Both end banks throw light down onto the bend, in front of the curtains.
  for (const side of [-1, 1]) {
    for (const z of [-17, -10, 10, 17]) {
      lamps.push(
        new PlaneGeometry(5.51, 2.07)
          .rotateX(Math.PI / 4)
          .rotateY((-side * Math.PI) / 2)
          .translate(side * 30.88, 13.58, z),
      );
    }
  }
  const bloom = own(new CanvasTexture(glow));
  bloom.colorSpace = SRGBColorSpace;
  group.add(
    new Mesh(
      own(mergeGeometries(lamps)),
      own(
        new MeshBasicMaterial({
          map: bloom,
          side: DoubleSide,
          transparent: true,
          depthWrite: false,
          blending: AdditiveBlending,
          forceSinglePass: true,
        }),
      ),
    ),
  );
  for (const lamp of lamps) lamp.dispose();

  const face = document.createElement('canvas');
  face.width = 512;
  face.height = 256;
  const ctx = face.getContext('2d')!;
  const display = own(new CanvasTexture(face));
  display.colorSpace = SRGBColorSpace;
  // The two suspended screens and the home straight counter share the same live canvas.
  const displayMaterial = own(new MeshBasicMaterial({ map: display }));
  const fittings: BufferGeometry[] = [];
  const box = own(new BoxGeometry());
  const post = own(new CylinderGeometry(0.5, 0.5, 1, 10));
  const ball = own(new SphereGeometry(0.5, 10, 7));
  const jacket = own(new CylinderGeometry(0.5, 0.35, 1, 9));
  function fit(
    shape: BufferGeometry,
    colour: number,
    x: number,
    y: number,
    z: number,
    w: number,
    h: number,
    d: number,
    turn = 0,
    tilt = 0,
  ) {
    const geometry = shape.clone().scale(w, h, d).rotateX(tilt).rotateY(turn).translate(x, y, z);
    const count = geometry.getAttribute('position').count;
    const rgb = new Float32Array(count * 3);
    const tint = new Color(colour);
    for (let j = 0; j < count; j++) tint.toArray(rgb, j * 3);
    geometry.setAttribute('color', new Float32BufferAttribute(rgb, 3));
    fittings.push(geometry);
  }
  const dark = 0x24262f;
  function screen(x: number, y: number, z: number, width: number, turn: number) {
    const panel = new Mesh(own(new PlaneGeometry(width, width / 2)), displayMaterial);
    panel.rotation.y = turn;
    panel.position.set(x + 0.14 * Math.sin(turn), y, z + 0.14 * Math.cos(turn));
    group.add(panel);
    fit(box, dark, x, y, z, width + 0.17, width / 2 + 0.17, 0.22, turn);
  }
  for (const side of [-1, 1]) {
    screen(side * 38, 12.76, 0, 7.8, (-side * Math.PI) / 2);
    for (const end of [-1, 1]) {
      fit(post, dark, side * 38, 15.17, end * 2.85, 0.095, 1, 0.095);
      fit(box, 0xb41f23, side * 38, 12.76, end * 4.76, 0.09, 4.05, 1.28);
      for (let j = 0; j < 3; j++)
        fit(box, 0xffead6, side * 37.94, 11.26 + j * 0.34, end * 4.76, 0.044, 0.13, 1.28, 0, 0.21);
    }
  }
  screen(6.55, 3.36, 11.07, 2.65, -1.39);
  fit(post, dark, 6.55, 1.06, 11.07, 0.12, 3.26, 0.12);
  const brass = 0xd3943b;
  fit(post, dark, 2.83, 0.97, 11, 0.11, 3.08, 0.11);
  for (let j = 0; j < 10; j++) {
    const angle = ((j + 0.5) * Math.PI) / 10;
    fit(
      post,
      dark,
      2.83,
      2.5 + 0.53 * Math.sin(angle),
      11.53 - 0.53 * Math.cos(angle),
      0.09,
      0.19,
      0.09,
      0,
      angle,
    );
  }
  const bell = new Group();
  bell.position.set(2.83, 2.5, 12.06);
  group.add(bell);
  const bronze = own(
    new MeshLambertMaterial({ color: brass, emissive: 0x4c2b0d, side: DoubleSide }),
  );
  const cup = new Mesh(
    own(
      new LatheGeometry(
        [
          [0, 0],
          [0.066, -0.01],
          [0.068, -0.068],
          [0.135, -0.084],
          [0.162, -0.18],
          [0.18, -0.275],
          [0.213, -0.33],
          [0.271, -0.36],
          [0.27, -0.39],
          [0.24, -0.398],
          [0.139, -0.276],
        ].map(([radius, h]) => new Vector2(radius, h)),
        24,
      ),
    ),
    bronze,
  );
  bell.add(cup);
  const clapper = new Mesh(ball, own(new MeshLambertMaterial({ color: 0x563820 })));
  clapper.scale.set(0.12, 0.25, 0.12);
  clapper.position.y = -0.35;
  bell.add(clapper);

  // Waving spectators at the rail. Each arm pivots from its own shoulder.
  const clothing = [0xcb3027, 0x293c56, 0xd99a26, 0x30657b, 0x533c5e];
  const skins = [0xc18c69, 0xf0ba92, 0x854e38, 0xf2cea8];
  const armShape = own(new CylinderGeometry(0.062, 0.082, 0.41, 8));
  const fans = Array.from({ length: 10 }, (_, i) => {
    const x = -10.5 + 0.79 * i,
      y = 0.72 + 0.138 * Math.sin(i * 1.75),
      z = 11.48 + 0.12 * Math.sin(i * 2.44);
    const skin = skins[i % skins.length]!,
      coat = clothing[i % clothing.length]!;
    const side = i % 2 ? 1 : -1;
    for (const leg of [-1, 1])
      fit(post, dark, x + leg * 0.091, (y - 1.19) / 2, z, 0.16, y - 0.04, 0.17);
    fit(jacket, coat, x, y - 0.29, z, 0.46, 0.71, 0.34);
    fit(ball, skin, x, y + 0.19, z + 0.035, 0.286, 0.355, 0.29);
    fit(ball, i % 3 === 1 ? 0x7a4a29 : dark, x, y + 0.277, z, 0.31, 0.24, 0.314);
    fit(post, coat, x - side * 0.212, y - 0.134, z + 0.071, 0.163, 0.38, 0.15, 0, -0.44);
    fit(post, skin, x - side * 0.212, y - 0.369, z + 0.206, 0.119, 0.28, 0.123, 0, -0.65);
    for (const sign of [-1, 1]) {
      fit(ball, dark, x + 0.048 * sign, y + 0.21, z + 0.166, 0.033, 0.021, 0.021);
      fit(ball, skin, x + 0.13 * sign, y + 0.166, z + 0.036, 0.048, 0.078, 0.056);
      fit(box, dark, x + 0.091 * sign, -0.533, z + 0.047, 0.161, 0.084, 0.26);
    }
    fit(ball, skin, x, y + 0.171, z + 0.177, 0.05, 0.065, 0.042);
    fit(ball, dark, x, y + 0.122, z + 0.164, 0.064, 0.018, 0.018);
    if (i % 3 === 0) {
      fit(post, 0x1e86b6, x, y + 0.326, z + 0.018, 0.32, 0.12, 0.32);
      fit(ball, 0x39a5ca, x, y + 0.279, z + 0.206, 0.268, 0.039, 0.172, 0, -0.16);
    }
    const cheer = new Group();
    cheer.position.set(x + side * 0.207, y, z);
    group.add(cheer);
    const sleeve = new Mesh(armShape, own(new MeshLambertMaterial({ color: coat })));
    sleeve.position.y = 0.18;
    cheer.add(sleeve);
    const hand = new Mesh(ball, own(new MeshLambertMaterial({ color: skin })));
    hand.scale.set(0.143, 0.213, 0.121);
    hand.position.y = 0.454;
    cheer.add(hand);
    return { cheer, hand, side };
  });
  group.add(new Mesh(own(mergeGeometries(fittings)), plain));
  for (const part of fittings) part.dispose();
  const jerseys = [0xe9392b, 0xe9392b, 0x217cd3, 0x217cd3];
  const riders = jerseys.map((colour, i) => {
    const cyclist = kit.make(new Color(colour), Math.floor(i / 2) + 11);
    group.add(cyclist.group);
    return cyclist;
  });
  // GLTFLoader sanitizes periods in the Blender bone names. Move the actual gloved hands.
  function riderArm(rider: (typeof riders)[number], side: 'R' | 'L') {
    const upper = rider.group.getObjectByName('upperarm' + side)!;
    const elbow = rider.group.getObjectByName('forearm' + side)!;
    const wrist = rider.group.getObjectByName('hand' + side)!;
    return { upper, elbow, wrist, joints: [elbow, upper] };
  }
  const arms = riders.map((rider) => ({ right: riderArm(rider, 'R'), left: riderArm(rider, 'L') }));

  const target = new Vector3(),
    other = new Vector3(),
    centre = new Vector3(),
    current = new Vector3(),
    desired = new Vector3(),
    parentRotation = new Quaternion(),
    delta = new Quaternion();
  function reach(arm: ReturnType<typeof riderArm>, point: Vector3, weight: number) {
    for (let pass = 0; pass < 4; pass++) {
      for (const joint of arm.joints) {
        joint.getWorldPosition(centre);
        arm.wrist.getWorldPosition(current).sub(centre).normalize();
        desired.copy(point).sub(centre).normalize();
        joint.parent!.getWorldQuaternion(parentRotation).invert();
        current.applyQuaternion(parentRotation);
        desired.applyQuaternion(parentRotation);
        delta.setFromUnitVectors(current, desired);
        delta.slerp(identity, 1 - weight);
        joint.quaternion.premultiply(delta);
      }
    }
  }
  const identity = new Quaternion();
  // Broad light above the track leaves two short, soft shadows under each bicycle.
  const shade = document.createElement('canvas');
  shade.width = 128;
  shade.height = 256;
  const pen = shade.getContext('2d')!;
  function contact(x: number, y: number, w: number, h: number, strength: number) {
    pen.save();
    pen.translate(x, y);
    pen.scale(w, h);
    const gradient = pen.createRadialGradient(0, 0, 0, 0, 0, 1);
    gradient.addColorStop(0, 'rgba(30,15,10,' + strength + ')');
    gradient.addColorStop(1, 'rgba(30,15,10,0)');
    pen.fillStyle = gradient;
    pen.fillRect(-1, -1, 2, 2);
    pen.restore();
  }
  contact(64, 128, 64, 125, 0.38);
  for (const y of [62, 194]) contact(64, y, 18, 46, 0.86);
  const shadow = own(
    new MeshBasicMaterial({
      map: own(new CanvasTexture(shade)),
      transparent: true,
      depthWrite: false,
      side: DoubleSide,
      forceSinglePass: true,
    }),
  );
  const plane = own(new PlaneGeometry(0.83, 2).rotateX(-Math.PI / 2));
  const contactPatches = riders.map(() => {
    const patch = new Mesh(plane, shadow);
    group.add(patch);
    return patch;
  });
  const lanes = [0, 0, 0, 0];
  const places = riders.map(() => course.place(0));
  const position = { distance: 0, lane: 0 },
    entry = { ...position },
    exit = { ...position };
  const before = course.place(0),
    after = course.place(0);
  let displayLap = 0;
  const state = {
    kuipkeFirstMetres: 0,
    kuipkeSecondMetres: 0,
    kuipkeBell: 0,
    kuipkeFanHand: 0,
    kuipkeScreenLap: 0,
    relayPosition: 0,
    spectatorHeight: 0,
    displayLap: 0,
    riddenMetres: 0,
    handGap: 10,
    restingLaneDifference: 0,
  };
  function update(time: number, metres: number) {
    state.riddenMetres = metres;
    const lap = Math.floor(metres / LAP) + 1;
    if (lap !== displayLap) {
      displayLap = lap;
      state.displayLap = lap;
      state.kuipkeScreenLap = lap;
      ctx.fillStyle = '#08171d';
      ctx.fillRect(0, 0, 512, 256);
      ctx.fillStyle = '#b71c28';
      ctx.fillRect(0, 0, 512, 66);
      ctx.fillStyle = '#efb845';
      ctx.fillRect(0, 66, 512, 4);
      ctx.textAlign = 'center';
      ctx.fillStyle = '#efe0aa';
      ctx.font = 'bold 40px system-ui';
      ctx.fillText('GENT  •  RONDE', 256, 48);
      ctx.fillStyle = '#ffb540';
      ctx.font = 'bold 172px monospace';
      ctx.fillText(String(lap).padStart(2, '0'), 256, 225);
      display.needsUpdate = true;
    }
    bell.rotation.x = metres >= course.length - LAP ? 0.45 * Math.sin(5 * time) : 0;
    state.kuipkeBell = bell.rotation.x;
    fans.forEach(({ cheer, side }, i) => {
      cheer.rotation.x = 0.46 + 0.35 * Math.sin(3.62 * time + i);
      cheer.rotation.z = -side * (0.62 + 0.48 * Math.sin(3 * time + i * 2.1));
    });
    state.spectatorHeight = fans[0]!.hand.getWorldPosition(current).y;
    state.kuipkeFanHand = fans[8]!.hand.getWorldPosition(current).y;
    kit.roll(time * 9);
    riders.forEach((cyclist, i) => {
      const { distance, lane } = madison(time, i, position);
      lanes[i] = lane;
      const at = course.place(distance % LAP, lane, places[i]!);
      // Steer along the actual path up and down the banking.
      const from = madison(time - 0.025, i, entry),
        to = madison(time + 0.025, i, exit);
      course.place(from.distance % LAP, from.lane, before);
      course.place(to.distance % LAP, to.lane, after);
      const dx = after.x - before.x,
        dz = after.z - before.z;
      const pitch = Math.atan2(after.y - before.y, Math.hypot(dx, dz));
      cyclist.group.position.set(at.x, at.y + 0.015, at.z);
      cyclist.group.rotation.set(pitch, Math.atan2(-dx, -dz), at.bank ?? 0, 'YXZ');
      cyclist.pose(time * 6.8 + i, at.bank ?? 0);
      const patch = contactPatches[i]!;
      patch.rotation.copy(cyclist.group.rotation);
      patch.position.set(at.x, at.y + 0.064, at.z);
      if (i === 0) {
        state.relayPosition = at.x;
        state.kuipkeFirstMetres = distance;
      } else if (i === 1) state.kuipkeSecondMetres = distance;
    });
    state.restingLaneDifference = lanes[1]! - lanes[0]!;
    state.handGap = 10;
    for (let team = 0; team < 2; team++) {
      const phase = time * 0.42 + team * 2;
      const amount = Math.min(1, Math.max(0, (0.22 - Math.abs(Math.sin(phase))) / 0.137));
      if (amount === 0) continue;
      const lower = Math.cos(phase) > 0 ? 0 : 1;
      const inside = arms[team * 2 + lower]!.right;
      const outside = arms[team * 2 + 1 - lower]!.left;
      inside.upper.getWorldPosition(target);
      outside.upper.getWorldPosition(other);
      target.lerp(other, 0.5);
      target.y -= 0.19;
      reach(inside, target, amount);
      reach(outside, target, amount);
      inside.wrist.getWorldPosition(current);
      outside.wrist.getWorldPosition(desired);
      state.handGap = Math.min(state.handGap, current.distanceTo(desired));
    }
  }
  update(0, 0);
  return {
    group,
    state,
    update,
    dispose: () => {
      group.removeFromParent();
      for (const r of resources) r.dispose();
    },
  };
}
