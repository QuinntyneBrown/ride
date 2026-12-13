// Pack regional foliage offline from its sheet. Run node tools/blender/foliage/pack.mjs.
import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";

const frontend = new URL("../../../frontend/", import.meta.url);
const { chromium } = createRequire(new URL("package.json", frontend))(
  "playwright",
);
const sheets = [
  {
    source: "../caribana/pilot-sources/trees-sheet-raw.jpg",
    output: "centralpark-canopy.webp",
    // The maple extends across the middle of the sheet. Split in the clear sky between crowns.
    boundaries: [0, 735, 1344],
    size: 640,
    quality: 0.78,
  },
];
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  for (const sheet of sheets) {
    const source = await readFile(new URL(sheet.source, import.meta.url));
    const data = await page.evaluate(
      async ({ source, boundaries, size, quality }) => {
        const image = new Image();
        image.src = source;
        await image.decode();
        const sheet = document.createElement("canvas");
        sheet.width = image.width;
        sheet.height = image.height;
        const ctx = sheet.getContext("2d");
        ctx.drawImage(image, 0, 0);
        const pixels = ctx.getImageData(0, 0, image.width, image.height);
        const rgba = pixels.data;
        // Remove the white matte both outside and within the tree. Undo its
        // contribution in partly covered pixels before the atlas is filtered.
        for (let i = 0; i < rgba.length; i += 4) {
          const min = Math.min(rgba[i], rgba[i + 1], rgba[i + 2]);
          const alpha = Math.min(1, Math.max(0, (234 - min) / 68));
          rgba[i + 3] = 255 * alpha;
          if (alpha > 0 && alpha < 1) {
            for (let k = i; k < i + 3; k++)
              rgba[k] = 255 - (255 - rgba[k]) / alpha;
          }
        }
        ctx.putImageData(pixels, 0, 0);
        const atlas = document.createElement("canvas");
        atlas.width = size * (boundaries.length - 1);
        atlas.height = size;
        const out = atlas.getContext("2d");
        out.imageSmoothingQuality = "high";
        const pad = 8;
        for (let tile = 0; tile < boundaries.length - 1; tile++) {
          let left = image.width,
            top = image.height,
            right = -1,
            bottom = -1;
          for (let y = 0; y < image.height; y++) {
            for (let x = boundaries[tile]; x < boundaries[tile + 1]; x++) {
              if (rgba[4 * (y * image.width + x) + 3] < 32) continue;
              left = Math.min(left, x);
              right = Math.max(right, x);
              top = Math.min(top, y);
              bottom = Math.max(bottom, y);
            }
          }
          if (
            right < left ||
            left === boundaries[tile] ||
            right === boundaries[tile + 1] - 1
          )
            throw Error("Missing or clipped crown " + tile);
          const w = right - left + 1,
            h = bottom - top + 1;
          const scale = (size - pad * 2) / Math.max(w, h);
          out.drawImage(
            sheet,
            left,
            top,
            w,
            h,
            tile * size + (size - w * scale) / 2,
            size - pad - h * scale,
            w * scale,
            h * scale,
          );
        }
        return atlas.toDataURL("image/webp", quality).split(",")[1];
      },
      {
        ...sheet,
        source: "data:image/jpeg;base64," + source.toString("base64"),
      },
    );
    const bytes = Buffer.from(data, "base64");
    await writeFile(
      new URL("projects/ride/public/courses/" + sheet.output, frontend),
      bytes,
    );
    console.log(sheet.output, bytes.length);
  }
} finally {
  await browser.close();
}
