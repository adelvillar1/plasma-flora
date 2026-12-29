## Burn-down status (2026-12-29) — v1.1.0

62 KI rows (KI-1..KI-62): 57 historical rows carried forward with their v1.0.0
/ v0.9.0 status noted, 5 new rows (KI-58..KI-62), all accepted/documented,
0 open. Version v1.1.0 (Blood 0.0.19); evidence: fresh workspace copy
`blood check .` + `BLOOD_NO_VERDICT_CACHE=1 blood test . --release`
**84/84 passed**, fixtures `flora_v11_measured.json` +
`flora_v11_textures.tsv` + `atlas_ground_detail_{albedo,normal}.png`.

### v1.1.0 rows (new: 5)

- **KI-58 — Card count is tri-budget bound: "2–4× more, smaller cards" lands as
  +21–25 % cards at ≈ v1.0 card size (Medium).** With the 40k `Full` cap and
  7.7–8.7k bark tris, the card budget is 29,000 tris: a 2-tri bent **fold** card
  gives 14,500 cards (v1.0: 12,000) and a 4-tri **crease** card only 7,250,
  which measures a 30.8–40.8 % silhouette gap (outside the 15–30 % band) at the
  same card size. Shipped: `CARD_BEND_FOLD` (2 tris, folded along the quad
  diagonal) at the crown-normalized size that holds coverage; crease stays
  available through `build_tree_v11_hero_cfg` for A/B. `src/cards.blood`
  (`emit_card_quad_bent`), `src/growth.blood`; fixture `flora_v11_measured.json`,
  gap sweep `q`/base table.
- **KI-59 — The 15–30 % gap band needs crown-size normalization (Medium).** The
  v1.0 hero recipe holds its 24 % gap only on a reference crown: seeds 157
  (h 16.1 m / crown_r 4.24 m) and 177 read 43 % / 37 % because card size clamps
  at absolute species maxima while `card_size_range` scales with `crown_r`.
  v1.1's `hero11_crown_k` sets the effective card edge ∝
  `(crown silhouette area)^0.40 · ref_mean/card_size_mean` (per-species
  reference = 16 fixed seeds, clamp 0.55–2.20). Residual per-seed spread at the
  shipped bases: broadleaf 18.3–22.6 %, maple 15.1–24.6 %, conifer 18.1–21.6 %
  (Full), all in band; cards on the largest crowns are ≈1.2× the reference
  absolute edge, so "smaller cards" holds at the reference crown, not on every
  tree. `hero11_crown_k_q`, `crown_env_area`; fixture `gap_v11`.
- **KI-60 — Inward normals ship as a 0.45 mixed bias, not 1.0 (Low).** A fully
  inward normal set (`CARD_NORMAL_INWARD` 1.0) measures ratio 1.0 but shades
  the sun-facing side of the canopy from behind; 0.45 keeps a lateral component
  and still measures 0.75–0.82 inward (gate > 0.25), which is the backlight
  bias the bent cards carry. `src/cards.blood`;
  `hero11_inward_ratio`/`card_mesh_inward_ratio` tests.
- **KI-61 — Sward band stops at 30 m; ground beyond is the terrain material
  (Low).** `sward_band_mesh` replaces the v1.0 12–22 m ring (51,264 tris) +
  22–40 m horizon (16,816 tris) — 68,080 tris/site — with a 12–30 m two-ring
  band of 8-tri clumps (2,542 clumps / 20,336 tris, pin 25,000), so it is
  denser in the 12–30 m viewing band and cheaper overall, but the 30–40 m
  ground now falls to `terrain`'s lawn material and `sward_band_colour_v11`'s
  1.06 gain / 22 % dry mix is calibrated on the procedural detail tile (re-trim
  per biome). `src/hero.blood`, `src/blades.blood`.
- **KI-62 — Ground detail tiles are procedural, +2 MiB, and the v1.0 texture
  total stays frozen (Low).** `ATLAS_GROUND_DETAIL_ALBEDO/NORMAL` are 512²
  tileable procedural tiles (2,097,152 B decoded; PNG 273,928 + 820,313 B) with
  no scanned/CC0 source (a CC0 lawn tile could replace the albedo later);
  `texture_memory_total()` still returns the v1.0 palette 67,371,008 so v1.0
  fixture pins hold — v1.1 consumers budget with
  `texture_memory_total_v11()` (+2 MiB). The normal PNG is noisy (822 KB) and
  should ship BCn per rule T1 in the app bake. `src/textures.blood`.


Version v1.0.0 (Blood 0.0.19); evidence: fresh workspace copy `blood check .`
+ `BLOOD_NO_VERDICT_CACHE=1 blood test . --release` **78/78 passed**, fixture
`flora_v10_measured.json`, and Wave 14 spike 0V2 scratch evidence
`~/.hermes/cache/scratch/wave14-spike-V2/` (`SPIKE.md`, `out/probe.log`,
`out/prototype/{growth.blood,hero.blood}`, `out/sheet_tree*.png`,
`out/sheet_sward_*.png`).

### v1.0.0 rows (new: 5)

- **KI-53 — Hero v10 Light conifer saves little (Low).** Conifer `Light` is
  33,056–33,184 tris vs `Full` 37,656–37,784 (≈ −4.6k, 12 %) because its bough
  whorls fill sparsely at k=5 (broadleaf/maple Light saves ≈ −4.8k, 14–15 %,
  28.9–29.2k vs 33.7–34.0k). Accepted: the conifer full build still fits ≤ 40k
  (`HERO10_MAX_TRIS`), and the 12–25 m band uses the same shared skeleton; a
  conifer-specific `big_k` or lower Light k is untried. `hero10_count_k`;
  spike 0V2 `out/probe.log` §final constants.
- **KI-54 — 12 m Full→Light swap is a density step by construction (Medium).**
  Light is the same `crown_fill` loop with a lower card target, so its cards
  are an exact prefix subset of Full's (positions/normals/UVs/indices match,
  `max_diff 0`) and the bark is identical (`tree_skeleton_hash` equal) — the
  swap only removes cards (spike 0V2 pop: whole-frame mean |Δ| **1.09 DN** at
  12 m, 2.34 % px changed; **0.21 DN** at 25 m, 0.58 % px; no trunk/branch
  residue). Accepted: the app must apply hysteresis **14 m out / 11 m in**
  around the 12 m switch (`hero_detail_for` stays a pure distance rule).
  `src/growth.blood`; spike 0V2 §2.
- **KI-55 — Hero v10 5 m closeup judge instability / bare-rig limits
  (Medium).** On the spike 0V2 bare flat-ground rig the same 5 m capture read
  **2–4/5** across repeated reads (median 3) while 10 m read 4/5 and the v9
  control read 2/5 both distances; consistent residual defects: visible
  straight fill-twig "wires", flat repeated leaf cards, flat lighting with no
  internal shadow/translucency, sparse lower crown. The rig has no
  terrain/fog/env faces/contact shadows, so the Q4 ≥ 3.5 gate belongs to
  in-app captures. `build_tree_v10_hero`; spike 0V2 §3.
