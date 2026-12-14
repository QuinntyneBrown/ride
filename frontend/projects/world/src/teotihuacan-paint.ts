import { CanvasTexture, SRGBColorSpace } from 'three/webgpu';

type Pencil = CanvasRenderingContext2D;

// The Blender panels use one cell each. Leave the border clear for mipmap filtering.
const cell = 512;
export function valleyAtlas(serpent: CanvasImageSource) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = cell * 4;
  const ctx = canvas.getContext('2d')!;
  const draw = (index: number, paint: (pencil: Pencil) => void) => {
    ctx.save();
    ctx.translate((index % 4) * cell, Math.floor(index / 4) * cell);
    ctx.beginPath();
    ctx.rect(0, 0, cell, cell);
    ctx.clip();
    paint(ctx);
    ctx.restore();
  };
  for (const [i, label] of ['CIUDADELA', 'CALZADA', 'DEL SOL', 'DE LA LUNA'].entries()) {
    draw(i, (c) => plaque(c, label, i));
  }
  draw(6, puma);
  draw(14, mask);
  draw(15, (c) => c.drawImage(serpent, 0, 0, cell, cell));
  draw(7, (c) => {
    const soil = c.createRadialGradient(256, 256, 4, 256, 256, 249);
    soil.addColorStop(0, '#422811a6');
    soil.addColorStop(0.52, '#58351272');
    soil.addColorStop(1, '#5b382100');
    c.fillStyle = soil;
    c.fillRect(0, 0, 512, 512);
  });
  const atlas = new CanvasTexture(canvas);
  atlas.flipY = false;
  atlas.anisotropy = 4;
  atlas.colorSpace = SRGBColorSpace;
  return atlas;
}

