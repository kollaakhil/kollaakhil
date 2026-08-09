# Baby Flower Dome — a chunky sensory toy for the AnyCubic Cobra 3

`baby-flower-dome.stl` is a single-piece, flower-petaled dome designed to be
big, smooth, and satisfying for a small child to bat, roll, and grab —
generated procedurally by [`generate.py`](generate.py) (pure Python, no
external CAD tools needed).

## Design

- **Shape**: a hemisphere with 8 smooth petal ridges running from the flat
  base up to a single rounded apex, like a scalloped dome/pumpkin.
- **Size**: ~80mm across at the petal tips, ~56mm across at the petal
  valleys, 34mm tall.
- **Single solid piece** — nothing to snap off, no small parts, no seams
  or joints.
- **Flat base** — sits stably on a table and prints support-free, since
  the radius shrinks monotonically from the base to the apex.
- **Watertight mesh** — verified: every edge is shared by exactly two
  triangles, and the mesh has consistent outward-facing normals.

## Printing on the AnyCubic Cobra 3

- Orientation: print as-is, flat base down — no supports needed.
- Layer height: 0.2mm is fine for this size/shape.
- Infill: 100% (or as high as practical) recommended for durability and
  weight/heft in small hands — this is a toy that will be dropped, gnawed
  on, and thrown.
- Walls/perimeters: at least 4-5 to avoid a hollow-sounding/thin shell.
- Consider printing in food-safe/toy-safe PLA or PETG, and doing a light
  sand pass over the layer lines before giving it to a child.

## ⚠️ Safety note

3D-printed parts are **not** certified children's toys and shouldn't be
treated as one for unsupervised use by an infant:

- FDM prints have visible layer lines and can harbor bacteria, aren't
  dishwasher/sterilization-safe, and most filaments aren't food-grade
  certified even when marketed as "food safe."
- Layer adhesion can fail under enough force/chewing, which could shed
  small fragments even though this design has no small parts by itself.
- No standard toy-safety testing (drop, choke-tube, flammability, etc.)
  has been done on this design.

Treat this as a supervised sensory/display toy — great for tummy-time
rolling, batting, and grabbing under an adult's eye — not as a substitute
for a certified, store-bought infant toy.

## Regenerating

```
python3 generate.py
```

Tune `R_BASE`, `HEIGHT`, `BUMP_AMOUNT`, or `N_BUMPS` at the top of
`generate.py` to resize the toy or change the petal count/depth.