- **KI-56 — Sward band colour match calibrated on one lawn tile and a fixed
  gain (Low).** `sward_band_colour` is mean-linear-albedo(ground tile) ÷
  mean-linear-albedo(opaque blade texels) × `SWARD_BAND_LIGHT_GAIN = 1.12`,
  clamped [0.30, 1.60]. The 1.12 gain was calibrated on the spike 0V lawn tile
  (measured tint **[0.764, 0.791, 0.554]**) because the card normals catch less
  sun than flat ground; the repo `atlas_ground.png` fixture yields [1.0460,
  0.9107, 0.9036]. Accepted: terrain v0.7 `lawn_tone_v7` may need a per-biome
  gain re-trim in-app (the function accepts any tile). `src/hero.blood`;
  spike 0V2 §4.
- **KI-57 — Hero v10 / sward horizon GPU cost unqualified; 40 m edge subpixel
  in tested framings (Low).** Spike 0V2 GPU timings were load-contended
  (load1 4.7–26.6, deltas flip sign between blocks; same-block app-like site
  frame +0.14 ms, range **+0.14…+0.39 ms**; per-tree cost not separable).
  Quiet-host ABBA and in-app `hero_trees`/`hero_bark_tris`/`hero_card_tris`
  re-measurement are owed. The horizon band's 40 m outer edge was subpixel in
  every 0V2 framing; a high-vantage (loop) capture may show a slightly longer
  grass strip. `sward_feather_band_mesh`; spike 0V2 §5/§9.

## Burn-down status (2026-12-28) — v0.9.0

52 KI rows (KI-1..KI-52): 44 historical rows carried forward with v0.8.0
status noted, 8 new rows (KI-45..KI-52), all accepted/documented, 0 open.
Version v0.9.0 (Blood 0.0.19); evidence: fresh workspace copy `blood check .`
+ `BLOOD_NO_VERDICT_CACHE=1 blood test . --release` **73/73 passed**, fixtures
`flora_v9_measured.json` / `flora_v9_textures.tsv` / `atlas_leaf_hero*.png`,
and spike 0V scratch evidence `~/.hermes/cache/scratch/wave13-spike-0V/`
(`SPIKE.md`, `out/bake.py`, `out/SOURCES.json`, sheets `sheet_tree_final.png`,
`sheet_sward.png`, `sheet_dry*.png`, `sheet_seasonal.png`).

### v0.9.0 rows (new: 8)

- **KI-45 — Hero tree skeleton limiter at 5 m (Medium).** The v0.9 hero
  recipe (`build_tree_v9_hero_two_scale`) keeps the crown-C growth skeleton:
  bare spear limbs, the ribbon-like fork and no fine twig network outside the
  760 fill twigs stay visible at 5 m (vision 3.0, foliage 3.5, vs 4.0 at 10 m
  / 4.5 at 25 m). Recipe only densifies twig-attached cards; a finer skeleton
  needs a growth-model change (not a card/size tune). `src/growth.blood`,
  `src/cards.blood`; spike 0V `sheet_tree_5m.png`.
- **KI-46 — Two-scale cards read bimodal at 5 m (Low).** Every
  `HERO_BIG_EVERY = 4`th card is `HERO_BIG_K = 2.2`× larger; large cards next
  to small ones read as two populations at close range. A size ramp tied to
  twig age/level would be smoother (data exposed via the fn params).
  `build_tree_v9_hero_two_scale`, `CardCtx.hero_big_*`; spike 0V vision.
- **KI-47 — Sward blend detail horizon (Medium).** `sward_blend_ring` (12–22 m
  at 3.0/m² + 22–26 m feather at 0.9/m²) softens but does not remove the 22 m
  detail horizon on the flat synthetic rig: band/inner luma-std **0.97**
  (gate ≤ 1.3×) passes numerically while vision still sees a boundary (Q5
  3/5 vs 2/5); terrain v0.7 splat/macro variation must close the remaining
  gap in-app. `src/hero.blood`; spike 0V `sheet_sward.png`.
- **KI-48 — Dry cover Q5 depends on terrain v0.7 dry material (Medium).**
  `dry_tuft_mesh` (6 tris, `ATLAS_SHRUB_DRY`) + `dry_tufts_mesh` give 301 dry /
  603 scrub tufts within 80 m and 18 rocks (`dry_rock_scatter_count`), 987
  clustered tufts = 5,922 tris + 1,980 rock tris; bare-rig vision Q5 **2–3/5**
  (tufts read as confetti at distance, no contact shadow, foreground empty,
  too green vs straw/sage). The Q5 ≥ 3 gate is NOT met by cover alone — the
  terrain v0.7 dry ground set is the binding constraint. `src/hero.blood`;
  spike 0V `sheet_dry*.png`.
- **KI-49 — Seasonal autumn/late NO-GO as a linear tint (Medium).** A linear
  multiply on the green scanned leaf atlas only reaches olive/chartreuse
  (autumn 2/5, late 2/5); stronger multipliers over-brighten. The table is
  shipped **as data only** (`seasonal_tint_table` / `seasonal_ground_tint_table`
  / `seasonal_bark_tint_table`), `seasonal_tint_implemented` is true only for
  summer, and `seasonal_tint` returns identity for every season. Closing it
  needs baked autumn atlas variants or a blend-to-colour material term (gpu3d
  change). `src/hero.blood`; spike 0V `sheet_seasonal.png`.
- **KI-50 — Hero atlas provenance and content limits (Low).** Slot 14/15 PNGs
  are baked offline from ambientCG **LeafSet004 + LeafSet005** (CC0 1.0, zip
  sha256 `b9994984…` / `ac5ceba2…` in `scripts/material_sources.json`):
  `atlas_leaf_hero.png` 1024² 4×4 795,816 B sha `df586bcb…`, ORM 369,819 B sha
  `43f3e041…` (+8 MiB → 64.25 MiB). Tiles are 1–3-leaf sprigs (17–37 % opaque
  per tile), not dense photographed branch sprays, so cards must carry the
  mass; LeafSet001–003 were inspected and rejected (dull/fuzzy/compound). The
  procedural atlas reads pale/ghostly at hero card size (2/5) — the scanned
  atlas must ship with the hero geometry.
- **KI-51 — Hero GPU cost not qualified; ≤ 25 m band only (Low).** Bare-rig
  40-frame timings on a load-contended host (load1 14–27): v8 4.97 ms vs hero
  4.62 ms (Δ inside ±0.5 ms noise; est. +0.1–0.3 ms from +51.6k near tris);
  quiet-host ABBA owed. Hero is designed for `dist ≤ HERO_NEAR_BAND_M = 25 m`
  (~4 trees/site): extending to the 38 m near band adds ≈ +116k tree tris and
  pushes the res site to ≈ +159k, over the +150k gate. Site estimates res
  +94.5k / golden +102.4k tris. `HERO_NEAR_BAND_M`; spike 0V `bench_hero.txt`.
