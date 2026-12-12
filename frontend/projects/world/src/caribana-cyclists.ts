import {
  CanvasTexture,
  RepeatWrapping,
  SRGBColorSpace,
  type Color,
  type Material,
  type Mesh,
  type Texture,
} from 'three/webgpu';
import type { Cyclist } from './world-cyclist';
import { CourseCyclistKit, type RiderSurfaceTextures } from './course-cyclist';
import { RiderBody } from './rider-body';

export type SceneRider = Pick<Cyclist, 'group' | 'pose' | 'wheelBlur' | 'setCastShadow'>;

function loadImage(url: string): Promise<HTMLImageElement | null> {
  if (typeof Image === 'undefined') return Promise.resolve(null);
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = url;
  });
}

/**
 * Lifts the dark 3K carbon twill into a high-key multiplier (0.78–1.0) so vertex colours for
 * bottles, steel drivetrain and tyres stay accurate while dark frame tubes show subtle weave.
 */
function carbonMultiplierTexture(source: HTMLImageElement): Texture {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (ctx) {
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, size, size);
    ctx.globalAlpha = 0.24;
    ctx.drawImage(source, 0, 0, size, size);
    ctx.globalAlpha = 1;
  }
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.wrapS = RepeatWrapping;
  texture.wrapT = RepeatWrapping;
  texture.repeat.set(3, 3);
  return texture;
}

export async function caribanaCyclists(plain: Material, low: boolean) {
  const [body, jerseyWeave, carbonImage] = await Promise.all([
    RiderBody.load('/riders/rider.glb'),
    loadImage('/riders/jersey-weave.webp'),
    loadImage('/riders/bike-carbon.webp'),
  ]);
  const bikeCarbon = carbonImage ? carbonMultiplierTexture(carbonImage) : null;
  const surfaces: RiderSurfaceTextures = { jerseyWeave, bikeCarbon };
  const kit = new CourseCyclistKit(plain, body, false, low, false, surfaces);
  const owned: { dispose(): void }[] = bikeCarbon ? [bikeCarbon] : [];
  const spokes = kit.shapes().spokes;
  return {
    spokes,
    spokeLace: spokes,
    make(jersey: Color, number: number): SceneRider {
      const rider = kit.make(jersey, number, true, low && number !== 4 ? 0.65 : 1);
      owned.push(...rider.owned);
      const meshes: Mesh[] = [];
      rider.group.traverse((part) => {
        const mesh = part as Mesh;
        if (mesh.isMesh && !mesh.userData['shadowNone']) meshes.push(mesh);
      });
      let lastCast: boolean | undefined;
      return {
        group: rider.group,
        wheelBlur: [],
        pose(angle, lean = 0, standing = 0) {
          rider.group.rotation.z = lean;
          rider.pose(angle, standing);
        },
        setCastShadow(value) {
          if (lastCast === value) return;
          lastCast = value;
          for (const mesh of meshes) mesh.castShadow = value;
        },
      };
    },
    roll(metres: number) {
      kit.roll(metres);
    },
    dispose() {
      for (const item of owned) item.dispose();
      kit.dispose();
      body.dispose();
    },
  };
}
