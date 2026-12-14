import { CanvasTexture, SRGBColorSpace } from 'three/webgpu';

function painted(width: number, height: number, draw: (ctx: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  draw(canvas.getContext('2d')!);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.flipY = false;
  return texture;
}

// Four independent swathes share a single alpha-tested material. The high pink
// flowers open from the foot of the raceme, leaving tiny buds at its tip.
export function summerHerbs() {
  let seed = 727;
  const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296;
  return painted(2048, 512, (ctx) => {
    function oval(x: number, y: number, w: number, h: number, angle: number, fill: string) {
      ctx.beginPath();
      ctx.ellipse(x, y, w, h, angle, 0, 2 * Math.PI);
      ctx.fillStyle = fill;
      ctx.fill();
    }
    for (let tile = 0; tile < 4; tile++) {
      for (let j = 0; j < 165; j++) {
        const x = 48 + 414 * random(),
          top = 234 + 228 * random();
        const tip = x + 80 * random() - 40;
        ctx.fillStyle = ['#1c4814', '#43731c', '#81a132', '#213822', '#a0a234'][j % 5]!;
        ctx.beginPath();
        ctx.moveTo(x - 6, 512);
        ctx.quadraticCurveTo(x - 5, top + 58, tip, top);
        ctx.quadraticCurveTo(x + 5, top + 68, x + 6, 512);
        ctx.fill();
      }
      for (let j = 0; j < 22; j++) {
        const tall = j < [8, 1, 11, 3][tile]!;
        const x = 45 + 422 * random(),
          top = tall ? 30 + 163 * random() : 235 + 148 * random();
        const lean = random() * 30 - 15;
        ctx.strokeStyle = '#608633';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.moveTo(x - lean, 509);
        ctx.lineTo(x, top);
        ctx.stroke();
        if (tall) {
          for (let n = 0; n < 15; n++) {
            const k = n % 2 ? 1 : -1,
              y = top + n * 9;
            oval(x + 6 * k, y, 4 + n * 0.7, 5 + n * 0.72, k * 0.38, n % 3 ? '#e60769' : '#ff4bb8');
            oval(x + 8 * k, y, 3, 4, 0, '#ff7bc5');
          }
          for (let n = 0; n < 9; n++) {
            const k = n % 2 ? 1 : -1;
            oval(x + 17 * k, top + 144 + n * 18, 25, 6, -0.62 * k, '#4f8426');
          }
        } else {
          for (let n = 0; n < 10; n++) {
            const t = (n * Math.PI) / 5;
            oval(x + 12 * Math.cos(t), top + 12 * Math.sin(t), 9, 5, t, '#fffde5');
          }
          oval(x, top, 8, 7, 0, '#ffba00');
        }
      }
      ctx.translate(512, 0);
    }
  });
}
