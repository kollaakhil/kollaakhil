# Baby Toy Phone — a chunky pretend-play handset for the AnyCubic Cobra 3

`baby-toy-phone.stl` is a single-piece toy mobile phone: thick enough to
fill a small hand, with twelve big domed buttons to press, a recessed
screen, and an earpiece groove. Generated procedurally by
[`generate.py`](generate.py) (pure Python — no CAD software required).

![preview](preview.png)

*(Two-tone colouring in the preview is just to show the shape — it prints
in whatever single colour you load.)*

## Design

| | |
|---|---|
| Body | 58 mm wide x 105 mm long x 18 mm thick |
| Corners | 12 mm radius, 4 mm round-over on the top edge |
| Buttons | 12 domes (3 x 4), 11 mm across, 3 mm proud |
| Screen | 44 x 30 mm, recessed 1.5 mm with soft walls |
| Volume | ~106 cm³ solid |

- **One solid piece.** Nothing snaps off, no assembly, no small parts.
- **No holes anywhere.** Deliberately: a strap hole invites attaching a
  cord, and cords near infants are a strangulation hazard.
- **Nothing sharp.** Every feature is a smooth dome or a soft-walled
  recess; all four corners and the top perimeter are rounded.
- **Too big to swallow.** At 58 mm across its smallest face dimension it
  will not pass a 31.7 mm small-parts cylinder.
- **Verified watertight** — 0 non-manifold edges, 0 degenerate triangles,
  0 winding conflicts, and a positive signed volume matching the intended
  solid, so slicers see a clean closed mesh.

## Printing on the AnyCubic Cobra 3

- **Orientation:** exactly as the file sits — flat back on the bed,
  buttons up.
- **Supports:** none. The back is flat and every top feature is a dome or
  a gentle recess, so there is no downward-facing surface anywhere above
  the base.
- **Layer height:** 0.2 mm.
- **Walls:** 4–5 perimeters, and 4+ top/bottom layers so the buttons feel
  solid rather than hollow.
- **Infill:** high — 60–100%. At 100% this uses roughly 130 g of
  filament and gives the toy a satisfying heft. Below ~40% it starts to
  sound hollow when tapped.
- **Material:** PLA or PETG. Sand the layer lines lightly and knock the
  bottom edge down with a few passes before handing it over.

## ⚠️ Safety note

A 3D print is **not** a certified children's toy, and this one has had no
toy-safety testing (drop, torque, choke-tube, flammability, phthalate or
heavy-metal screening). Specific to FDM:

- Layer lines trap bacteria and the part cannot be sterilised or run
  through a dishwasher.
- Most filament is not food-grade certified even when sold as "food
  safe", and hot-end and nozzle wear can leave metal traces.
- Layer adhesion can fail under sustained chewing or a hard throw, which
  could shed a fragment even though the design has no small parts.

Treat it as a **supervised** pretend-play toy for a child old enough to
hold and press things — not a teether, and not something to leave with a
baby unattended or in a cot. For unsupervised or mouthing-stage use, buy a
certified toy.

## Regenerating

```
python3 generate.py       # writes baby-toy-phone.stl
python3 render_preview.py # writes preview.png
```

All dimensions are constants at the top of `generate.py`. Useful knobs:
`BTN_R` / `BTN_H` for button size and travel feel, `BTN_COLS` / `BTN_ROWS`
for the keypad layout, `THICK` for grip thickness, and `N_DIR` /
`N_INNER_TOP` for mesh resolution.
