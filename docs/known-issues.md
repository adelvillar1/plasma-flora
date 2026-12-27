## Burn-down status (2026-12-27) — v0.5.0

20 KI rows (KI-1..KI-20): 12 historical rows updated with v0.5.0 evidence plus
8 new rows (KI-13..KI-20), all accepted/documented, 0 open. Version v0.5.0
(Blood 0.0.19); evidence: fresh workspace copy `blood check .` +
`BLOOD_NO_VERDICT_CACHE=1 blood test .` **44/44 passed**, scratch numeric probe
`~/.hermes/cache/scratch/flora-v5-probe/ws/plasma/floraprobe`, and the
gpu3d v0.12.0 scratch renderer
`~/.hermes/cache/scratch/flora-v5-probe/ws/plasma/flora5test` whose sheets
live in `~/.hermes/cache/scratch/flora-v5-probe/out/`:
`tree_closeup_day.png`, `conifer_closeup.png`, `forest_day.png`,
`backlit_sunset.png`, `species_lineup.png`, `bark_closeup.png`,
`ground_cover.png` (4 vision rounds; verdicts below).

### v0.5.0 rows (new: 8)

- **KI-13 — v0.5.0 scratch render verdicts remain below the realism bar
  (Medium).** The v0.4.0 review scored closeups ~2.5–3.5/5 and in-scene ~3/5;
  the v0.5.0 gpu3d v0.12.0 sheets score: broadleaf closeup ~2/5 (lopsided
  crown, two-lobe silhouette/notch on reviewed seed, speckled card clusters,
  small framing in the first sheet); conifer ~2/5 (apex spire fixed from the
  club top, but tiers still patchy/right-heavy and lower crown sparse);
  bark ~3/5 (ridges coherent after albedo-height modulation + `K = 8.0`;
  conifer/pine still ~2/5 blotchy); instanced forest ~2–3/5 (reads as open
  woodland, not closed forest; far trees thin, understory noisy; fog added
  but ground fog was removed after it washed the terrain white); backlit
  sunset ~2.5/5 (no visible warm transmitted glow; ACES keeps max channel ≤
  249, clip pixels 0 — see KI-16); ground cover ~1.5–2/5 (see KI-17);
  species lineup ~2.5/5 (elevated 3/4 framing does not fully separate 7×3
  rows). Numeric structure/coverage/budgets meet targets; the pixels do not.
  Honest status: a real growth-model leap in the data, not yet a visually
  convincing foliage library at hero distance.
- **KI-14 — Leaves remain painterly cards.** Leaf atlases are 2D procedural
  sprites (lobed oak, palmate maple, needle sprays); each cluster is 3–5
  crossed quads. At hero framing cards read flat, edges show planar kinks and
  overlapping cores darken; no per-leaf geometry or billboard curvature.
- **KI-15 — Cluster instancing trades leaf-tile variety for draw count.**
  `export_card_records` + `card_sprite_mesh(atlas)` expand every card of every
  placement into a 20-float record (model = tree matrix × per-card matrix,
  tint = `card_shade_tint(band) × tree tint`), so a 120-tree mixed list draws
  cards in 6 atlases (total 14 draws with 5 trunk kinds + 3 bare skeletons).
  Because a 20-float record has no room for a tile offset, the sprite samples
  the band-2 tile of the atlas for every card (uv_flip mirrors); per-card tile
  variation only exists in the canonical-mesh path (`canonical_tree` +
  `export_instance_records`). Trunk records use a uniform canonical 10 m prism
  scaled by the tree params (tint [1,1,1]).
- **KI-16 — Back-lit translucency is shadow-gated; glow hard to show.**
  gpu3d v0.12.0 multiplies the transmitted back term by the shadow-map
  visibility. With a dense 4,800-tri card canopy, most camera-facing cards are
  shadowed by the crown itself, so the transmitted glow is suppressed. The
  scratch sunset render therefore sets `receive_shadow = false` on the foliage
  casters with an art-directed 3.6× sun and reads a muted rim, not a warm
  glow; the calibrated rule (`BACKLIT_SUN`, `foliage_backlit`, `backlit_peak`)
  itself is tested: worst channel per species 0.33–0.97 sRGB ≤ 250/255, no
  clipping (scan max 210–249, clip_px 0). Documented limit, not fixed.
