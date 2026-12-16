/** A small set of moving joints at each stop. Merge the fixed parts of each
 * joint once and use the ride clock for all posing, including pause and seek. */
import {
  BoxGeometry,
  BufferGeometry,
  PlaneGeometry,
  Color,
  CylinderGeometry,
  DoubleSide,
  Float32BufferAttribute,
  Group,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  Quaternion,
  SphereGeometry,
  Vector3,
} from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Course } from './course';
import { canvasTexture } from './world-kit';

type Point = [number, number, number];
const UP = new Vector3(0, 1, 0);
class Model {
  private readonly parts: BufferGeometry[] = [];
  private add(geometry: BufferGeometry, tint: number) {
    const input = geometry.index ? geometry.toNonIndexed() : geometry;
    if (input !== geometry) geometry.dispose();
    input.deleteAttribute('uv');
    const count = input.getAttribute('position').count;
    const shade = new Color(tint),
      colours = new Float32Array(3 * count);
    for (let i = 0; i < count; i++) shade.toArray(colours, i * 3);
    input.setAttribute('color', new Float32BufferAttribute(colours, 3));
    this.parts.push(input);
  }
  oval(tint: number, centre: Point, radii: Point, turn = 0, bank = 0) {
    this.add(
      new SphereGeometry(1, 9, 6)
        .scale(...radii)
        .rotateZ(turn)
        .rotateX(bank)
        .translate(...centre),
      tint,
    );
  }
  wheel(tint: number, x: number, r: number, width: number) {
    this.add(new CylinderGeometry(r, r, width, 24).rotateZ(Math.PI / 2).translate(x, 0, 0), tint);
  }
  quad(tint: number, a: Point, b: Point, c: Point, d: Point) {
    const surface = new BufferGeometry();
    surface.setAttribute(
      'position',
      new Float32BufferAttribute([...a, ...b, ...c, ...c, ...d, ...a], 3),
    );
    surface.computeVertexNormals();
    this.add(surface, tint);
  }
  block(tint: number, centre: Point, size: Point) {
    this.add(new BoxGeometry(...size).translate(...centre), tint);
  }
  beam(tint: number, a: Point, b: Point, r: number, end = r) {
    const start = new Vector3(...a),
      delta = new Vector3(...b).sub(start);
    const pole = new CylinderGeometry(end, r, delta.length(), 6);
    start.addScaledVector(delta, 0.5);
    pole.applyQuaternion(new Quaternion().setFromUnitVectors(UP, delta.normalize()));
    this.add(pole.translate(start.x, start.y, start.z), tint);
  }
  build(material: MeshLambertMaterial) {
    const geometry = mergeGeometries(this.parts);
    this.parts.forEach((p) => p.dispose());
    this.parts.length = 0;
    return new Mesh(geometry, material);
  }
}

function branch(parent: Group, x = 0, y = 0, z = 0) {
  const joint = new Group();
  joint.position.set(x, y, z);
  parent.add(joint);
  return joint;
}

const dark = 0x242738,
  ivory = 0xeee5c6,
  sun = 0xf3ae38,
  glass = 0x24566d,
  blue = 0x128493;

