// Offline rider maps, derived from the Caribana Nano Banana fabric and carbon sheets.
// From the repository root run node tools/blender/rider-detail.mjs.
import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const root = new URL("../../frontend/", import.meta.url);
const { chromium } = createRequire(new URL("package.json", root))("playwright");
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  for (const name of ["bib-lycra", "helmet-vent", "tyre-sidewall"]) {
    const sheet = name === "bib-lycra" ? "jersey-fabric" : "carbon-weave";
    const bytes = await readFile(
      new URL(`caribana/pilot-sources/${sheet}-raw.jpg`, import.meta.url),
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
        ctx.drawImage(image, 0, 0, w, h);
        const pixels = ctx.getImageData(0, 0, w, h);
        const values = pixels.data;
        let mean = 0;
        for (let i = 0; i < values.length; i += 4) mean += values[i] / (w * h);
        for (let y = 0; y < h; y++) {
          for (let x = 0; x < w; x++) {
            const i = (y * w + x) * 4;
            const grain = values[i] - mean;
            let shade = 130 + grain * 1.6 + 12 * Math.cos(Math.PI * (x + y));
            if (name === "helmet-vent") shade = 245 + grain * 0.28;
            if (name === "tyre-sidewall") {
              const side = Math.abs(Math.sin((2 * Math.PI * y) / h));
              const rib = Math.cos(2 * Math.PI * (x / 8 + y / h));
              shade = 155 + grain * 0.6 + side ** 6 * (68 + rib * 35);
              if (x < 5 && y < 5) shade = 255;
            }
            values.fill(shade, i, i + 3);
          }
        }
        ctx.putImageData(pixels, 0, 0);
        if (name === "helmet-vent") {
          // Recesses follow the five longitudinal openings of the road shell.
          for (const offset of [-2, -1, 0, 1, 2]) {
            const x = w / 2 + offset * 42;
            const start = 38 + Math.abs(offset) * 13;
            ctx.beginPath();
            ctx.roundRect(x - 8, start, 16, 218 - start, 8);
            ctx.strokeStyle = "white";
            ctx.lineWidth = 5;
            ctx.stroke();
            ctx.fillStyle = "#393939";
            ctx.fill();
          }
        }
        return tile.toDataURL("image/webp", 0.66).split(",")[1];
      },
      { name, source: "data:image/jpeg;base64," + bytes.toString("base64") },
    );
    const output = Buffer.from(data, "base64");
    if (output.length > 15000)
      throw new Error(`${name} exceeds 15 kB (${output.length})`);
    await writeFile(
      new URL(`projects/ride/public/riders/${name}.webp`, root),
      output,
    );
    console.log(name, output.length);
  }
} finally {
  await browser.close();
}