- **KI-52 — Hero atlas is a committed external PNG, not a pure generator;
  mid crown C tri-neutral (Low).** Because the hero atlas is a scanned bake,
  `leaf_atlas(ATLAS_LEAF_HERO)` does not synthesize pixels — slot metadata
  (`atlas_leaf_hero_info`, shas, dims, UV helpers) plus committed PNG fixtures
  are the contract; `--tiles-dir` copies the fixtures, and consumers decode via
  `imaging`. The mid LOD recommendation is `build_crown_c_lod(species, seed,
  LOD_MID, 1.0)` (2,437/2,453/2,445 vs v8 mid 2,439/2,453/2,445; Δ −2/0/0;
  `count_k = 2.0` costs ≈ +1.5k/tree). `src/textures.blood`,
  `src/growth.blood`, `tests/fixtures/atlas_leaf_hero*.png`.

## Burn-down status (2026-12-28) — v0.8.0

44 KI rows (KI-1..KI-44): 38 historical rows carried forward with v0.7.0
status noted, 6 new rows (KI-39..KI-44), all accepted/documented, 0 open.
Version v0.8.0 (Blood 0.0.19); evidence: fresh workspace copy `blood check .`
+ `BLOOD_NO_VERDICT_CACHE=1 blood test . --release` **67/67 passed**, scratch
numeric probes `~/.hermes/cache/scratch/flora-v7-dev/ws/probe8` / `probe8b`,
and spike 0V scratch evidence `~/.hermes/cache/scratch/wave12-spike-0V/`
(`SPIKE.md`, render sheets `out/sheet_crowns_*.png`, `sheet_sward_*.png`,
`sheet_shrubs.png`, app scatter log `out/probe_app.txt`).

### v0.8.0 rows (new: 6)

- **KI-39 — Crown C near crowns: broadleaf/maple default only, albedo-only
  luma probe 0.537–0.557 vs 0.55 tint, no fresh v0.8 render pass (Medium).**
  `crown_c_applies` defaults crown C only for broadleaf/maple at `LOD_NEAR`
  (conifer/columnar/shrub/pine/bare and mid/far stay v0.6/v0.7; conifer gets
  the crown-base fix). Recipe: eroded single cards ×2 count / ×0.5 size
  (broadleaf 0.55, maple 0.88, conifer 0.682 after the 1.10 C factor), all
  clusters twig-attached, shell/interior split (`rf < 0.62`, `ty ∈ [0.10,
  0.88]`) with `CROWN_INTERIOR_TINT = 0.55`. Multi-seed gates: gap 14.8–26.1 %
  (band 0.14–0.30; conifer seed 157 14.76 % is 0.14 % under the spike's 14.9 %
  after the centre fix), total tris 9,076–11,132 (≤12,000), interior fraction
  0.50–0.73, back-lit peak ≤0.527 sRGB (≤245/255). The library's albedo-only
  `card_mesh_luma_p80` ratio reads **0.537–0.557** with the 0.55 tint (slightly
  above 0.55 due to interior tile/band sampling); spike 0V's rendered
  p20/p80 measured **0.435–0.514 ≤ 0.55**. Vision evidence is the 0V spike
  sheets only (no fresh v0.8 gpu3d multi-sheet render pass in this version).
  `crown_c_probe` / `build_crown_c` force conifer C for reproducible gates,
  while default conifer stays the closed-shell variant.
- **KI-40 — Conifer crown-base fix changes conifer cards at all LODs vs v0.7
  (Low).** Legacy `crown_center` used `trunk_h + crown_h/2`; conifer `trunk_h`
  is 0.97 H, placing the centre at 1.35–1.40 H (above the tree). v0.8
  `crown_center_v8 = crown_base_y + crown_h/2` (seed 137: 2.571 + 8.227/2 =
  6.684 m = 0.619 H vs legacy 14.587 m). Broadleaf/maple/columnar/pine/shrub
  centres are unchanged. Default conifer v8 differs from `build_tree_v7` at
  near/mid/far (shade field + card normals move), so v0.7 parity tests compare
  `build_tree_v7` explicitly; `crown_center` stays frozen for v0.4–v0.7
  fixtures.
- **KI-41 — Low sward clump + radial density helper: placement lives app-side,
  16-tri clump is coarse at close range (Medium).** `blade_clump_mesh16`
  (8 ribbon blades, 1 segment) is 16 tris / 32 verts, base y = 0, heights
  0.341–0.428 m; 2-segment option is 32 tris / 48 verts; `blade_low_wind()`
  disables flutter. `sward_density_at` / `sward_radial_clumps` /
  `sward_radial_tris` encode the 12 / 7 / 1.5 per m² profile (≤5 / 5–12 /
  12–22 m; 22 m → 5,161.637 clumps, **82,586 tris** at 16-tri; 165,172 at
  32-tri), but the actual radial scatter placement stays app/terrain-side (the
  0V probe used `w12_sward_records_band`). Clumps have no LOD/mip/collision
  handling; the 112-tri 16-blade clump remains for hero/closeup use.
- **KI-42 — Dry shrub atlas recolor is fixed, not ecological; SHRUB tiers pinned
  on one seed (Low).** `ATLAS_SHRUB_DRY = 13` is `ATLAS_SHRUB` re-paletted with
  a fixed luma-preserving warm recolor (every opaque pixel R ≥ G ≥ B; avg
  97/90/71, mean saturation 0.266; 1,048,576 B; texture set 58,982,400 B =
  56.25 MiB). `dry_shrub_tint` has 4 deterministic kinds (sat 0.180–0.327,
  R ≥ G ≥ B) via linear albedo multipliers; the green shrub tint alone would
  not dry out on Golden scrub. `SHRUB_TRIS_FAR/MID/NEAR = 192 / 1,598 / 4,292`
  are measured on seed 211 and stable (recipe unchanged; other seeds vary
  slightly); `shrub_scatter_for_cell` is deterministic with 2.4 m spacing,
  90 shrubs/ha × effective scrub fraction, cap 480, but does not itself filter
  roads/buildings/slope or seat on terrain — caller responsibility. WorldCover
  shrub is 0 on all baked fixtures, so OSM `natural=scrub` drives Golden
  eligibility (106 cells ≥ 0.15).