/** Local +Z faces the rider before the visitor turns to the monument. */
function visitor(parent: Group, paint: MeshLambertMaterial, role: 'visitor' | 'guide' | 'handler') {
  const m = new Model(),
    guide = role === 'guide',
    handler = role === 'handler';
  const skin = guide ? 0x975333 : handler ? 0x874e35 : 0xbb7859;
  const shirt = handler ? 0x236e92 : guide ? 0xe03f30 : sun;
  const jeans = guide ? 0x564639 : 0x26394c;
  for (const s of [-1, 1]) {
    const x = s * 0.127;
    m.oval(dark, [x, 0.063, 0.052], [0.102, 0.063, 0.168]);
    m.beam(jeans, [x, 0.08, 0], [x, 0.502, 0.03], 0.076, 0.103);
    m.beam(jeans, [x, 0.494, 0.026], [x, 0.916, -0.006], 0.1, 0.123);
    m.oval(skin, [s * 0.131, 1.674, 0.008], [0.033, 0.041, 0.034]);
  }
  m.oval(jeans, [0, 0.909, 0], [0.227, 0.161, 0.163]);
  m.oval(shirt, [0, 1.227, 0], [0.25, 0.349, 0.173]);
  m.beam(shirt, [-0.18, 1.396, 0], [0.18, 1.396, 0], 0.117);
  m.beam(skin, [0, 1.42, 0], [0, 1.601, 0.013], 0.087);
  m.oval(skin, [0, 1.663, 0.019], [0.139, 0.175, 0.142]);
  m.oval(0x42292a, [0, 1.737, -0.009], [0.145, 0.109, 0.146]);
  m.oval(skin, [0, 1.65, 0.153], [0.035, 0.037, 0.032]);
  m.beam(dark, [-0.125, 1.694, 0.115], [0.125, 1.694, 0.115], 0.017);
  for (const x of [-0.058, 0.058]) m.oval(dark, [x, 1.686, 0.149], [0.051, 0.034, 0.019]);
  if (handler) {
    // The lower fold hangs over the left shoulder.
    m.beam(blue, [0, 0.231, 0], [0, 1.335, 0], 0.329, 0.246);
    m.oval(ivory, [0, 1.794, 0], [0.18, 0.102, 0.193]);
    m.oval(0xc5b8a6, [0, 1.769, 0], [0.192, 0.043, 0.203]);
    m.beam(ivory, [-0.128, 1.783, -0.08], [-0.204, 1.262, 0.136], 0.051, 0.095);
  } else {
    m.oval(ivory, [0, 1.791, 0], [0.271, 0.029, 0.276]);
    m.beam(ivory, [0, 1.785, 0], [0, 1.921, 0.001], 0.171, 0.122);
    m.beam(guide ? dark : blue, [0, 1.802, 0], [0, 1.844, 0], 0.172, 0.16);
    for (const s of [-1, 1]) m.beam(dark, [0.092 * s, 1.469, 0.114], [0, 1.208, 0.177], 0.014);
    if (guide) {
      m.block(ivory, [0, 1.178, 0.174], [0.109, 0.131, 0.023]);
      m.block(blue, [0, 1.205, 0.188], [0.11, 0.026, 0.007]);
    } else {
      m.oval(0x88302a, [0, 1.232, -0.21], [0.249, 0.286, 0.132]);
      for (const s of [-1, 1])
        m.beam(0xa74b37, [s * 0.18, 1.461, -0.172], [s * 0.18, 1.39, 0.12], 0.048);
    }
  }
  if (handler || guide) {
    m.beam(shirt, [-0.219, 1.416, 0], [-0.313, 1.143, 0.054], 0.105, 0.082);
    m.beam(skin, [-0.313, 1.167, 0.054], [-0.204, 0.945, 0.144], 0.067, 0.051);
    m.oval(skin, [-0.204, 0.982, 0.144], [0.063, 0.103, 0.051]);
    const elbow: Point = handler ? [0.428, 1.56, 0.06] : [0.219, 1.404, 0];
    if (handler) m.beam(shirt, [0.169, 1.395, 0], elbow, 0.11, 0.073);
    parent.add(m.build(paint));
    const arm = branch(parent, ...elbow);
    if (handler) {
      m.beam(shirt, [0, 0, 0], [0, 0.156, 0.019], 0.077, 0.084);
      m.beam(skin, [0, 0.105, 0.019], [0.021, 0.286, 0.04], 0.056, 0.044);
      m.oval(skin, [0.027, 0.34, 0.05], [0.065, 0.094, 0.037]);
      for (let i = 0; i < 4; i++)
        m.beam(
          skin,
          [i * 0.025 - 0.02, 0.391, 0.044],
          [i * 0.034 - 0.034, 0.468 - 0.004 * i, 0.038],
          0.014,
          0.012,
        );
    } else {
      m.beam(shirt, [0, 0, 0], [0.19, 0.008, 0.116], 0.103, 0.07);
      m.beam(skin, [0.133, 0.005, 0.08], [0.301, 0.021, 0.179], 0.07, 0.053);
      m.beam(skin, [0.301, 0.021, 0.179], [0.566, 0.111, 0.234], 0.054, 0.041);
      m.oval(skin, [0.618, 0.114, 0.236], [0.085, 0.047, 0.057]);
      m.beam(skin, [0.632, 0.125, 0.253], [0.763, 0.165, 0.25], 0.026, 0.016);
    }
    arm.add(m.build(paint));
    return arm;
  }
  parent.add(m.build(paint));
  // Both hands carry a compact camera from the waist strap up to eye level.
  const arms = branch(parent, 0, 1.395, 0);
  for (const s of [-1, 1]) {
    const elbow: Point = [s * 0.261, -0.191, 0.196],
      hand: Point = [s * 0.126, -0.015, 0.451];
    m.beam(shirt, [s * 0.216, 0, 0], elbow, 0.088, 0.063);
    m.beam(skin, elbow, hand, 0.061, 0.04);
    m.oval(skin, hand, [0.055, 0.078, 0.061]);
  }
  m.block(dark, [0, 0.036, 0.46], [0.257, 0.174, 0.104]);
  m.block(0x8dbabe, [0, 0.057, 0.405], [0.141, 0.085, 0.012]);
  m.beam(0x423f3e, [0, 0.052, 0.508], [0, 0.052, 0.66], 0.074, 0.085);
  m.beam(glass, [0, 0.052, 0.652], [0, 0.052, 0.666], 0.072);
  arms.add(m.build(paint));
  return arms;
}