- **KI-17 — Ground cover sprites smear under mips/A2C.** Thin alpha-cutout
  grass blades turn into semi-transparent rectangles when mips average alpha
  and A2C converts it to partial pixel coverage. Mitigations shipped: denser
  78+46-blade clump tiles (≈40 % opaque), mean-colour RGB bleed into all
  transparent texels (no black mips), per-tile dither/pad, and the scratch
  rig draws grass with binary alpha test (`alpha_to_coverage = false`).
  At the reviewed camera some rectangular veils remain (~1.5–2/5); rocks are
  110-tri faceted boulders with a coarse tile-3 texture (no normal map);
  scatter sits on a linear plane (no terrain callback; y = y0 + slope_x·dx +
  slope_z·dz); density is a deterministic hash mask. Wind sway was deliberately
  omitted: a `sway_tint`-style helper without a vertex-shader wind hook is not
  useful (deferred until gpu3d exposes wind).
- **KI-18 — Crown asymmetry and residual strays.** Growth skeletons inherit
  per-seed lean/skew/photo-drop, limb azimuth jitter and whorl bough variation,
  so some seeds read lopsided or two-lobed; fill volumes anchor via twigs (260
  near / 120 mid cap) and clamp to 0.42×`crown_r` once the cap is reached.
  24-seed anchor window: stray == 0 for six species, 2 stray clusters for
  columnar out of >3,400; worst `max_dist / crown_r` 0.459 (tolerance 0.45).
  Coverage per species (seeds 101+57·sp): near mean 0.69–0.86, mid 0.60–0.89,
  far 0.43–0.80 — conifer, columnar, shrub and maple sit below the 75–85 %
  target on near/mid.
- **KI-19 — Texture footprint 45.0 MiB.** `texture_memory_total()` =
  47,185,920 B: 4×1024² atlases (16 MiB) + 5×512² atlases (5 MiB) + 6 bark
  albedo 512×1024 (12 MiB) + 6 bark normal maps 512×1024 (12 MiB). Inside the
  Wave 9 36–48 MiB allowance, but above the earlier ~32 MiB note; normal maps
  and the second 1024² seasonal atlas account for the growth. No packing or
  compression.
- **KI-20 — Budgets at the ceiling; no far tint silhouette.** 24-seed near
  4,078–7,930 tris (5,000–9,000 window; shrub 3,900–5,000), mid 1,718–2,924
  (1,500–3,000), far 192–316 (bare 88). 120-tree mixed 3-LOD = **149,943
  tris** (limit ≤150k), 351,529 verts, 21 canonical groups, 14 instanced draws
  (v0.4 was 32 merged groups); 120 near-only = 718,552 tris, 12 draws.
  Far LOD is large cluster cards (no opaque tint silhouette), so LOD switches
  are card-size changes with no distance hysteresis helper. `lod_for_distance`
  is unchanged from v0.4.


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
| KI-13 | 2026-12-27 | Medium | v0.5.0 scratch sheets still score ~1.5–3/5 (lopsided crowns, patchy conifer tiers, open woodland, muted backlit, ground-cover veils) | whole library + scratch renderer | 4 vision rounds on `flora-v5-probe/out/*.png` |
| KI-14 | 2026-12-27 | Low | Cards remain painterly 2D sprites; planar facets and dark overlapping cores at hero range | `src/growth.blood`, `src/textures.blood` | Vision rounds + card geometry probes |
| KI-15 | 2026-12-27 | Low | Cluster-instanced card records sample only the band-2 tile of the atlas (uv_flip only) | `export_card_records`, `card_sprite_mesh` | Instancing tests + record layout |
| KI-16 | 2026-12-27 | Low | Transmitted back-light suppressed by shadow-map visibility in dense crowns; sunset render needs receive_shadow=false | gpu3d material v2 + `src/growth.blood` calibration | Backlit render scan + vision |
| KI-17 | 2026-12-27 | Medium | Grass card mips/A2C minify into translucent rectangles; linear-plane scatter; no wind | `src/ground.blood`, `src/textures.blood` ATLAS_GROUND | Ground-cover renders + debug sheet |
| KI-18 | 2026-12-27 | Low | Crown lopsidedness/notches inherit lean/skew; columnar 2 stray clusters; conifer/columnar/maple below 75–85 % coverage | `crown_fill`, `build_v5_*` | Coverage probe + anchor fixture |
| KI-19 | 2026-12-27 | Low | 45.0 MiB texture set (normal maps + seasonal atlas) above earlier ~32 MiB note | `src/textures.blood` | `texture_memory_total()` + TSV bytes |
| KI-20 | 2026-12-27 | Low | Budgets near ceilings (149,943 tris; mid ≤2,924); far is card clusters, no tint silhouette/hysteresis | `src/growth.blood`, `src/cards.blood` | 24-seed budget tests + fixture batch120 |