- **KI-43 — Soft tree gating: gated vs literal formula, built threshold 2 tph,
  raw per-cell units vs app spatial scatter, landuse is bundle-derived
  (Medium).** `soft_trees_per_ha_literal` (literal 0V formula) double-counts
  `class_fracs.tree/shrub` on veg-dominant cells (`trees_per_ha` already
  includes the fraction); `soft_trees_per_ha_gated` keeps full `trees_per_ha`
  for tree/scrub-dominant cells and applies the literal formula (plus street
  prior) otherwise. Prior table: residential 10→6 trees/ha across built
  0.35→0.85, mixed 3, industrial 1, core 0, ramped 0→full over built
  0.20→0.40. Built cells need gated tph ≥ 2.0 (`SOFT_BUILT_MIN_TPH`), veg
  cells ≥ 1.0. Fixture `flora_v8_soft_sites.json` (generated by
  `scripts/gen_soft_sites_fixture.py` from the app's read-only per-site veg
  grids) records all 1,600 cells, per-cell raw tree-unit totals, built-cell
  landuse classes, and spike 0V app-scatter counts: **chicago_res 234 → 372**
  (≥350 AC; kept veg 100 %, +138), **golden 269 → 410** (kept 267, +143),
  **chicago 0 → 53**, **chicago_ind 93 → 93**; raw per-cell units (before
  terrain/road/building filters) chicago 864→965, res 7,092→7,355 (+263),
  ind 2,556→2,677 (+121), golden 3,636→3,810 (+174) — the industrial raw +121
  is filtered out in the app (spatial/scatter gates), which is why app
  built_added is 0. Landuse classes are derived per cell from building
  `landuse` + footprint coverage/height because the veg grid carries no
  landuse field; a production bake should emit a per-cell class.
- **KI-44 — v0.8 fixtures/tests: 67 tests, 27-PNG bake, fixture PNG set for
  app re-bake (Low).** `flora_v8_measured.json` pins 9 crown C probes, conifer
  base, 6 clump16 seeds, low wind, sward profile/totals, shrub tiers, 4 dry
  tints, dry atlas stats/sha, texture total; `flora_v8_textures.tsv` +
  `atlas_shrub_dry.png` (512², 69,461 PNG B, sha `ba879af1…`); `--tiles-dir`
  writes **27 PNGs** (16,194,662 PNG bytes; decoded 58,982,400 B = 56.25 MiB)
  + `manifest.tsv` + `NOTES.md`. Existing 61 tests: only intentional v0.8
  default changes touched (crown C near card/tri budgets, coverage thresholds,
  texture memory 56.25 MiB, v0.7 recipe tests switched to explicit frozen v7
  functions). v0.5/v0.6 fixtures stay byte-identical; v7 fixture only updates
  `texture_memory_total` (current total) via the generator. App must re-bake
  the 6 new/changed tiles in Phase 5 (atlas_shrub_dry new; tile list unchanged
  otherwise) and implement radial sward scatter + soft gating.

### v0.7.0 rows (carried; status 2026-12-27 v0.7.0)

- **KI-32 — Lacy near crowns: broadleaf/maple only, seed variance, maple
  size ×0.91 (Medium).** `lacy_crown_applies` is true only for broadleaf/maple
  at `LOD_NEAR`; conifer/columnar/shrub/pine/bare and all mid/far LODs stay
  byte-identical to v0.6 (their coverage gates would fail under lacy). Recipe:
  ×1.5 cards (near card target 7,200 tris; near total ≈9.5–10.1k), ×0.60 card
  size broadleaf (maple ×0.91 — ×0.60 pushed maple gap to 21–35 % because maple
  crowns are wider), half the fill samples anchored on scaffold points (twig
  clusters), mid/inner-biased fill layers. Reference seeds: broadleaf
  137/101/255 gap 14.8/16.2/15.5 % (mean 15.5 %, coverage 0.845); maple
  8.0/14.9/14.4 % (coverage 0.85–0.92). Limits: fixture maple seed 329 is
  19.7 % gap (coverage 0.803); a 12-seed broadleaf probe spans coverage
  0.603–0.915 (mean 0.766, gap mean 23.4 %) — tall/low-health crowns (skipped
  limbs) get sparser than the 8–16 % band. ×2 cards was vetoed (0d NO-GO).
  `build_tree_v6` / `tree_structure_v6` / `tree_anchor_stats_v6` /
  `crown_coverage_v6` / `crown_gap_probe_v6` freeze v0.6.
- **KI-33 — Leaf ORM: alpha overloaded with the transmission mask; linear
  upload; no 2048² (Medium).** `leaf_orm_atlas` (broadleaf, maple; 2×1024² =
  8,388,608 B) stores R inner-leaf AO 148–237/239, G roughness 224–241/242,
  B 0, A transmission mask 51–191/192 (0.20–0.80); transparent texels carry
  the tile mean (alpha is data, not cutout). The ORM alpha cannot be used as a
  cutout mask and must be uploaded linear (no sRGB), clamp, mips allowed;
  gpu3d v0.14 `MeshOpts.leaf_transmission` (uniform flag 128, sampler 6)
  consumes it. 2048² atlases were rejected (0d NO-GO); texture set is 55.25 MiB
  (46.25 + 8 MiB ORM + 1 MiB blade atlas). Only broadleaf/maple ship an ORM
  (conifer/pine/shrub have none — app falls back to flat translucency).
- **KI-34 — Blade clumps: flat ribbon blades, no LOD/collision, 600 cap
  (Medium).** `blade_clump_mesh` is 16 tapered ribbon blades (3 segments +
  tip, 7 tris each = 112 tris / 144 verts), base y = 0 exactly, curved up-biased
  normals (mean ny ≈ 0.72–0.73), 0.341–0.428 m tall, 512² `ATLAS_BLADE_GEO`
  (58 % opaque, binary alpha). `ground_cover_batch_blades*` caps at 600 clumps
  (48,000 B records, 67,200 tris) in 1.15 m jittered cells; no LOD/mip-aware
  thinning, no collision, base sits at sampled height (caller/grid must seat
  on terrain). Vision: reads as individual blades up close, thins out at
  20–40 m; card clumps (`grass_clump_mesh`, 24–30 tris) remain the cheap path
  and forest-scale understory still dots out.
- **KI-35 — Species mix priors are hand-tuned, pure flora codes 0..5
  (Low).** `species_mix_for` maps Wave 11 density-grid `dominant_class` codes
  (none/grass/scrub/tree/built/water) to deterministic weighted mixes: tree →
  broadleaf/maple/conifer/pine with ±20 % per-species seed jitter normalised to
  sum 1; scrub → shrub ≥0.60 + columnar small; grass → empty (clumps only via
  `clump_density_for` 0.85×); built/none/water → empty; tree cells below
  1 tree/ha or 5 % veg → empty. Priors are not ecological survey data; the
  app/terrain adapter must map its own class enum to 0..5; there is no
  in-flora terrain adapter. `trees_for_cell` rounds `tph·area/10000` and caps.