/** Open-sided plateaux shuttle, parked on the temple pull-off. The two leaves
 * of each folding door counter-rotate, keeping the free edge in the rail. */
function shuttle(parent: Group, paint: MeshLambertMaterial) {
  const m = new Model();
  m.block(dark, [0, 0.686, 0.626], [2.06, 0.642, 4.738]);
  m.block(ivory, [-0.414, 0.696, -2.366], [1.23, 0.635, 1.274]);
  m.block(blue, [0, 0.751, 0.633], [2.16, 0.662, 4.74]);
  m.block(ivory, [0, 1.031, 0.616], [2.188, 0.231, 4.75]);
  m.block(blue, [0, 2.428, 0], [2.22, 0.146, 6.175]);
  m.block(ivory, [0, 2.532, 0], [2.239, 0.112, 6.21]);
  m.block(ivory, [0, 2.667, 0.282], [1.761, 0.167, 3.38]);
  for (let i = 0; i < 9; i++)
    m.block(0x385b6e, [0, 2.758, 0.282 + 0.355 * (i - 4)], [1.642, 0.019, 0.317]);
  for (let i = 0; i < 3; i++) {
    m.block(dark, [0.938 - i * 0.288, 0.295 + i * 0.189, -2.349], [0.29, 0.098, 1.114]);
    m.block(sun, [1.072 - i * 0.288, 0.333 + i * 0.189, -2.349], [0.032, 0.055, 1.113]);
  }
  for (const s of [-1, 1]) {
    for (let j = 0; j <= 5; j++) {
      const z = -1.77 + j * 0.944;
      m.block(ivory, [s * 1.039, 1.748, z], [0.102, 1.272, 0.079]);
      if (j < 5) {
        m.block(glass, [s * 1.033, 1.79, z + 0.467], [0.051, 1.236, 0.933]);
        m.block(0x69868b, [s * 1.069, 2.111, z + 0.467], [0.033, 0.392, 0.862]);
      }
    }
    m.block(sun, [1.096 * s, 0.927, 0.615], [0.028, 0.062, 4.742]);
    for (const z of [-1.112, 1.941]) {
      m.block(0x1c242a, [0.987 * s, 0.541, z], [0.228, 0.493, 0.95]);
      m.oval(ivory, [s * 1.079, 0.697, z], [0.061, 0.129, 0.501]);
      const wheel = new Model();
      wheel.wheel(dark, 0, 0.382, 0.179);
      wheel.wheel(0xaaafab, 0, 0.229, 0.196);
      wheel.wheel(blue, 0, 0.14, 0.221);
      const disc = wheel.build(paint);
      disc.position.set(1.062 * s, 0.382, z);
      parent.add(disc);
    }
    m.block(dark, [s * 1.022, 1.628, -2.955], [0.104, 1.915, 0.216]);
    m.beam(dark, [s * 1.056, 2.172, -2.912], [s * 1.341, 2.123, -3.2], 0.031);
    m.block(dark, [s * 1.355, 1.978, -3.188], [0.141, 0.339, 0.085]);
    m.block(ivory, [0, 0.797, s * 3.036], [2.154, 0.68, 0.091]);
    m.block(dark, [0, 1.721, s * 3.029], [2.169, 1.274, 0.082]);
    m.block(glass, [0, 1.753, s * 3.078], [2, 0.912, 0.029]);
    m.block(0x77909b, [0, 2.083, s * 3.097], [1.987, 0.189, 0.022]);
    m.block(blue, [0, 0.506, s * 3.108], [2.19, 0.233, 0.083]);
    for (const x of [-0.874, 0.874]) {
      m.block(s > 0 ? 0xa32522 : 0xfeefca, [x, 0.757, s * 3.102], [0.299, 0.184, 0.068]);
      m.block(sun, [x, 0.922, s * 3.103], [0.245, 0.061, 0.062]);
    }
  }
  m.block(blue, [-1.01, 0.879, -2.376], [0.142, 1.022, 1.16]);
  m.block(glass, [-1.038, 1.821, -2.376], [0.108, 1.13, 1.16]);
  for (const x of [-0.51, 0, 0.51]) {
    m.beam(sun, [x, 0.94, 3.089], [x - 0.203, 0.762, 3.127], 0.052);
    m.beam(sun, [x, 0.94, 3.089], [x + 0.203, 0.762, 3.127], 0.052);
  }
  parent.add(m.build(paint));
  const door = branch(parent, 1.08, 0, -2.349);
  const pane = new Model();
  pane.block(dark, [0, 1.344, 0], [0.061, 2.009, 0.28]);
  pane.block(0x7899a1, [0, 1.771, 0], [0.079, 0.997, 0.231]);
  pane.block(0x396577, [0, 0.886, 0], [0.079, 0.582, 0.231]);
  pane.block(sun, [0, 1.236, 0], [0.091, 0.063, 0.263]);
  const leaf = pane.build(paint);
  const leaves = [-1, 1].map((side) => {
    const hinge = branch(door, 0, 0, side * 0.566);
    const fold = branch(hinge, 0, 0, -side * 0.283);
    for (const panel of [hinge, fold]) {
      const mesh = leaf.clone();
      mesh.position.z = -side * 0.1415;
      panel.add(mesh);
    }
    return { side, hinge, fold };
  });
  return { door, leaves };
}

