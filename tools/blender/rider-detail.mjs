// Offline rider maps, packed from dedicated Nano Banana source sheets in tools/blender/riders/sources/.
// From the repository root run: node tools/blender/rider-detail.mjs
import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const MAX_BYTES_EACH = 15000;
const MAX_BYTES_COMBINED = 50000;
const root = new URL("../../frontend/", import.meta.url);
const { chromium } = createRequire(new URL("package.json", root))("playwright");
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  let totalBytes = 0;
  for (const name of ["bib-lycra", "helmet-vent", "tyre-sidewall"]) {
    const bytes = await readFile(
      new URL(`riders/sources/${name}-raw.jpg`, import.meta.url),
    );
    const data = await page.evaluate(
      async ({ name, source }) => {
        const image = new Image();
        image.src = source;
        await image.decode();

        const tile = document.createElement("canvas");
        const w = (tile.width = name === "bib-lycra" ? 192 : 256);
        const h = (tile.height = name === "tyre-sidewall" ? 64 : w);
        const ctx = tile.getContext("2d");

        const luma = (buf, idx) =>
          0.2126 * buf[idx] + 0.7152 * buf[idx + 1] + 0.0722 * buf[idx + 2];
        const clamp = (v) => Math.max(0, Math.min(255, Math.round(v)));

        if (name === "bib-lycra") {
          // Crop central 85% and crossfade half-tile offset in X and Y for seamless matte lycra tiling.
          const cropW = Math.round(image.width * 0.85);
          const cropH = Math.round(image.height * 0.85);
          const ox = Math.round((image.width - cropW) / 2);
          const oy = Math.round((image.height - cropH) / 2);
          ctx.drawImage(image, ox, oy, cropW, cropH, 0, 0, w, h);
          const src = ctx.getImageData(0, 0, w, h).data;
          const out = ctx.createImageData(w, h);
          const dst = out.data;

          const grey = new Float32Array(w * h);
          let mean = 0;
          for (let y = 0; y < h; y++) {
            const wy = 0.5 - 0.5 * Math.cos((2 * Math.PI * y) / h);
            const sy = (y + (h >> 1)) % h;
            for (let x = 0; x < w; x++) {
              const wx = 0.5 - 0.5 * Math.cos((2 * Math.PI * x) / w);
              const sx = (x + (w >> 1)) % w;
              const weight = wx * wy;
              const a = luma(src, (y * w + x) * 4);
              const b = luma(src, (sy * w + sx) * 4);
              const v = a * weight + b * (1 - weight);
              grey[y * w + x] = v;
              mean += v / (w * h);
            }
          }
          // Normalize to neutral mid-grey (128) for 'overlay' blending onto dark bib shorts.
          for (let i = 0; i < w * h; i++) {
            const shade = clamp(128 + (grey[i] - mean) * 2.0);
            dst[i * 4] = dst[i * 4 + 1] = dst[i * 4 + 2] = shade;
            dst[i * 4 + 3] = 255;
          }
          ctx.putImageData(out, 0, 0);
        } else if (name === "helmet-vent") {
          // Draw the orthographic crown map with clean bright-white borders for rim/straps UV sampling.
          const pad = 10;
          ctx.fillStyle = "white";
          ctx.fillRect(0, 0, w, h);
          ctx.drawImage(image, pad, pad, w - pad * 2, h - pad * 2);
          const pixels = ctx.getImageData(0, 0, w, h);
          const d = pixels.data;
          for (let y = 0; y < h; y++) {
            for (let x = 0; x < w; x++) {
              const idx = (y * w + x) * 4;
              const v = luma(d, idx);
              // Keep vents crisp charcoal (~46..90) and shell lacquer bright neutral white (~245..255).
              const lifted = v < 180 ? 44 + (v / 180) * 140 : 184 + ((v - 180) / 75) * 71;
              // Fade the outer 8 px border cleanly to 255 so straps/cradle/underside keep vertex colour.
              const edge = Math.min(x, y, w - 1 - x, h - 1 - y);
              const borderBlend = edge < 8 ? 1 - edge / 8 : 0;
              const shade = clamp(lifted * (1 - borderBlend) + 255 * borderBlend);
              d[idx] = d[idx + 1] = d[idx + 2] = shade;
              d[idx + 3] = 255;
            }
          }
          ctx.putImageData(pixels, 0, 0);
        } else {
          // tyre-sidewall: 256 x 64 strip, seamless horizontally for RepeatWrapping around the torus.
          ctx.drawImage(image, 0, 0, image.width, image.height, 0, 0, w, h);
          const src = ctx.getImageData(0, 0, w, h).data;
          const out = ctx.createImageData(w, h);
          const dst = out.data;
          let lo = 255;
          let hi = 0;
          const grey = new Float32Array(w * h);
          for (let y = 0; y < h; y++) {
            for (let x = 0; x < w; x++) {
              const wx = 0.5 - 0.5 * Math.cos((2 * Math.PI * x) / w);
              const sx = (x + (w >> 1)) % w;
              const a = luma(src, (y * w + x) * 4);
              const b = luma(src, (y * w + sx) * 4);
              const v = a * wx + b * (1 - wx);
              grey[y * w + x] = v;
              if (v < lo) lo = v;
              if (v > hi) hi = v;
            }
          }
          const span = Math.max(1, hi - lo);
          for (let y = 0; y < h; y++) {
            for (let x = 0; x < w; x++) {
              const norm = (grey[y * w + x] - lo) / span;
              // Map into 145..250 so sidewall ribs and tread grain read cleanly over dark TYRE vertex colour.
              let shade = clamp(145 + norm * 105);
              if (x < 4 && y < 4) shade = 255;
              const idx = (y * w + x) * 4;
              dst[idx] = dst[idx + 1] = dst[idx + 2] = shade;
              dst[idx + 3] = 255;
            }
          }
          ctx.putImageData(out, 0, 0);
        }

        const quality = name === "bib-lycra" ? 0.68 : 0.72;
        return tile.toDataURL("image/webp", quality).split(",")[1];
      },
      { name, source: "data:image/jpeg;base64," + bytes.toString("base64") },
    );
    const output = Buffer.from(data, "base64");
    if (output.length > MAX_BYTES_EACH)
      throw new Error(`${name} exceeds ${MAX_BYTES_EACH} B (${output.length})`);
    totalBytes += output.length;
    await writeFile(
      new URL(`projects/ride/public/riders/${name}.webp`, root),
      output,
    );
    console.log(name, output.length);
  }
  if (totalBytes >= MAX_BYTES_COMBINED)
    throw new Error(`combined rider detail maps exceed ${MAX_BYTES_COMBINED} B (${totalBytes})`);
  console.log("total", totalBytes);
} finally {
  await browser.close();
}