- **KI-36 — No 2048² atlases (0d NO-GO); dapple pattern note (Low).**
  Wave 11 spike 0d measured 2048² leaf atlases as NO-GO: `sheet_atlas_ab.png`
  vision scored 1024² 8/10 for the painterly foliage style (2048² no visible
  payoff, worth ~6.5–7/10 over 1024², only useful for hero close-ups); v0.7
  keeps atlases ≤1024² and texture set at 55.25 MiB. Dapple note: the 0d
  `sheet_dapple.png` comparison scored current card shadows **3/10** vs
  **9/10** ideal — shadows are near-solid/clumpy with too few pinholes, so
  dapple remains a card-shadow ID; no dapple texture/gobo is shipped in flora.
  N·V golden rim was rejected (N·V golden rim NO-GO); the warm rim must come
  from ORM transmission (`leaf_transmission`) — the 0d backlit check
  (`sheet_backlit.png` 4/5) stayed unclipped (strict foliage-mask peak
  ~219,189,115, below the 245 sRGB clip limit).
- **KI-37 — gpu3d v0.14 consumer wiring stays app-side; flora is GPU-free
  (Low).** flora exports `leaf_orm_*`, `WindSpec.flutter_*` /
  `flora_wind_flutter`, `blade_wind().flutter_*` and `blade_geo_atlas()`, but
  does not call gpu3d. The named consumer recipe (README) is: leaf albedo sRGB
  + ORM linear clamp/mips, `MeshOpts.leaf_transmission = true`, `Wind` with
  flutter, `ShadowConfig.cutout_lod_max` via `gpu3d_shadow_new`, SSR optional
  (`gpu3d_ssr_*`, ≤ +0.7 ms gate, measured +0.125–0.161 ms at 12 steps),
  contact shadows default OFF. No full v0.7 gpu3d render rig ran in this
  version (numeric/structural evidence + 0d sheets only) — see KI-38.
- **KI-38 — v0.7 vision evidence is the 0d spike sheets plus numeric checks,
  not a fresh gpu3d v0.14 sheet set (Medium).** Spike 0d sheets visually
  reviewed: `sheet_crown_lacy.png` **3.5/5** (gapped twig-clustered crown, but
  uneven porosity — solid apex vs patchy mid/lower-right — stiff Y scaffold,
  noisy clusters, solid shadow); `sheet_blade_cards.png` **2/5** overall
  (close-up ~3, distance ~1: boxy clump silhouettes, collapses to dark
  blocks/specks at range); `sheet_backlit.png` **4/5** (warm golden-lime rim,
  unclipped, peak ~219,189,115); `sheet_atlas_ab.png` 8/10 (1024² holds up;
  2048² NO-GO); `sheet_dapple.png` 3/10 current vs 9/10 ideal. A fresh v0.7
  gpu3d v0.14 multi-sheet render pass (lacy closeup vs v0.6, blade at 20–40 m,
  dapple) remains for the next phase.

### v0.6.0 rows (carried; status 2026-12-27 v0.6.0)