function pigeons(roost: Group, paint: MeshLambertMaterial) {
  const grey = 0x748398,
    white = 0xede7d6;
  const bodies = [grey, white].map((tint) => {
    const m = new Model();
    m.oval(tint, [0, 0, 0.014], [0.079, 0.075, 0.159], 0, 0.095);
    m.oval(tint === white ? white : 0x246265, [0, 0.051, 0.106], [0.056, 0.094, 0.059], 0, 0.21);
    m.oval(tint, [0, 0.124, 0.142], [0.051, 0.056, 0.058]);
    m.beam(0xa77343, [0, 0.121, 0.173], [0, 0.109, 0.219], 0.024, 0.006);
    m.quad(
      tint,
      [-0.039, 0.011, -0.072],
      [0.039, 0.011, -0.072],
      [0.076, -0.016, -0.234],
      [-0.076, -0.016, -0.234],
    );
    for (const s of [-1, 1]) m.oval(dark, [0.047 * s, 0.136, 0.154], [0.009, 0.01, 0.011]);
    return m.build(paint);
  });
  const wingPairs = bodies.map((_, i) =>
    [-1, 1].map((s) => {
      const m = new Model();
      m.quad(
        i ? white : grey,
        [0, 0, 0.081],
        [0.165 * s, 0.038, 0.081],
        [0.176 * s, 0.047, -0.094],
        [0, 0, -0.094],
      );
      for (let j = 0; j < 6; j++) {
        const a = j / 6,
          b = (j + 1) / 6;
        const wrist = (t: number): Point => [(0.16 + 0.012 * t) * s, 0.036, 0.082 - 0.19 * t];
        const tip = (t: number): Point => [(0.372 - 0.079 * t * t) * s, 0.014, 0.006 - 0.144 * t];
        m.quad(i ? 0xcabfaa : 0x38404f, wrist(a), tip(a), tip(b), wrist(b));
      }
      return m.build(paint);
    }),
  );
  const flock = Array.from({ length: 9 }, (_, i) => {
    const colour = i % 3 === 0 ? 1 : 0;
    const bird = branch(roost),
      a = wingPairs[colour]![0]!.clone(),
      b = wingPairs[colour]![1]!.clone();
    bird.add(bodies[colour]!.clone(), a, b);
    bird.scale.setScalar(1.16 + (i % 4) * 0.035);
    return { bird, a, b };
  });
  return {
    flock,
    update(t: number) {
      flock.forEach(({ bird, a, b }, i) => {
        const phase = t * (0.437 + i * 0.006) + i * 0.42;
        const wing = Math.sin((32.3 + i * 0.47) * t + 1.94 * i);
        a.rotation.z = -0.12 - 0.844 * wing;
        b.rotation.z = -a.rotation.z;
        // The far side of each circuit rises behind the bird in front.
        bird.position.set(
          3.75 * Math.cos(phase) + 0.32 * i,
          3.66 + 0.26 * (i % 3) + 1.84 * Math.sin(phase + 0.9) + 0.027 * wing,
          3.84 * Math.sin(phase) - i * 0.64,
        );
        bird.rotation.set(-0.287 * Math.cos(phase + 0.9), -phase, -0.21, 'YXZ');
      });
    },
  };
}

