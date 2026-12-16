# Course scenery

Each JSON file opts one course into the Three.js landscape renderer. Choose model
names from the Blender library, a lighting palette from `landscape.ts` and the
side of the route. The `widths` pair gives left and right clearances in metres
from the centre line, including any adjacent lanes. Use `wide` for overrides
over individual stretches, `skip` for tunnels and `until` for a model's last
station. Set `lap` only when the geometry repeats along the route.

From the repository root with the frontend dependencies installed, rebuild a
course’s placements after changing its profile or mesh.

```sh
node tools/blender/build_landscape.mjs frontend/projects/ride/public/courses "$COURSE_ID"
```

The course builder runs this step automatically. It intersects the finished
course mesh at seeded positions, rejecting gaps and obstructions, then stores
sorted distance, lateral offset and height triples. Review the near shoulder,
junctions, bridges and the lap seam in both graphics tiers. Only the models
near the rider are instanced. Streets with their own moving road use the same
library but place the models directly in street coordinates.

To change the shared models, edit the scenic Python modules and run

```sh
blender -b --factory-startup --python-exit-code 1 --python tools/blender/build_scenic_library.py
```

This refreshes the editable scene under `tools/blender/scenes` and the
meshopt-compressed GLB in `frontend/projects/ride/public/worlds`. Model origins
are at grade, and colours are stored on the vertices.