// Each place has its own field colour, as on the site's orientation plan.
// Compress the artwork horizontally here to account for the real sign aspect ratio.
function plaque(c: Pencil, name: string, index: number) {
  c.scale(1 / 1.6, 1);
  c.fillStyle = ['#067c53', '#38343e', '#e76219', '#f0b716'][index]!;
  c.fillRect(0, 0, 820, 512);
  c.fillStyle = c.strokeStyle = index === 3 ? '#372221' : '#fff1d4';
  c.lineWidth = 21;
  if (index === 2 || index === 3) {
    c.beginPath();
    c.arc(410, 133, 70, 0, Math.PI * 2);
    c.fill();
    if (index === 3) {
      c.fillStyle = '#f0b716';
      c.beginPath();
      c.arc(441, 108, 60, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = '#372221';
    } else {
      for (let j = 0; j < 12; j++) {
        const angle = (j * Math.PI) / 6;
        c.beginPath();
        c.moveTo(410 + 90 * Math.cos(angle), 133 + 90 * Math.sin(angle));
        c.lineTo(410 + 115 * Math.cos(angle), 133 + 115 * Math.sin(angle));
        c.stroke();
      }
    }
  }
  if (index === 0) {
    for (const x of [335, 485]) {
      c.beginPath();
      c.arc(x, 137, 56, 0, Math.PI * 2);
      c.stroke();
      c.fillRect(x - 16, 121, 32, 32);
    }
    c.fillRect(258, 46, 304, 20);
  }
  if (index === 1) {
    for (const sign of [-1, 1]) {
      c.beginPath();
      c.moveTo(410 + sign * 124, 239);
      c.lineTo(410 + sign * 26, 68);
      c.lineTo(410 + sign * 211, 68);
      c.stroke();
    }
  }
  c.font = 'bold 51px Arial';
  c.textAlign = 'center';
  c.fillText(
    ['LA', 'DE LOS MUERTOS', 'PIRÁMIDE', 'PIRÁMIDE'][index]!,
    410,
    index === 1 ? 449 : 300,
  );
  c.font = 'bold 102px Arial';
  c.fillText(name, 410, index === 1 ? 372 : 423, 755);
  c.fillRect(44, 470, 730, 10);
}

// An interpretation of the surviving ochre body, four claws to a paw, banded plaster
// and lower row of stone rings on the east side of the northern avenue.
function puma(c: Pencil) {
  c.scale(1 / 9, 1);
  c.fillStyle = '#9e3c2c';
  c.fillRect(0, 0, 4608, 512);
  for (let x = -400; x < 5050; x += 408) {
    c.fillStyle = '#ac9270';
    c.beginPath();
    c.moveTo(x, 0);
    c.lineTo(x + 173, 0);
    c.lineTo(x + 447, 405);
    c.lineTo(x + 267, 405);
    c.fill();
    c.lineWidth = 29;
    c.strokeStyle = '#73866a';
    c.beginPath();
    c.arc(x, 455, 41, 0, Math.PI * 2);
    c.stroke();
  }
  c.strokeStyle = '#7d3426';
  c.fillStyle = '#d19b50';
  c.lineWidth = 16;
  c.beginPath();
  c.moveTo(536, 62);
  c.bezierCurveTo(1189, 88, 1926, -59, 3087, 79);
  c.bezierCurveTo(3360, 181, 4016, 340, 4263, 112);
  c.bezierCurveTo(4281, 390, 3538, 319, 3075, 200);
  c.bezierCurveTo(2310, 343, 909, 265, 536, 176);
  c.fill();
  c.stroke();
  for (const x of [799, 1155, 2469, 2779]) {
    c.beginPath();
    c.moveTo(x, 184);
    c.lineTo(x + 233, 206);
    c.lineTo(x + 166, 373);
    c.lineTo(x - 111, 373);
    c.lineTo(x, 309);
    c.stroke();
    c.fill();
    for (let i = 0; i < 4; i++) c.fillRect(x - 145 + i * 51, 363, 28, 29);
  }
}

// The plant atlas is partly matted on white at the edge of its thin leaves.
// Remove the matte once at load time, before mipmapping magnifies the rim.
export function verges(source: HTMLImageElement) {
  const canvas = document.createElement('canvas');
  const w = (canvas.width = source.naturalWidth);
  const h = (canvas.height = source.naturalHeight);
  const c = canvas.getContext('2d')!;
  c.drawImage(source, 0, 0);
  const pic = c.getImageData(0, 0, w, h);
  const p = pic.data;
  for (let i = 0; i < p.length; i += 4) {
    if (!p[i + 3]) continue;
    const r = p[i]!,
      g = p[i + 1]!,
      b = p[i + 2]!;
    const matte = Math.min(r, g, b);
    const grass = (i / 4) % w >= w * 0.5 && (i / 4) % w < w * 0.75;
    p[i + 3] = p[i + 3]! * Math.max(0, Math.min(1, (196 - matte) / 68));
    const green = g >= r && g > b;
    p[i] = r * (green ? 0.68 : grass ? 1 : 0.92);
    p[i + 1] = g * (grass ? 0.78 : 0.92);
    p[i + 2] = b * (grass ? 0.53 : 0.83);
  }
  c.putImageData(pic, 0, 0);
  const texture = new CanvasTexture(canvas);
  texture.flipY = false;
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

// A second head, with paired recessed sockets and bands around the eyes.
function mask(c: Pencil) {
  c.fillStyle = '#735349';
  c.fillRect(0, 0, 512, 512);
  for (let y = 0; y < 510; y += 7)
    for (let x = 0; x < 510; x += 9) {
      c.fillStyle = (x * 19 + y * 21) % 13 > 7 ? '#8f6850' : '#846055';
      c.fillRect(x, y, 12, 9);
    }
  c.fillStyle = '#362521';
  c.fillRect(22, 15, 468, 393);
  c.fillStyle = '#bc9981';
  c.fillRect(18, 13, 476, 58);
  for (const y of [35, 410]) {
    for (let i = 0; i < 9; i++) {
      c.fillStyle = '#d1b398';
      c.fillRect(20 + 53 * i, y, 43, 60);
      c.fillStyle = '#795744';
      c.fillRect(20 + 53 * i, y, 7, 60);
      c.fillRect(20 + 53 * i, y + 50, 45, 10);
    }
  }
  for (const x of [142, 370]) {
    for (const [r, colour] of [
      [109, '#985e43'],
      [98, '#d8b79b'],
      [80, '#714d39'],
      [64, '#ba906a'],
      [43, '#3b2522'],
    ] as const) {
      c.fillStyle = colour;
      c.beginPath();
      c.arc(x, 214, r, 0, Math.PI * 2);
      c.fill();
    }
  }
  c.fillStyle = '#b8795b';
  c.fillRect(36, 323, 440, 69);
  c.fillRect(215, 277, 82, 60);
  c.fillStyle = '#e2b79d';
  for (let j = 0; j < 8; j++) c.fillRect(54 + 52 * j, 345, 33, 61);
}