/** The striped field has a continuous mesh. Each row shares its hoist and
 * each column starts where the previous one ends, even as the cloth folds. */
function standard(parent: Group, paint: MeshLambertMaterial) {
  const pole = new Model();
  pole.beam(0x877869, [0, -0.11, 0], [0, 6.24, 0], 0.079, 0.043);
  pole.oval(sun, [0, 6.282, 0], [0.09, 0.113, 0.09]);
  for (const y of [4.64, 6.032]) pole.oval(0x494543, [0, y, 0], [0.072, 0.071, 0.075]);
  parent.add(pole.build(paint));
  const map = canvasTexture(384, 256, (ctx) => {
    ctx.fillStyle = '#cb202f';
    ctx.fillRect(0, 0, 384, 86);
    ctx.fillStyle = '#fffcf3';
    ctx.fillRect(0, 86, 384, 85);
    ctx.fillStyle = '#1b2021';
    ctx.fillRect(0, 171, 384, 85);
    ctx.fillStyle = '#bb8124';
    // Small golden eagle between the red and black bands.
    ctx.beginPath();
    ctx.moveTo(187, 117);
    ctx.lineTo(186, 109);
    ctx.lineTo(180, 108);
    ctx.lineTo(185, 101);
    ctx.lineTo(197, 104);
    ctx.lineTo(197, 115);
    ctx.closePath();
    ctx.fill();
    for (const side of [-1, 1]) {
      for (let i = 0; i < 5; i++) {
        ctx.fillRect(192 + side * (6 + i * 4) - 1, 112 + i, 3.5, 33 + 1.5 * i);
      }
    }
    ctx.fillRect(184, 114, 16, 35);
    ctx.fillRect(176, 151, 32, 5);
  });
  const count = 18,
    rows = 8;
  const geometry = new PlaneGeometry(2.22, 1.48, count, rows);
  const material = new MeshBasicMaterial({ map, side: DoubleSide });
  const flag = new Mesh(geometry, material);
  flag.position.set(0.068, 5.34, 0);
  flag.frustumCulled = false;
  parent.add(flag);
  const coords = geometry.getAttribute('position');
  return {
    flag,
    update(time: number) {
      let x = 0,
        z = 0;
      for (let j = 0; j <= count; j++) {
        const free = j / count;
        if (j > 0) {
          const fold =
            0.12 +
            0.54 * Math.sin(free * 8 - 4.81 * time) +
            0.192 * Math.sin(free * 13 - 7.98 * time);
          x += (Math.cos(fold) * 2.22) / count;
          z += (Math.sin(fold) * 2.22) / count;
        }
        for (let i = 0; i <= rows; i++) {
          const sag = free * (0.21 + 0.146 * Math.sin(free * 6 + i * 0.046 - time * 3.8));
          coords.setXYZ(
            i * (count + 1) + j,
            x,
            0.74 - (1.48 * i) / rows - sag,
            z + free * 0.089 * Math.cos(i * 0.51 + time * 3.1),
          );
        }
      }
      coords.needsUpdate = true;
      return z;
    },
    dispose() {
      map.dispose();
      material.dispose();
    },
  };
}

