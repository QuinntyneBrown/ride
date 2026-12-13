# Regional foliage (#2665)

Run `node tools/blender/foliage/pack.mjs` from the repository root after installing the frontend dependencies and Playwright Chromium. The packer uses local files only.

## Central Park Loop

[Park Drive references](../../../docs/worlds/centralpark/SOURCES.md) 01–06, 12–13 and 15 establish the scale of the trees beside the lanes. The [original Nano Banana sheet](../caribana/pilot-sources/trees-sheet-raw.jpg) and [pilot art guide](../../../docs/worlds/caribana/art-guide.md) supply the two tree portraits. The recorded prompt summary calls for a 16:9 sheet with a broad sugar maple on the left and upright green ash or elm on the right, in August sunlight against shadowless white.

The maple crosses the centre of the 1344 × 756 source, so split the sheet at x = 735 in the gap between the two trees. Clear white sky inside both crowns as well as the outside background. Remove white from partially transparent edge colours before scaling. Fit each tree to the bottom of a 640 px square with an eight-pixel transparent margin. The existing crossed planes sample the two halves of `centralpark-canopy.webp`. The 1280 × 640 atlas is 149,916 bytes, down from 217,486 bytes at 1024 × 512. The course uses the same mesh batches, material, alpha threshold and skyline.
