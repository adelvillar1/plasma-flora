# Known issues

## Burn-down status (2026-12-26)

12 KI rows (KI-1..KI-12) — 2 fixed (KI-1 opaque-only representation replaced
by textured cutout cards + bark; KI-7 residual grammar limits addressed by the
v0.4.0 card rewrite, with new residuals recorded), 10 accepted/documented, 0
open.
Version v0.4.0 (Blood 0.0.19); evidence: fresh workspace copy `blood check .`
+ `BLOOD_NO_VERDICT_CACHE=1 blood test .` 32/32 passed, 128-seed dev sweeps,
and the v0.4.0 scratch gpu3d v0.10.0 renders
(`~/.hermes/cache/scratch/wave8-flora-v4/out/flora_v4_*.png`) reviewed over
multiple vision rounds (see `tests/fixtures/NOTES.md`).

### Open (0)

### Fixed (2)

- **KI-1 — Opaque geometry only; no alpha cards, leaf textures or UV maps.**
  Fixed in v0.4.0: leaf-cluster RGBA8 atlases with transparent background and
  bark textures are generated in pure pixel code (`src/textures.blood`), and
  near/mid trees are textured bark meshes plus alpha-cutout leaf cards
  (`src/cards.blood`). The legacy opaque geometry remains available as
  `build_tree_legacy` / `tree_batch_add`.
- **KI-7 — Procedural grammar limits at hero closeup (v0.3.0 review).**
  Addressed in v0.4.0 by replacing opaque mass lobes, folded leaf blades and
  planar conifer boughs with twig-spray leaf cards (oak lobed, maple palmate,
  ovate), V-pair needle-bough cards, pine needle-tuft cards, a crown-envelope
  card fill and species bark textures. Residuals are documented in KI-9..KI-12.

### Verified / resolved by investigation (0)

### Accepted / documented (10)

- **KI-2 — Stylized look at hero closeup; card construction remains visible.**
  v0.4.0 is a large leap over v0.3.0's faceted opaque trees: leaves now read
  as lobed oak, palmate maple, ovate, fir/spruce needle boughs, pine tufts and
  small-leaf sprays with veins and bark. Vision review of the final sheets
  (v0.4.0 final round): broadleaf ~2.5–3/5 (recognisable oak sprays at the
  perimeter, interior merges into dense green, some lopsided/tiered crown);
  conifer ~2.5/5 (upper crown promising, mid/lower crown still gappy/sparse);
  maple ~3/5 (dense lower crown, upper leader still broken with an isolated top
  tuft); pine ~3–3.5/5 (clear tall trunk 4–4.5, crown 3.5, tufts read as
  needle clusters); columnar ~3/5 (fuller middle, fragmented upper spire);
  shrub ~3–3.5/5 (full, dense central mass, flat perimeter cards); in-scene
  ~3/5 (readable variety, overlapping clusters, weak ground contact). At
  mid/game distance the set reads ~3.5–4/5. It is still a stylized card-based
  asset, not a photoreal hero tree; the scratch rig's featureless white ground
  and hard horizon exaggerate grounding defects.
- **KI-3 — Triangle/vertex budgets and card counts.** Near 128-seed ranges:
  broadleaf 1866–3208, conifer 1864–4002, shrub 524–832, columnar 1753–2663,
  maple 2190–3610, pine 2250–3690, bare 814–1712 (budget bounds in README).
  Mid 24-seed: 458–554 / 462–582 / 118–160 / 389–521 / 506–602 / 754–994 /
  268–292. Far 36–50 tris. Card tris: 1132–2080 (broadleaf), 1340–2944
  (conifer), 324–640 (shrub), 964–1484 (columnar), 1276–2196 (maple),
  1048–1788 (pine), 0 (bare) → 283–736 crossed pairs per tree. Bark tris
  524–1902. 120-tree mixed 3-LOD v4 batch = **71,439 tris** (near 45,203, mid
  23,918, far 2,318), 182,401 verts, 32 groups (≤ 150k budget); 120 near-only
  = 258,890 tris, 631,914 verts, 30 groups; 20-tree in-scene sheet = 44,639
  tris, 26 groups.
- **KI-4 — Shade and tint happen before gpu3d.** Far silhouettes keep the
  10-slot tint table (`slot_tint`, ≤ 10 draws in `TreeBatch`). Textured cards
  use 4 shade bands (`card_shade_tint`) applied as `MeshOpts.tint` on atlas
  albedo (not the absolute `slot_tint` values), so card draw groups are per
  `(atlas, band)`; no per-instance tint and no per-card tint beyond the 4
  bands. Adjacent cards can still pop between bands.
- **KI-5 — Grounding, anchors and far-silhouette simplification.** Cards are
  anchored at branch/twig points and the invariant is measured:
  `tree_anchor_stats` reports `stray == 0` over 128-seed sweeps for all
  species (worst `max_dist / crown_r` broadleaf 0.326, conifer 0.228, shrub
  0.261, columnar 0.225, maple 0.242, pine 0.223; tolerance 0.45). Root skirt
  and buttress roots dip below y = 0 to seat trunks in terrain; card centres
  are clamped to y ≥ 0.70 * card size. Far LOD keeps the v0.3 convex 3-ring/2-ring
  crown + bark trunk.
- **KI-6 — LOD ratio and far silhouette pop.** Mid vs near bbox over 128
  seeds: height ratio 0.90–1.34 (shrub 0.90–1.34), width ratio 0.46–1.45; far
  height 0.71–1.03, width 0.46–1.32. Mid LOD keeps the same edge-based textures
  with 1.45× larger cards and fewer clusters, so it reads as the same tree with
  coarser foliage; far LOD drops to an opaque tint-only silhouette and
  visibly pops (convex, uniform dark green) — also reviewed on
  `flora_v4_lod_compare.png` (LOD coherence ~2–2.5/5: near/mid coherent,
  far LODs read as unrelated shapes).