export function plateauStops(course: Course, root: Group) {
  const actors = branch(root),
    paint = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide });
  function place(name: string, d: number, lane: number, up: number, yaw: number) {
    const p = course.place(d, lane),
      item = branch(actors, p.x, p.y + up, p.z);
    item.name = name;
    item.rotation.y = p.heading + yaw;
    return item;
  }
  const roost = place('Khafre flock', 104, -8.16, 1.83, 0),
    birds = pigeons(roost, paint);
  const visitorStop = place('Khufu visitor', 1449, 7.15, -0.25, -2.07);
  const guideStop = place('Queens walkway', 2968, -7.05, -0.25, 0.266);
  const camelStop = place('Panorama handler', 6839, -6.6, -0.25, 0.613);
  const shelter = place('Sphinx shuttle', 4582, -8.5, -0.25, -0.152);
  const post = place('City checkpoint', 9143, -8.2, -0.25, -0.28);
  const cameraPitch = visitor(visitorStop, paint, 'visitor');
  const guideArm = visitor(guideStop, paint, 'guide');
  const handlerWave = visitor(camelStop, paint, 'handler');
  const { door: busDoor, leaves } = shuttle(shelter, paint),
    banner = standard(post, paint);
  const shadowMap = canvasTexture(64, 64, (ctx) => {
    const shade = ctx.createRadialGradient(32, 32, 3, 32, 32, 32);
    shade.addColorStop(0, 'rgba(31,16,18,0.69)');
    shade.addColorStop(0.7, 'rgba(31,16,18,0.38)');
    shade.addColorStop(1, 'rgba(31,16,18,0)');
    ctx.fillStyle = shade;
    ctx.fillRect(0, 0, 64, 64);
  });
  const shadow = new MeshBasicMaterial({ map: shadowMap, transparent: true, depthWrite: false });
  function contact(parent: Group, w: number, l: number) {
    const pad = new Mesh(new PlaneGeometry(w, l), shadow);
    pad.rotation.x = -Math.PI / 2;
    pad.position.y = 0.036;
    parent.add(pad);
  }
  for (const parent of [visitorStop, guideStop, camelStop]) contact(parent, 1.57, 1.24);
  contact(shelter, 4.321, 8.823);

  let flagTip = 0;
  return {
    contactMaterial: shadow,
    pigeonWing: roost,
    cameraPitch,
    guideArm,
    busDoor,
    handlerWave,
    flagFold: banner.flag,
    update(t: number, metres: number) {
      roost.visible = Math.abs(metres - 104) < 266;
      visitorStop.visible = Math.abs(metres - 1449) < 201;
      guideStop.visible = Math.abs(metres - 2968) < 195;
      shelter.visible = Math.abs(metres - 4582) < 314;
      camelStop.visible = Math.abs(metres - 6839) < 237;
      post.visible = Math.abs(metres - 9143) < 295;
      if (roost.visible) birds.update(t);
      if (visitorStop.visible) cameraPitch.rotation.x = 0.204 - 0.681 * Math.cos(1.684 * (t - 30));
      if (guideStop.visible) guideArm.rotation.z = -0.31 + 0.618 * Math.cos(1.83 * (t - 30));
      if (camelStop.visible) handlerWave.rotation.z = -0.104 + 0.692 * Math.sin(t * 3.89);
      if (shelter.visible) {
        const angle = 0.694 + 0.673 * Math.sin(1.282 * (t - 30));
        for (const { hinge, fold, side } of leaves) {
          hinge.rotation.y = side * angle;
          fold.rotation.y = -2 * hinge.rotation.y;
        }
      }
      if (post.visible) flagTip = banner.update(t);
    },
    report() {
      return {
        pigeonWing: roost.visible ? birds.flock[0]!.a.rotation.z : null,
        cameraPitch: visitorStop.visible ? cameraPitch.rotation.x : null,
        guideArm: guideStop.visible ? guideArm.rotation.z : null,
        handlerWave: camelStop.visible ? handlerWave.rotation.z : null,
        busDoor: shelter.visible ? leaves[0]!.hinge.rotation.y : null,
        flagFold: post.visible ? flagTip : null,
      };
    },
    dispose() {
      const used = new Set<BufferGeometry>();
      actors.traverse((node) => {
        if (node instanceof Mesh) used.add(node.geometry);
      });
      used.forEach((g) => g.dispose());
      shadowMap.dispose();
      shadow.dispose();
      banner.dispose();
      paint.dispose();
      actors.removeFromParent();
      actors.clear();
    },
  };
}