- **KI-26 — Wind limits: normals not rotated, base-at-y=0 height assumption,
  instanced-sprite local height (Low).** gpu3d v0.13 wind displaces world XZ
  using `bend = clamp(local.y / height, 0, 1)^2` and does not rotate normals,
  so lighting does not swing with the geometry. `flora` wind specs set
  `height = tree_params.height` (per seed) because all v5/v6 tree meshes have
  base at local y = 0 (root skirts dip ~0.13–0.22 m below for terrain seating;
  shrubs' card skirts dip ~0.18 m; pinned in `flora_v6_measured.json`), and
  grass clumps have base exactly y = 0 (`height 0.50`, clumps 0.30–0.50 m).
  Instanced cluster draws share `card_sprite_mesh` / `trunk_mesh` whose local
  height is not the per-instance tree height, so wind on the instanced path
  uses representative heights or direct canonical meshes. Wind sway verified
  in `wind_t0`/`wind_t15` (66,958 px changed; shadow rows change too).
- **KI-27 — Back-light floor limits: uniform shadowed lift flattens sunset
  contrast (Low/Medium).** Floor 0.35 leafy / 0.30 conifer+pine keeps a warm
  minimum transmission (`max(sun_vis, floor)`) in shadowed leaves, preserving
  translucency and the ≤245 sRGB peak (worst-case peak 0.458–0.527 sRGB max
  channel fraction; render scan 241,193,160 clip 0). In the sunset render the
  floor removes v0.5.1's mint/pale patch defect but reads as a faint
  neutral/olive lift rather than a directional golden rim; shadowed interior
  can look evenly lit (vision 2–2.5/5).
- **KI-28 — Grass clump limits: 12–15 crossed flat cards, vertical bristle
  profile, boxy footprints, noisy shadows (Medium).** `grass_clump_mesh` uses
  12–15 crossed thin blade cards (24–30 tris, 0.30–0.50 m, base y=0) sampling
  the new `ATLAS_GRASS_BLADES`; vision 3/5 — reads as dense thin upright grass
  blades rather than confetti, but clumps terminate at flat bases, have boxy
  square footprints/vertical sides, stiff vertical blades, and noisy dithered
  cast-shadow blotches; scatter caps at 400 clumps (32,000 B records) and reads
  as salt-and-pepper dots in forest-scale views.
- **KI-29 — Near branch window trade-offs: shelf-like crown underside, near/mid
  silhouette difference, thin scaffold hierarchy (Medium).** Broadleaf/maple
  near skip leaf volumes below 0.435 H (bare scaffold window; mid/far stay
  closed) and raise card floor to 0.335 H, with 1.4× limb radius; lower-crown
  fill drops from 0.988→0.825 (broadleaf) and 0.899→0.307 (maple) while near
  coverage stays 0.958 / 0.859. Vision tree closeup 2.5/5: scaffold visible
  but reads as a Y/slingshot under an abruptly undercut crown; taller seed 211
  looked like poles holding a shelf (2/5). Near/mid silhouettes intentionally
  differ in the lower crown; columnar keeps closed shell (window skipped to
  avoid notches).
- **KI-30 — Conifer whorl articulation still merges at distance (Medium).**
  v0.6 reduces boughs per tier 6–9→5–7, alternates odd-tier radius by 0.82 and
  pitch +0.05, drops needle volumes 4→3 per bough with 40 % thinner inner
  core (lateral twigs kept). Geometry metrics hold (5–7 boughs/tier, coverage
  0.949 near, notch sweep ≤ 0.231 ≤ 0.26), but lineup vision scores conifer
  whorls 1.5–2/5 — tiers still read as fuzzy cones at near/mid lineup camera,
  not crisp separated whorls.
- **KI-31 — v0.6 vision verdicts mixed: branch/wind/grass gains offset by
  lineup/forest composition and crown shape (Medium).** `tree_closeup_day`
  2.5/5, `wind_t0/t15` 3/5, `backlit_sunset` 2–2.5/5, `grass_closeup` 3/5,
  `species_lineup` ~2.3–2.4/5, `forest_day` 2–2.25/5. Numeric gates all pass
  (coverage, branch window, grass clump tri/height/bounds, wind validity/base,
  backlight peak ≤245, batch 144,785 ≤ 175k, textures 46.25 MiB); remaining
  visual gaps are crown shape (egg/ball), flat undercut/shelf, occluded mid
  snag and flat ground, conifer tier readability, and shadow blotches.

### v0.5.1 rows (new: 5)

- **KI-21 — v0.5.1 scratch render verdicts: structural FAIL causes fixed,
  pixels still mid-range (Medium).** Orchestrator v0.5.0 verdicts FAIL
  (tree_closeup_day: S-lobed/fragmented crown, hidden trunk; forest_day:
  lollipop blobs, oversaturated emerald/lime, blocky undergrowth; backlit:
  mint patches) → v0.5.1 verdicts: `tree_closeup_day` **3/5** (one coherent
  oval crown, no notches/hourglass; visible trunk + flared base; calm muted
  olive/forest twig sprays, no confetti; trunk still short/slim, branch
  scaffold mostly hidden; shadow ragged/low-res with weak contact AO);
  `conifer_closeup` **3/5** (full conical mass to the leader, no major gaps;
  tiers still read as clumped needle masses rather than crisp whorled layers,
  slight right-heavy lower bough, noisy/aliased grain, trunk visible only at
  base); `species_lineup` **~3.4–3.5/5** (broadleaf 4, conifer 4, pine 4 after
  smaller needle cards + open core, columnar 3.5, maple 3.5, bare 3.5, shrub
  2.5 — still a speckled moss ball); `bark_closeup` **3/5** (muted olive-brown,
  no orange-red; conifer/pine blotches and columnar horizontal banding
  remain); `forest_day` **2.5/5** (solid hero crowns + trunks, muted palette,
  lollipops gone; flat pastel ground, sparse/repetitive scatter, understory
  tufts small); `backlit_sunset` **2/5** (measured foliage peak RGB
  241,209,175 → max channel 241 ≤ 245, clip px 0 — but pale patchy glow is
  still not a warm directional rim; see KI-16); `ground_cover` **2.5/5**
  (tufts read as tapered grass tussocks in the debug sheet — 4/5 stylized /
  3.5 natural, no opaque rock-card bleeds after moving rock out of the mip
  atlas — but in-scene foreground tufts still show dark dense backs, scatter is
  sparse polka-dot and the scratch ground plane is featureless). Honest
  status: structural complaints fixed and verified by probes + renders, visual
  quality now mid-range (~2.5–3.5/5) not photoreal.
- **KI-22 — v0.5.0 ground-atlas mip bleed turned grass cards into rock
  quads (fixed v0.5.1).** `ATLAS_GROUND` 2×2 held grass tiles 0–2 plus a
  saturated rock tile 3; at coarse mips (anisotropic trilinear) the tiles
  averaged together, producing opaque mottled cream/grey rock-faced grass
  quads and alpha ≥ 0.5 rectangles in distant grass. Fixed by making all four
  `ATLAS_GROUND` tiles grass blade sprays (binary alpha ~40 % opaque) and
  moving the rock surface to standalone 256² `ATLAS_ROCK = 10`
  (`leaf_atlas(ATLAS_ROCK)`, `rock_mesh` UVs tile 0); `texture_memory_total`
  47,448,064 B. Residual: coarse mips still average blade alpha toward the
  dense core, so far grass reads as dark green blobs / can fade under cutoff.
- **KI-23 — Grass cards: narrow-base blade sprays, dark dense backs at
  grazing angles (Low).** `grass_tuft_mesh` = 3 crossed thin blade cards (6
  tris) with near-vertical up-biased normals; tiles paint arching blades from
  a narrow base fitted inside the tile box (`grass_fit_len`) so clumps taper
  instead of forming straight vertical walls. Remaining artifacts: three
  crossed planes overlap into a dense dark core; grazing views show planar
  cards; scatter still sparse/uniform on the scratch plane. Scratch rig draws
  grass with `receive_shadow = false` to avoid self-shadow slabs and lets
  ground receive tuft shadows.
- **KI-24 — Back-lit translucency calibration: numeric rule ≤ 245, visual
  glow still patchy (Low).** Translucency lowered to 0.22 broadleaf/maple,
  0.20 shrub/columnar, 0.12 conifer, 0.14 pine, 0 bare;
  `BACKLIT_LIMIT_SRGB = 245/255` (linear 0.9131), `BACKLIT_SUN` unchanged.
  Rendered probe (maple, foliage `receive_shadow = false`, sun ×3.6): peak RGB
  241,209,175, clip px 0. gpu3d still gates transmitted light by shadow
  visibility (KI-16 kept as documentation): dense crowns self-shadow, and the
  shadow-free probe lights whole camera-facing cards unevenly, reading as
  pale mint-ish patches rather than a warm rim. Tint stays the natural leaf
  albedo × warm sun; no clipping.
- **KI-25 — Crown coherence achieved via lattice fill; residual limits
  (Low).** `crown_form` + form-aware envelope + band×sector lattice fill give
  near coverage 0.96 mean aggregate (per-species 0.91–1.00), mid 0.92
  (0.84–1.00), fixture notch means ≤ 0.014 (worst body row 0.12–0.14; 12-seed
  sweep maxima: broadleaf 0.065, maple 0.053, pine 0.079, conifer 0.176,
  columnar 0.129, multi-stem shrub 0.361 from the natural V-gap between 2–3
  stems), broadleaf compactness 0.754, trunk visible 0.287–0.61 H (broadleaf,
  maple, columnar, pine ≥ 0.287). Residuals: `v5_axis` clamps lean to 4° and
  scales asymmetry without touching `tree_params` (frozen legacy/v4 pins);
  broadleaf/maple branch scaffold is still mostly hidden behind cards; shrub
  crowns remain dense moss-like mounds; far LOD is still cluster cards with
  no hysteresis.

### v0.5.0 rows (carried forward; v0.5.1 status noted)

- **KI-13 — v0.5.0 scratch render verdicts below the realism bar (Medium).**
  Superseded numbers in KI-21: v0.5.0 sheets scored broadleaf ~2/5, conifer
  ~2/5, bark ~3/5, forest ~2–3/5, backlit ~2.5/5, ground cover ~1.5–2/5,
  lineup ~2.5/5 (orchestrator FAIL on tree_closeup_day / forest_day and
  borderline FAIL on backlit_sunset). v0.5.1 scores ~2.5–3.5/5 (KI-21).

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
| KI-21 | 2026-12-27 | Medium | v0.5.1 vision verdicts mid-range (~2–3.5/5): tree 3, conifer 3, lineup ~3.4–3.5, bark 3, forest 2.5, backlit 2, ground 2.5 | whole library + scratch renderer | 3 vision rounds on `flora-v5-probe/out/*.png` (v0.5.1) |
| KI-22 | 2026-12-27 | Medium | Ground-atlas mip bleed mixed rock tile into grass cards → opaque rock quads; fixed by standalone ATLAS_ROCK; far-mip dark blobs remain | `src/textures.blood` ATLAS_GROUND/ATLAS_ROCK, `src/ground.blood` | dbg_grass/ground_cover renders + atlas probes |
| KI-23 | 2026-12-27 | Low | Crossed grass card cores look dark/planar at grazing angles; sparse uniform scatter on empty plane | `src/ground.blood` grass_tuft_mesh, grass tiles | dbg_grass vision rounds |
| KI-24 | 2026-12-27 | Low | Backlit numeric peak 241 ≤ 245, but glow still patchy pale (not warm rim) due to shadow gating/uniform card lighting | `flora_material`, `BACKLIT_LIMIT_SRGB`, run_backlit | backlit_scan + vision |
| KI-25 | 2026-12-27 | Low | Crown coherence probes pass; scaffold still hidden, shrub mossy, multi-stem V-gap, far LOD cluster cards | `crown_fill`, `crown_form`, `v5_axis` | coverage/notch/compact/trunk fixture + 12-seed sweep |
| KI-26 | 2026-12-27 | Low | Wind: normals not rotated (lighting static), local `.y/height` base-at-y=0 assumption (root skirts dip ≤0.22 m), instanced sprite/trunk local height mismatch | `src/wind.blood`, `flora_wind_seed`, `MeshOpts.wind` | wind fixture bounds + `wind_t0/t15` diff + vision |
| KI-27 | 2026-12-27 | Medium | Back-light floor uniform 0.35/0.30 lift flattens sunset contrast (faint neutral glow, not golden rim); peak ≤245 holds (241,193,160) | `flora_material.backlight_floor`, `foliage_backlit_vis`, `backlit_floor_peak` | backlit unit tests + `backlit_scan` + vision |
| KI-28 | 2026-12-27 | Medium | Grass clumps: 12–15 crossed flat cards, stiff vertical blades, boxy footprint/flat base, noisy shadow blotches; forest scatter reads as dots | `grass_clump_mesh`, `ATLAS_GRASS_BLADES`, `ground_cover_batch_clump` | clump geometry/scatter tests + `grass_closeup`/`forest_day` vision |
| KI-29 | 2026-12-27 | Medium | Near branch window undercuts crown (shelf/Y scaffold look), near/mid lower silhouette differs, scaffold hierarchy thin | `LOW_BARE_BASE_FRAC`, `CROWN_BASE_RAISED_FRAC`, `SCAFFOLD_LIMB_RADIUS_K` | branch_visibility probe + `tree_closeup_day` N=2 vision rounds |
| KI-30 | 2026-12-27 | Medium | Conifer whorl articulation (5–7 boughs/tier, 0.82 tier step, 3 vols) still reads fuzzy/merged at lineup distance | `build_v5_conifer`, `CONIFER_TIER_STEP_K`, `CONIFER_CORE_OPEN_K` | bough-count/notch/coverage tests + lineup vision |
| KI-31 | 2026-12-27 | Medium | v0.6 vision verdicts: tree 2.5, wind 3, backlit 2–2.5, grass 3, lineup ~2.3–2.4, forest 2–2.25; crown shape/occluded snag/flat ground residuals | whole library + scratch renderer | 2 vision rounds on `flora-v6-probe/out/*.png` |
| KI-32 | 2026-12-27 | Medium | Lacy near crowns broadleaf/maple only (×1.5 cards, ×0.60 size, maple ×0.91, twig clusters); seed gap spread 8–35 %, 12-seed broadleaf cov 0.603–0.915, ×2 vetoed | `lacy_crown_applies`, `LACY_CARD_*`, `crown_fill` | v0.7 lacy unit test + fixture `lacy`/`lacy_ref` + probe sweeps |
| KI-33 | 2026-12-27 | Medium | Leaf ORM 2×1024² (+8 MiB): alpha = transmission mask (not cutout), linear upload, broadleaf/maple only; no 2048² | `src/leaf_orm.blood`, `leaf_transmission` recipe | ORM channel/alpha tests + `flora_v7_textures.tsv` |
| KI-34 | 2026-12-27 | Medium | Blade clumps: 16 flat ribbon blades 112 tris, no LOD/collision, base on caller/grid height, 600 cap/48,000 B/67,200 tris; thin at 20–40 m | `src/blades.blood`, `ATLAS_BLADE_GEO`, `ground_cover_batch_blades*` | blade/collision/scatter tests + 0d `sheet_blade_cards.png` |
| KI-35 | 2026-12-27 | Low | Species-mix priors hand-tuned; class codes 0..5 require app/terrain adapter mapping; no ecological data | `src/species_mix.blood` | class/weight/trees_for_cell tests + fixture `species_mix` |
| KI-36 | 2026-12-27 | Low | 2048² atlases NO-GO (stay ≤1024²); dapple is broad card-shadow blobs not sun flecks; N·V golden rim NO-GO; backlit ORM peak unclipped ~219,189,115 | `texture_memory_total`, `leaf_orm`, backlit recipe | 0d `sheet_dapple.png` / `sheet_backlit.png` + peak check |
| KI-37 | 2026-12-27 | Low | gpu3d v0.14 wiring (`leaf_transmission`, `Wind.flutter_*`, `cutout_lod_max`, SSR opt) stays app-side; flora GPU-free; no fresh v0.7 render rig | README v0.14 recipe; `src/wind.blood`, `src/blades.blood` | API/field tests + gpu3d v0.14 README cross-check |
| KI-38 | 2026-12-27 | Medium | v0.7 vision evidence = 0d spike sheets + numeric probes, not a fresh multi-sheet gpu3d v0.14 pass; lacy partial GO, blades thin at distance | whole library + spike 0d | 0d sheets `wave11-spike-0d/out/sheet_*.png` + v0.7 probe7 |
| KI-39 | 2026-12-28 | Medium | Crown C default broadleaf/maple near only; albedo-only luma ratio 0.537–0.557 vs 0.55 tint (spike render 0.435–0.514); gap 14.8–26.1 %; no fresh v0.8 render pass | `build_crown_c`, `split_interior_cards`, `crown_c_probe`, `CROWN_*` | 9-probe fixture + spike 0V `sheet_crowns_*.png` + 0V `SPIKE.md` |
| KI-40 | 2026-12-28 | Low | Conifer crown centre moved from 1.35–1.40 H to 0.619 H; conifer cards differ from v0.7 at all LODs | `crown_center_v8`, `build_tree_v8` conifer path | conifer base probe + v8 parity test |
| KI-41 | 2026-12-28 | Medium | 16-tri 8-blade low clump + 2-seg 32-tri; radial sward 12/7/1.5 per m² → 5,161.6 clumps / 82,586 tris at 22 m; placement app-side, no LOD/mip/collision | `src/blades.blood`, `sward_*`, `blade_low_wind*` | clump/sward unit tests + `flora_v8_measured.json` + spike 0V sward sheets |
| KI-42 | 2026-12-28 | Low | Dry shrub atlas fixed warm recolor (mean sat 0.266); 4 dry tints 0.180–0.327; SHRUB tiers 192/1,598/4,292 (seed 211); scatter deterministic 2.4 m spacing, 480 cap, caller filters | `ATLAS_SHRUB_DRY`, `dry_shrub_*`, `SHRUB_TRIS_*`, `shrub_scatter_for_cell` | dry atlas/palette/tier/scatter tests + fixture shas + spike 0V `sheet_shrubs.png` |
| KI-43 | 2026-12-28 | Medium | Soft gating: literal 0V formula double-counts veg-dominant cells → gated form; built tph ≥ 2; landuse bundle-derived; raw units vs app spatial counts (ind +121 raw filtered to 0) | `soft_trees_per_ha_*`, `street_tree_prior`, `trees_for_cell_gated`, `landuse_class_of` | 1,600-cell fixture test + 0V `probe_app.txt`: res 234→372, golden 269→410, chicago 0→53, ind 93→93 |
| KI-44 | 2026-12-28 | Low | 67 tests; 27-PNG bake (16,194,662 PNG B; decoded 58,982,400 B); v7 fixture only texture total updated; app re-bake/radial sward/soft gating pending Phase 5 | fixtures `flora_v8_*`, `atlas_shrub_dry.png`, `scripts/gen_soft_sites_fixture.py` | fresh-copy `blood check` + 67/67 tests + `--tiles-dir` manifest |
| KI-45 | 2026-12-28 | Medium | Hero 5 m skeleton limiter: bare spear limbs, ribbon fork, no fine twig network outside 760 fill twigs (vision 3.0 @5 m vs 4.0 @10 m / 4.5 @25 m) | `build_tree_v9_hero_two_scale`, `src/growth.blood` | spike 0V `SPIKE.md` + `sheet_tree_5m.png` |
| KI-46 | 2026-12-28 | Low | Two-scale cards (every 4th ×2.2) read bimodal at 5 m; size ramp by twig age would be smoother | `HERO_BIG_K`, `HERO_BIG_EVERY`, `CardCtx.hero_big_*` | spike 0V vision rounds |
| KI-47 | 2026-12-28 | Medium | Sward blend softens but does not hide the 22 m detail horizon on flat ground (band/inner luma-std 0.97 passes; Q5 3 vs 2; terrain splat owed) | `sward_blend_ring*`, `src/hero.blood` | spike 0V `SPIKE.md` §4 + `sheet_sward.png` |
| KI-48 | 2026-12-28 | Medium | Dry cover alone misses Q5 gate: 301/603 tufts + 18 rocks, bare-rig 2–3/5 (confetti at distance, no contact AO); terrain v0.7 dry material binding | `dry_tuft_mesh`, `dry_tufts_mesh`, `dry_scatter_count`, `dry_rock_scatter_count` | spike 0V §5 + `sheet_dry*.png` |
| KI-49 | 2026-12-28 | Medium | Seasonal autumn/late NO-GO as linear tint (2/5 vision; green scanned atlas → olive); table data only, `seasonal_tint` identity, needs baked autumn atlas or blend-to-colour | `seasonal_tint*`, `SEASON_*` | spike 0V §6 + `sheet_seasonal.png` |
| KI-50 | 2026-12-28 | Low | Hero leaf atlas: ambientCG LeafSet004+005 CC0, 1024² 4×4 795,816 B + ORM 369,819 B (+8 MiB); sprig tiles 17–37 % opaque, not branch sprays; procedural atlas reads pale at hero | `ATLAS_LEAF_HERO/ORM`, `atlas_leaf_hero_info`, `scripts/material_sources.json`, fixtures | spike 0V §1 + ambientCG pages (`out/SOURCES.json`) |
| KI-51 | 2026-12-28 | Low | Hero GPU cost unqualified (bare rig loaded: v8 4.97 vs hero 4.62 ms; est +0.1–0.3 ms); ≤ 25 m band only (38 m → res ≈ +159k over gate); site est res +94.5k / golden +102.4k | `HERO_NEAR_BAND_M`, `HERO_MAX_TRIS` | spike 0V §7 + `bench_hero.txt` |
| KI-52 | 2026-12-28 | Low | Hero atlas is a committed external PNG (not generated by `leaf_atlas()`); mid crown C `count_k 1.0` tri-neutral (Δ −2/0/0 vs v8 mid), `2.0` +1.5k | `src/textures.blood`, `src/growth.blood`, fixtures `atlas_leaf_hero*.png` | fresh-copy check + 73/73 tests + `flora_v9_*` fixtures |
| KI-58 | 2026-12-29 | Medium | **Accepted (v1.1.0):** card count is tri-budget bound — 2-tri fold cards give 14,500 Full / 11,300 Light (+21–25 % vs v10); a 4-tri crease card halves that and measures a 30.8–40.8 % gap | `src/cards.blood` (`emit_card_quad_bent`), `src/growth.blood` `HERO11_*` | fixture tri table + gap/base sweep in Wave 15 C.3 |
| KI-59 | 2026-12-29 | Medium | **Accepted (v1.1.0):** the 15–30 % gap band needs `hero11_crown_k` crown-size normalization (q 0.40, clamp 0.55–2.20); v1.0's fixed size reads 43 %/37 % on seeds 157/177; cards on the largest crowns are ≈1.2× the reference edge | `hero11_crown_k_q`, `crown_env_area`, `src/growth.blood` | v11 gap sweep (q × base table) + `gap_v11` fixture |
| KI-60 | 2026-12-29 | Low | **Accepted (v1.1.0):** inward normals ship at a 0.45 mixed bias (ratio 0.75–0.82) because a fully inward 1.0 set shades the sun-facing canopy from behind | `CARD_NORMAL_INWARD`, `card_vertex_normal_inward` | inward-ratio tests incl. `inward_k = 0` control |
| KI-61 | 2026-12-29 | Low | **Accepted (v1.1.0):** sward band stops at 30 m (12–30 m, 2,542 clumps / 20,336 tris ≤ 25k pin) replacing the v1.0 68,080-tri pair; 30–40 m ground falls to the terrain lawn material; band tint dry mix calibrated on the procedural detail tile | `src/hero.blood` `SWARD_BAND_*`, `src/blades.blood` `blade_clump_mesh8` | sward band tests + `sward_band` fixture block |
| KI-62 | 2026-12-29 | Low | **Accepted (v1.1.0):** ground detail tiles are procedural 512² (+2,097,152 B decoded) with no scanned source; `texture_memory_total()` stays the frozen v1.0 palette and v1.1 consumers call `texture_memory_total_v11()`; the normal PNG (820,313 B) should ship BCn | `src/textures.blood` `ATLAS_GROUND_DETAIL_*` | ground detail tests + `flora_v11_textures.tsv` sha pins |