- **KI-8 — Scratch render framing/environment presentation.** The scratch rig
  is still the v0.3 day rig: flat blue sky, hard horizon, untextured pale
  ground, no contact AO. Vision reviews repeatedly cite weak grounding/contact
  shadows and pale fragmented shadows as the largest non-foliage complaint; the
  diagnostic rig is scratch-only and flora has no GPU dependency.
- **KI-9 — Card flatness / single-layer reads at closeup.** Cards are
  crossed pairs (2 quads) or single-quad conifer boughs; some cards are seen
  face-on as flat fans and edge-on cards collapse to slivers or vanish,
  creating holes at the perimeter. The normal blend (`CARD_NORMAL_OUTWARD =
  0.72`) softens card lighting but does not create volume; no curvature or
  alpha-to-coverage exists in gpu3d v0.10.0.
- **KI-10 — Mixed-scene draw groups exceed the ~10 target.** A draw is one
  per non-empty bark kind (≤ 6) + one per non-empty `(leaf atlas, shade band)`
  (≤ 24) + far tint slots (≤ 10). Single-species scenes are ≤ 5 draws and
  far-only batches stay ≤ 10, but the mixed 120-tree 3-LOD batch measures 32
  groups. Reducing further would require baking shade into the atlases or
  packing all species into one texture.
- **KI-11 — Alpha cutout quality: hard edges, no mipmaps, shimmer.** gpu3d
  alpha test is binary at one cutoff per draw; textures have no mipmaps, so
  fine needles/leaf fringes alias and shimmer at distance, and dark cutout
  fringes are visible. Edge texels carry leaf colour (straight alpha) to limit
  dark halos. Far LOD avoids cutout shimmer by leaving cards out.
- **KI-12 — Crown architecture residuals.** Vision review finds remaining
  lopsided/tiered crowns: maple's upper crown still has a bare leader gap and
  isolated top tuft; conifer mid/lower crown remains sparse on some seeds;
  columnar upper spire breaks into beads; broadleaf can be right-heavy with a
  low shelf; shrubs remain lumpy with protruding flat cards. Single-quad conifer
  boughs and 4-band shading still allow interior darkening to crush at
  overlapping cores.

## Table

| ID | Found | Severity | What breaks | Where | How found |
| --- | --- | --- | --- | --- | --- |
| KI-1 | 2026-12-26 | Medium | No alpha cards/textures; opaque flat-shaded masses with folded leaf/needle blades only | `leaf`, `needle_fan`, near recipes, README Limits | Phase 0 spike + v0.3.0 render review; **fixed v0.4.0** |
| KI-2 | 2026-12-26 | Low | Stylized look at hero closeup; visible card flatness and tiered crowns | `src/cards.blood` recipes | Vision review of `flora_v4_*_sheet.png`, `flora_v4_closeup_*.png`, `flora_v4_inscene.png`, `flora_v4_lod_compare.png` |
| KI-3 | 2026-12-26 | Low | Budgets pin current recipes; card/bark counts per species | README budget tables; `tests/fixtures/flora_v4_measured.json` | 24-seed tests + 128-seed dev sweep + measured dump |
| KI-4 | 2026-12-26 | Low | 10 tint slots for far; 4 card shade bands for textured near/mid; no per-instance tint | `slot_tint`, `card_shade_tint`, `card_shade_band` | Contract design + tint/slot tests |
| KI-5 | 2026-12-26 | Low | No collision checks; intentional below-ground root dip; convex far silhouette | `bark_root_skirt`, `bark_buttress_roots`, `build_far`, `tree_anchor_stats` | Bounds/topology/anchor tests + measured fixture |
| KI-6 | 2026-12-26 | Low | Mid/far bbox family and far silhouette pop | `build_v4_*`, `build_far`, `lod_for_distance` | 128-seed bbox ratio sweep + LOD-compare vision review |
| KI-7 | 2026-12-26 | Medium | Residual hero-closeup grammar limits (crown gaps, planar boughs, blocky tufts, angular leaf shards, simple knots) | `build_broadleaf`…`build_bare` (v0.3) | v0.3.0 vision rounds; **addressed v0.4.0** (residuals KI-9..KI-12) |
| KI-8 | 2026-12-26 | Low | In-scene diagnostic composition: overlaps, tiny specks, blank ground, weak/blocky shadows | Scratch `floratest` harness (not flora) | Vision review of `flora_v4_inscene.png` (~3/5) |
| KI-9 | 2026-12-26 | Low | Flat-face card fans, edge-on slivers, perimeter holes | `add_card_style`, `emit_card_quad`, `add_bough_cards` | Vision review rounds 1–6 + `card_normal_alignment` probes |
| KI-10 | 2026-12-26 | Low | Mixed 120-tree batch uses 32 draw groups (bark kinds + atlas×band + far slots) | `FoliageBatch`, `foliage_batch_draw_groups` | 128-seed sweep + measured fixture |
| KI-11 | 2026-12-26 | Low | Hard binary alpha edges, no mipmaps → aliasing/shimmer; dark fringe at cutout | `src/textures.blood` atlases, gpu3d `alpha_test` | Vision review; gpu3d v0.10 README limits |
| KI-12 | 2026-12-26 | Low | Crown architecture residuals (maple upper gap, conifer mid gaps, columnar upper spire, broadleaf lobsidedness, shrub lumpiness) | `build_v4_*`, `add_crown_shell` | Final-round vision reviews of closeups |
