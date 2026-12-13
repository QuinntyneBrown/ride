// Runs inside offline Chromium. All source images are passed as local data URLs.
export async function renderTextures({ sources, textures }) {
  const loadImage = (src) =>
    new Promise((res, rej) => {
      const img = new Image();
      img.onload = () => res(img);
      img.onerror = rej;
      img.src = src;
    });

  const makeCanvas = (w, h) => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    return c;
  };

  /**
   * Creates a seamless periodic square tile of size `outSize` by cropping a clean interior
   * region and cross-fading a half-offset copy across the seam band.
   */
  function makeSeamlessTile(img, outSize, cropFrac = 0.62, normalizeMean = null) {
    const srcSize = Math.min(img.width, img.height);
    const crop = Math.round(srcSize * cropFrac);
    const ox = Math.round((img.width - crop) * 0.25);
    const oy = Math.round((img.height - crop) * 0.25);

    const base = makeCanvas(outSize, outSize);
    const bctx = base.getContext('2d');
    bctx.drawImage(img, ox, oy, crop, crop, 0, 0, outSize, outSize);
    const src = bctx.getImageData(0, 0, outSize, outSize).data;

    const out = bctx.createImageData(outSize, outSize);
    const dst = out.data;
    const half = outSize >> 1;

    // Diamond weight: 1 at center, 0 at edges -> seamless toroidal blend.
    for (let y = 0; y < outSize; y++) {
      const wy = 1 - Math.abs((y + 0.5) / half - 1);
      for (let x = 0; x < outSize; x++) {
        const wx = 1 - Math.abs((x + 0.5) / half - 1);
        const w1 = wx * wy;
        const sx = (x + half) % outSize;
        const sy = (y + half) % outSize;
        const wx2 = 1 - Math.abs((sx + 0.5) / half - 1);
        const wy2 = 1 - Math.abs((sy + 0.5) / half - 1);
        const w2 = wx2 * wy2;
        const sum = w1 + w2 || 1;
        const a = w1 / sum;
        const b = w2 / sum;
        const i1 = (y * outSize + x) * 4;
        const i2 = (sy * outSize + sx) * 4;
        dst[i1] = Math.round(src[i1] * a + src[i2] * b);
        dst[i1 + 1] = Math.round(src[i1 + 1] * a + src[i2 + 1] * b);
        dst[i1 + 2] = Math.round(src[i1 + 2] * a + src[i2 + 2] * b);
        dst[i1 + 3] = 255;
      }
    }

    if (normalizeMean !== null) {
      let total = 0;
      for (let i = 0; i < dst.length; i += 4) {
        total += 0.299 * dst[i] + 0.587 * dst[i + 1] + 0.114 * dst[i + 2];
      }
      const mean = total / (outSize * outSize);
      const scale = (normalizeMean * 255) / (mean || 1);
      for (let i = 0; i < dst.length; i += 4) {
        // Gentle contrast around normalized mean so jersey colour stays vibrant.
        for (let c = 0; c < 3; c++) {
          const v = dst[i + c] * scale;
          dst[i + c] = Math.max(0, Math.min(255, Math.round(v)));
        }
      }
    }

    bctx.putImageData(out, 0, 0);
    return base;
  }

  /**
   * Keys out pure/near-white background via border flood-fill (preserving interior white
   * details like sneakers, shirts and flag stripes), plus optional interior sky keying for trees.
   */
  function keyWhiteBackground(img, key) {
    const w = img.width;
    const h = img.height;
    const c = makeCanvas(w, h);
    const ctx = c.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const id = ctx.getImageData(0, 0, w, h);
    const d = id.data;
    if (key === 'alpha') return c;
    if (key === 'white-matte') {
      // Remove the white matte both outside and within the tree. Undo its
      // contribution in partly covered pixels before the atlas is filtered.
      for (let i = 0; i < d.length; i += 4) {
        const min = Math.min(d[i], d[i + 1], d[i + 2]);
        const alpha = Math.min(1, Math.max(0, (234 - min) / 68));
        d[i + 3] = 255 * alpha;
        if (alpha > 0 && alpha < 1) {
          for (let k = i; k < i + 3; k++) d[k] = 255 - (255 - d[k]) / alpha;
        }
      }
      ctx.putImageData(id, 0, 0);
      return c;
    }
    const bg = new Uint8Array(w * h);

    const isNearWhite = (idx, lumThresh, satThresh) => {
      const r = d[idx];
      const g = d[idx + 1];
      const b = d[idx + 2];
      const min = Math.min(r, g, b);
      const max = Math.max(r, g, b);
      return min >= lumThresh && max - min <= satThresh;
    };

    const queue = new Int32Array(w * h);
    let head = 0;
    let tail = 0;
    const push = (x, y) => {
      const p = y * w + x;
      if (bg[p]) return;
      if (isNearWhite(p * 4, 224, 26)) {
        bg[p] = 1;
        queue[tail++] = p;
      }
    };

    for (let x = 0; x < w; x++) {
      push(x, 0);
      push(x, h - 1);
    }
    for (let y = 0; y < h; y++) {
      push(0, y);
      push(w - 1, y);
    }

    while (head < tail) {
      const p = queue[head++];
      const x = p % w;
      const y = (p - x) / w;
      if (x > 0) push(x - 1, y);
      if (x < w - 1) push(x + 1, y);
      if (y > 0) push(x, y - 1);
      if (y < h - 1) push(x, y + 1);
    }

    if (key === 'interior-sky') {
      for (let p = 0; p < w * h; p++) {
        if (!bg[p] && isNearWhite(p * 4, 232, 22)) bg[p] = 1;
      }
    } else if (key === 'border-and-gaps') {
      // Key pure-flat enclosed background pockets (gaps between legs/arms/feathers)
      // while keeping shaded white clothing/shoes/flag stripes intact.
      for (let p = 0; p < w * h; p++) {
        if (!bg[p] && isNearWhite(p * 4, 247, 6)) bg[p] = 1;
      }
    }

    // Clear background and defringe 1-px border against white halo.
    for (let p = 0; p < w * h; p++) {
      if (bg[p]) {
        d[p * 4 + 3] = 0;
      }
    }
    for (let y = 1; y < h - 1; y++) {
      for (let x = 1; x < w - 1; x++) {
        const p = y * w + x;
        if (bg[p]) continue;
        const touchesBg = bg[p - 1] || bg[p + 1] || bg[p - w] || bg[p + w];
        if (!touchesBg) continue;
        const i = p * 4;
        const min = Math.min(d[i], d[i + 1], d[i + 2]);
        const max = Math.max(d[i], d[i + 1], d[i + 2]);
        if (min > 205 && max - min < 32) {
          const alpha = Math.max(0, Math.min(255, Math.round(((245 - min) / 40) * 255)));
          d[i + 3] = alpha;
        }
      }
    }

    ctx.putImageData(id, 0, 0);
    return c;
  }

  function tightBounds(canvas, x0, x1, threshold) {
    const ctx = canvas.getContext('2d');
    const w = x1 - x0;
    const h = canvas.height;
    const d = ctx.getImageData(x0, 0, w, h).data;
    let minX = w;
    let maxX = -1;
    let minY = h;
    let maxY = -1;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        if (d[(y * w + x) * 4 + 3] > threshold) {
          if (x < minX) minX = x;
          if (x > maxX) maxX = x;
          if (y < minY) minY = y;
          if (y > maxY) maxY = y;
        }
      }
    }
    return {
      x: x0 + minX,
      y: minY,
      w: Math.max(1, maxX - minX + 1),
      h: Math.max(1, maxY - minY + 1),
    };
  }

  function drawFitBottom(dstCtx, srcCanvas, sb, dx, dy, dw, dh, pad, subpixel) {
    const aw = dw - pad * 2;
    const ah = dh - pad * 2;
    const scale = Math.min(aw / sb.w, ah / sb.h);
    const round = subpixel ? (v) => v : Math.round;
    const rw = round(sb.w * scale);
    const rh = round(sb.h * scale);
    const rx = dx + round((dw - rw) / 2);
    const ry = dy + dh - pad - rh;
    dstCtx.drawImage(srcCanvas, sb.x, sb.y, sb.w, sb.h, rx, ry, rw, rh);
  }

  /** Finds contiguous horizontal foreground bands separated by fully transparent columns. */
  function findHorizontalBands(canvas, expected) {
    const ctx = canvas.getContext('2d');
    const { width: w, height: h } = canvas;
    const d = ctx.getImageData(0, 0, w, h).data;
    const hasFg = new Uint8Array(w);
    for (let x = 0; x < w; x++) {
      for (let y = 0; y < h; y++) {
        if (d[(y * w + x) * 4 + 3] > 24) {
          hasFg[x] = 1;
          break;
        }
      }
    }
    const bands = [];
    let start = -1;
    for (let x = 0; x <= w; x++) {
      if (x < w && hasFg[x]) {
        if (start < 0) start = x;
      } else if (start >= 0) {
        if (x - start > 40) bands.push([start, x]);
        start = -1;
      }
    }
    if (bands.length === expected) return bands;
    const step = w / expected;
    return Array.from({ length: expected }, (_, i) => [
      Math.round(i * step),
      Math.round((i + 1) * step),
    ]);
  }

  function atlas({ width, height, layers }) {
    if (!layers?.length) throw Error('No atlas layers');
    const result = makeCanvas(width, height);
    const ctx = result.getContext('2d');
    ctx.imageSmoothingQuality = 'high';
    for (const { source, key, cells, padding = 2, boundaries } of layers) {
      if (!['alpha', 'border', 'border-and-gaps', 'interior-sky', 'white-matte'].includes(key))
        throw Error('Unknown keying mode: ' + key);
      const cutout = keyWhiteBackground(images[source], key);
      const bands = boundaries
        ? cells.map((_, i) => [boundaries[i], boundaries[i + 1]])
        : cells.length === 1
          ? [[0, cutout.width]]
          : findHorizontalBands(cutout, cells.length);
      for (const [i, cell] of cells.entries()) {
        const [x, y, w, h] = cell;
        if (
          cell.length !== 4 ||
          !cell.every(Number.isInteger) ||
          x < 0 ||
          y < 0 ||
          x + w > width ||
          y + h > height ||
          padding < 0 ||
          w <= 2 * padding ||
          h <= 2 * padding
        )
          throw Error('Invalid UV rectangle for ' + source);
        const [start, end] = bands[i];
        if (!(start >= 0 && end > start && end <= cutout.width))
          throw Error('Invalid source bounds for ' + source);
        const box = tightBounds(cutout, start, end, key === 'white-matte' ? 31 : 20);
        if (boundaries && (box.x === start || box.x + box.w === end))
          throw Error('Clipped source at boundary in ' + source);
        if (box.w <= 1 || box.h <= 1) throw Error('Empty source cell for ' + source);
        drawFitBottom(ctx, cutout, box, x, y, w, h, padding, key === 'white-matte');
      }
    }
    return result;
  }
  function roadSurface({ source, bake, width: rw, height: rh, size, repeatHeight, crop, blur }) {
    const roadOrigImg = images[bake];
    if (rw % size || rh % repeatHeight || !(repeatHeight > 0))
      throw Error('Tiles must divide the road exactly');
    const road = makeCanvas(rw, rh);
    const rctx = road.getContext('2d');
    const tile = makeSeamlessTile(images[source], size, crop);
    for (let x = 0; x < rw; x += size)
      for (let y = 0; y < rh; y += repeatHeight) {
        rctx.drawImage(tile, 0, 0, size, size, x, y, size, repeatHeight);
      }
    const aspData = rctx.getImageData(0, 0, rw, rh);

    // Draw original road bake and a gently blurred copy to suppress radial shadow spikes.
    const origC = makeCanvas(rw, rh);
    const octx = origC.getContext('2d');
    octx.drawImage(roadOrigImg, 0, 0, rw, rh);
    const origPx = octx.getImageData(0, 0, rw, rh).data;

    const blurC = makeCanvas(rw, rh);
    const blctx = blurC.getContext('2d');
    blctx.filter = 'blur(' + blur + 'px)';
    blctx.drawImage(roadOrigImg, 0, 0, rw, rh);
    const blurPx = blctx.getImageData(0, 0, rw, rh).data;

    const outPx = aspData.data;
    for (let i = 0; i < outPx.length; i += 4) {
      const or = origPx[i];
      const og = origPx[i + 1];
      const ob = origPx[i + 2];
      const br = blurPx[i];
      const bg = blurPx[i + 1];
      const bb = blurPx[i + 2];

      // Detect yellow double-center paint or bright white edge paint in the original bake.
      const isYellowPaint = or > 145 && og > 130 && ob < 110 && or - ob > 40;
      const isWhitePaint = or > 175 && og > 175 && ob > 170;

      if (isYellowPaint || isWhitePaint) {
        // Keep road paint crisp while letting subtle asphalt aggregate grain show through.
        outPx[i] = Math.round(or * 0.85 + outPx[i] * 0.15);
        outPx[i + 1] = Math.round(og * 0.85 + outPx[i + 1] * 0.15);
        outPx[i + 2] = Math.round(ob * 0.85 + outPx[i + 2] * 0.15);
      } else {
        // Smooth shadow factor from blurred bake (lit asphalt in original is ~112 luma).
        const lum = 0.299 * br + 0.587 * bg + 0.114 * bb;
        const shade = Math.max(0.48, Math.min(1.12, lum / 108));
        // Subtle cool-blue tint in tree shadows, warm August sun on lit tarmac.
        const shadowAmt = Math.max(0, 1 - shade);
        const rMul = shade * (1 - shadowAmt * 0.06) * 1.04;
        const gMul = shade * (1 - shadowAmt * 0.02) * 1.03;
        const bMul = shade * (1 + shadowAmt * 0.08) * 1.02;
        outPx[i] = Math.max(0, Math.min(255, Math.round(outPx[i] * rMul)));
        outPx[i + 1] = Math.max(0, Math.min(255, Math.round(outPx[i + 1] * gMul)));
        outPx[i + 2] = Math.max(0, Math.min(255, Math.round(outPx[i + 2] * bMul)));
      }
    }
    rctx.putImageData(aspData, 0, 0);

    return road;
  }
  const images = Object.fromEntries(
    await Promise.all(
      Object.entries(sources).map(async ([name, url]) => [name, await loadImage(url)]),
    ),
  );
  const outputs = {};
  for (const [name, recipe] of Object.entries(textures)) {
    const { kind, source, size, crop, mean, quality } = recipe;
    if (
      kind !== 'tile' &&
      ![recipe.width, recipe.height].every((n) => Number.isInteger(n) && n > 0)
    )
      throw Error('Invalid dimensions for ' + name);
    if (!(quality >= 0 && quality <= 1))
      throw Error('Expected quality between 0 and 1 for ' + name);
    if (
      kind !== 'atlas' &&
      (!Number.isInteger(size) || size < 2 || size % 2 || !(crop > 0 && crop <= 1))
    )
      throw Error('Expected even tile size and crop in (0,1] for ' + name);
    let canvas;
    if (kind === 'atlas') canvas = atlas(recipe);
    else if (kind === 'tile') canvas = makeSeamlessTile(images[source], size, crop, mean);
    else if (kind === 'road') canvas = roadSurface(recipe);
    else throw Error('Unknown texture kind: ' + kind);
    outputs[name] = canvas.toDataURL('image/webp', quality).split(',')[1];
  }
  return outputs;
}
