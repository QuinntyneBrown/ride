import {
  cameraPosition,
  distance,
  mix,
  normalWorld,
  modelScale,
  positionLocal,
  positionWorld,
  sin,
  smoothstep,
  texture,
  uniform,
  uv,
  vec2,
  vec3,
  vertexColor,
} from 'three/tsl';
import {
  Box3,
  type Camera,
  DoubleSide,
  type Mesh,
  MeshBasicMaterial,
  MeshBasicNodeMaterial,
  MirroredRepeatWrapping,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
} from 'three/webgpu';
import { canvasTexture } from './world-kit';

export function shipwreckCoast() {
  const time = uniform(0),
    sunlight = uniform(0.9);
  const limestone = new TextureLoader().load('courses/greatocean-limestone.webp');
  limestone.colorSpace = SRGBColorSpace;
  limestone.wrapS = limestone.wrapT = MirroredRepeatWrapping;
  limestone.anisotropy = 4;
  const cliff = new MeshBasicNodeMaterial({ side: DoubleSide, fog: false });
  const facing = normalWorld
    .dot(vec3(-0.64, 0.53, -0.54))
    .mul(0.27)
    .add(0.88);
  const rock = texture(limestone).rgb.mul(vertexColor().rgb.mul(0.83).add(0.46));
  // Wet wave-cut ledges at the foot, salt-bleached faces above the high tide line.
  const dry = smoothstep(1.2, 5.1, positionWorld.y);
  const stone = mix(rock.mul(vec3(0.33, 0.45, 0.56)), rock.mul(vec3(0.96, 1.09, 1.15)), dry);
  cliff.colorNode = mix(
    stone.mul(facing).mul(sunlight),
    vec3(0.42, 0.51, 0.53),
    smoothstep(400, 2300, distance(cameraPosition, positionWorld)).mul(0.72),
  );
  const heath = new MeshBasicNodeMaterial({ side: DoubleSide });
  const grassGrain = texture(limestone).r.mul(0.37).add(0.8);
  heath.colorNode = vertexColor().rgb.mul(grassGrain).mul(sunlight);
  const ocean = new MeshBasicNodeMaterial({ side: DoubleSide, fog: false });
  const along = uv().x,
    off = uv().y.oneMinus();
  // The first impact site is near water coordinates (5177.4, 90), just
  // inside the first stack. Place that crest under the burst at sunrise.
  const reference = 90 * 0.125 + Math.sin(5177.4 * 0.013) * 2.1;
  const phase = off
    .mul(0.125)
    .add(sin(along.mul(0.013)).mul(2.1))
    .add(time)
    .add(1.5 - reference);
  const crest = sin(phase);
  const chop = sin(along.mul(0.075).add(off.mul(0.13)).sub(time.mul(0.76)));
  const shallow = smoothstep(38, 243, off).oneMinus();
  const ripple = sin(along.mul(0.26).sub(off.mul(0.2)).add(chop.mul(2.5)).sub(time.mul(1.4)));
  const lip = crest.add(chop.mul(0.19)).add(ripple.mul(0.09));
  const breaking = smoothstep(0.89, 1.12, lip).mul(shallow);
  const glint = smoothstep(0.86, 0.99, ripple).mul(smoothstep(0.49, 0.86, chop));
  // The GLB packs positions relative to each chunk. Keep swell height in world metres.
  const metresPerUnit = vec3(modelScale).y;
  ocean.positionNode = positionLocal.add(
    vec3(0, crest.mul(0.64).add(chop.mul(0.14)).div(metresPerUnit), 0),
  );
  const sea = mix(vec3(0.018, 0.104, 0.165), vec3(0.053, 0.32, 0.32), shallow)
    .mul(crest.mul(0.092).add(chop.mul(0.073)).add(ripple.mul(0.04)).add(1))
    .mul(sunlight)
    .add(vec3(0.27, 0.29, 0.27).mul(glint).mul(shallow));
  ocean.colorNode = mix(
    mix(sea, vec3(0.73, 0.82, 0.78), breaking),
    vec3(0.4, 0.54, 0.59),
    smoothstep(350, 3600, off).mul(0.74),
  );
  const wash = new MeshBasicNodeMaterial({
    side: DoubleSide,
    transparent: true,
    depthWrite: false,
  });
  const pulse = sin(time.add(positionWorld.x.mul(0.19)).add(positionWorld.z.mul(0.21)));
  wash.colorNode = vec3(0.73, 0.82, 0.8);
  wash.opacityNode = smoothstep(-0.6, 0.95, pulse).mul(0.6).add(0.12);
  const spindrift = canvasTexture(160, 128, (ctx) => {
    for (let i = 0; i < 160; i++) {
      const x = 80 + 62 * Math.sin(i * 32.6) * Math.sin(i * 2.86),
        y = 118 - (99 * ((i * 71) % 161)) / 161,
        r = 3 + (i % 9);
      const fade = ctx.createRadialGradient(x, y, 0, x, y, r);
      fade.addColorStop(0, 'rgba(243,248,240,.65)');
      fade.addColorStop(1, 'rgba(227,238,231,0)');
      ctx.fillStyle = fade;
      ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
    }
  });
  spindrift.flipY = false;
  // The U band orders bursts round the foot of each stack. V runs from the tip
  // down to the water, so the contact line stays pinned throughout the swell.
  const height = (angle: number) => 3.6 * ((1 + Math.sin(angle)) / 2) ** 3;
  const surge = uniform(0),
    rebound = uniform(0);
  const lift = mix(
    surge,
    rebound,
    uv()
      .x.floor()
      .mul(1 / 3),
  );
  const spray = new MeshBasicNodeMaterial({
    side: DoubleSide,
    transparent: true,
    depthWrite: false,
  });
  spray.positionNode = positionLocal.add(
    vec3(0, lift.mul(uv().y.oneMinus()).div(metresPerUnit), 0),
  );
  spray.colorNode = vec3(0.91, 0.96, 0.97);
  spray.opacityNode = texture(spindrift, vec2(uv().x.fract(), uv().y)).a.mul(
    smoothstep(0.04, 2.24, lift).mul(0.81).add(0.09),
  );
  const canopy = new TextureLoader().load('courses/greatocean-botany.webp');
  canopy.flipY = false;
  canopy.colorSpace = SRGBColorSpace;
  const plants = new MeshBasicMaterial({
    map: canopy,
    side: DoubleSide,
    alphaTest: 0.66,
    color: 0xbfc7ae,
  });
  const lettering = canvasTexture(3072, 192, (g) => {
    const names = ['WYE RIVER', 'GENERAL STORE', 'APOLLO BAY', 'LOCH ARD GORGE'];
    for (let i = 0; i < 8; i++) {
      const x = i * 384;
      if (i === 0) {
        g.fillStyle = '#60452f';
        g.fillRect(x, 0, 384, 192);
        g.fillStyle = '#e8dbb9';
        g.font = 'bold 103px Georgia, serif';
        g.textAlign = 'center';
        g.fillText('GREAT OCEAN ROAD', x + 192, 134, 363);
        g.lineWidth = 5;
        g.strokeStyle = '#20190f';
        g.strokeRect(x + 3, 3, 378, 186);
      } else if (i === 1) {
        g.fillStyle = '#ebb12f';
        g.fillRect(x, 0, 384, 192);
        g.fillStyle = '#282b28';
        g.beginPath();
        g.moveTo(x + 88, 16);
        g.lineTo(x + 177, 16);
        g.lineTo(x + 277, 96);
        g.lineTo(x + 177, 176);
        g.lineTo(x + 88, 176);
        g.lineTo(x + 180, 96);
        g.closePath();
        g.fill();
      } else if (i >= 4) {
        g.fillStyle = i === 5 ? '#e4d8ba' : '#174638';
        g.fillRect(x, 0, 384, 192);
        g.fillStyle = g.strokeStyle = i === 5 ? '#1c362e' : '#fff7dc';
        g.lineWidth = 5;
        g.strokeRect(x + 6, 7, 372, 178);
        g.font = 'bold 82px sans-serif';
        g.textAlign = 'center';
        g.fillText(names[i - 4], x + 192, 126, 337);
      } else {
        g.fillStyle = i === 2 ? '#f2f1df' : '#3a5947';
        g.fillRect(x, 0, 384, 192);
        g.strokeStyle = i === 2 ? '#383c39' : '#ede9d1';
        g.lineWidth = 6;
        g.strokeRect(x + 5, 5, 374, 182);
        g.fillStyle = g.strokeStyle;
        g.textAlign = 'center';
        g.font = 'bold 47px sans-serif';
        g.fillText(i === 2 ? 'DRIVE ON' : 'SCENIC', x + 192, 82);
        g.fillText(i === 2 ? 'LEFT' : 'LOOKOUT', x + 192, 144);
      }
    }
  });
  lettering.flipY = false;
  const signs = new MeshBasicMaterial({ map: lettering, side: DoubleSide }),
    timber = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide });
  const marks = new Map<string, Vector3>(),
    projected = new Vector3();
  function landmark(kind: string, mesh: Mesh) {
    if (['PortLimestone', 'Apostle', 'LondonArch'].includes(kind))
      mesh.geometry.computeVertexNormals();
    if (!['Apostle', 'LondonArch', 'MemorialArch'].includes(kind)) return;
    const box = new Box3().setFromObject(mesh, true),
      target = box.getCenter(new Vector3());
    target.y = box.max.y - (kind === 'MemorialArch' ? 0.6 : 4);
    const prev = marks.get(kind);
    if (!prev || target.y > prev.y) marks.set(kind, target);
  }
  function screenX(kind: string, camera: Camera) {
    const target = marks.get(kind);
    if (!target) return Infinity;
    projected.copy(target).project(camera);
    return Math.abs(projected.z) <= 1 ? projected.x : Infinity;
  }
  return {
    landmark,
    materials: {
      Clifftop: heath,
      SaltSpray: spray,
      RockWash: wash,
      OtwayPlants: plants,
      PortLimestone: cliff,
      Apostle: cliff,
      LondonArch: cliff,
      CoastSigns: signs,
      MemorialArch: timber,
      SouthernOcean: ocean,
    },
    update(seconds: number) {
      time.value = (seconds % 2400) * 0.85;
      // A breaking lip reaches the leading face before wash wraps round the back.
      surge.value = height(time.value + 1.22);
      rebound.value = height(time.value - 0.74);
      sunlight.value = 0.88 + 0.12 * Math.sin(seconds * 0.09);
    },
    report(camera: Camera) {
      return {
        waveCrest:
          0.64 * Math.sin(time.value + 1.5) +
          0.14 * Math.sin(5177.4 * 0.075 + 90 * 0.13 - time.value * 0.76),
        sprayRise: surge.value,
        coastalLight: sunlight.value,
        archX: screenX('MemorialArch', camera),
        apostleX: screenX('Apostle', camera),
        bridgeX: screenX('LondonArch', camera),
      };
    },
    dispose() {
      wash.dispose();
      spray.dispose();
      spindrift.dispose();
      heath.dispose();
      canopy.dispose();
      plants.dispose();
      limestone.dispose();
      cliff.dispose();
      ocean.dispose();
      lettering.dispose();
      signs.dispose();
      timber.dispose();
      marks.clear();
    },
  };
}
