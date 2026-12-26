# Known issues

## Burn-down status (2026-12-26)

5 KI rows (KI-1..KI-5) — 0 fixed, 5 accepted/documented, 0 open.
Version v0.1.0 (Blood 0.0.19); evidence: fresh workspace copy
`blood check .` + `BLOOD_NO_VERDICT_CACHE=1 blood test .` 17/17 passed, plus
the Phase 0/1 scratch gpu3d renders reviewed for vision notes.

### Open (0)

### Fixed (0)

### Verified / resolved by investigation (0)

### Accepted / documented (5)

- **KI-1 — Opaque geometry only; no alpha cards, leaf textures or UV maps.**
  All foliage is closed faceted solids with UV `[0, 0]`; gpu3d v0.9 has no
  alpha-test/masked material. Leaf/needle detail is approximated by 4–5-sided
  blobs (8/10 tris) and 18-tri drooping boughs.
- **KI-2 — Stylized low-poly look at hero closeup.** Vision review of the
  scratch sheets rated the set "conditionally acceptable as a detailed
  stylized low-poly vegetation set" for mid/far distance, with residual
  weaknesses: hero broadleaf crown still reads as stacked clumps, columnar
  crowns beaded/pinched, a few conifer upper tiers plate-like, shrub clumps
  simple. Opaque low-poly clumps are the chosen direction; photoreal
  foliage/leaf cards are out of scope.
- **KI-3 — Triangle/vertex budgets and flat-shading cost.** Near tri ranges
  (128-seed dev sweep): broadleaf 1720–2698, conifer 992–1748, shrub 360–638,
  columnar 1090–1744; far LOD is 36 tris (trees) / 24 tris (shrub) in one
  slot. 120-tree mixed batch measured 99,998 tris (≤ 150k gate, ≤ 8 draws).
  Flat shading duplicates each triangle's vertices (verts = 3 × tris).
- **KI-4 — Shade and tint happen before gpu3d tint slots.** Foliage uses 6
  quantized shade bands (`shade_slot`, slots 2..7) plus bark slots 0/1, so
  batching yields ≤ 8 draws and no per-instance tint. Adjacent blobs can pop
  between bands when an instance's `shade` bias changes; renderers must apply
  `slot_tint(s)` as a linear `MeshOpts.tint` on white/untextured albedo.
- **KI-5 — Procedural support/ground contact and simplified far LOD.**
  Clusters are anchored by construction at branch endpoints/along limbs but
  not collision-checked against branch prisms; shrub mound clump bottoms can
  dip slightly below y = 0 (bounds min_y > −0.8 asserted; typically ~−0.1).
  Far LOD is a single-slot 24–36-tri lean-offset cone with no separate trunk
  or slot-per-branch detail, so near/far silhouettes differ and LOD switching
  is left to the caller via `lod_for_distance`.

## Table

| ID | Found | Severity | What breaks | Where | How found |
| --- | --- | --- | --- | --- | --- |
| KI-1 | 2026-12-26 | Low | No leaf cards/textures; foliage is opaque flat-shaded clumps | `src/flora.blood` `blob`/`bough`, README Limits | Phase 0 spike + library design (gpu3d v0.9 opaque-only) |
| KI-2 | 2026-12-26 | Low | Hero-closeup realism: stacked clump crown, columnar beading, plate-like upper conifer whorls | `build_broadleaf`/`build_columnar`/`build_conifer` | Vision review of `flora_trees_day.png` / `flora_closeup.png` (scratch renders) |
| KI-3 | 2026-12-26 | Low | Budgets pin the current recipes; vertex count 3× triangle count | README species table; `tests/fixtures/flora_measured.json` | 128-seed dev sweep + 17-test suite |
| KI-4 | 2026-12-26 | Low | Quantized foliage shade bands and ≤ 8 draws; no per-instance tint | `slot_tint`, `shade_slot`, `build_tree` slot assignment | Contract design + tests |
| KI-5 | 2026-12-26 | Low | No branch/clump collision check; slight shrub ground dip; simplified far silhouette | `build_shrub_mound`, `lod_tree3`/`lod_mound2` | Bounds topology test + measured fixture |
