# flora

Use when you need deterministic procedural vegetation with real growth-model
crowns and texture-driven foliage on **gpu3d v0.13 material v3** (wind,
back-light floor, ORM/env slots): 7 species
(broadleaf/oak, conifer fir/spruce, shrub, columnar, maple, pine, bare) built
from per-species multi-level branch skeletons (bole → scaffold limbs →
secondary branches → twigs) wrapped in dense 3D leaf-cluster card volumes, 3
LOD levels, 13 procedural RGBA atlases (1024²/512², RGB-dilated halo-free,
seasonal spring/summer variants + grass/ground + dense grass-blade atlas +
512² single-blade atlas + 512² dry sage/rabbitbrush shrub atlas) plus the
v0.9 baked 1024² hero leaf atlas + ORM pair, and a standalone 256² rock
surface texture, 6 tileable 512×1024 bark
albedo maps **plus 6 matching normal maps**, calibrated translucency/roughness/
backlight-floor materials with a tested back-lit energy rule, per-species wind
specs, visible near-LOD branch scaffolds, gpu3d `InstanceBatch`
records helpers (20-float per-instance records), and ground-cover builders
(grass tufts + dense grass clumps + leaf litter + boulders + density-masked scatter).
v0.7.0 adds lacy near-LOD crowns for broadleaf and maple (twig-attached clusters,
×1.5 cards / ×0.60 size, envelope sky gap 8–16 %), 2×1024² leaf ORM atlases
(inner-leaf AO / roughness / transmission mask for gpu3d v0.14
`leaf_transmission`), geometric blade-grass clumps (`blade_clump_mesh`,
16 ribbon blades = 112 tris, base y = 0, 512² single-blade atlas,
`ground_cover_batch_blades` capped at 600), a vegetation-density-class species
mix resolver (`species_mix_for`, `trees_for_cell`) and per-species leaf-flutter
wind parameters (`flora_wind_flutter`).
**v0.8.0** adds the Wave 12 **crown C** near recipe for broadleaf/maple
(eroded-cluster single cards ×2 count / ×0.5 size, every cluster twig-attached,
shell + interior split with interior tint **0.55**; near sky gap ~14.8–26.1 %,
near ≤12k tris), the **conifer crown-base fix** (`crown_center_v8` =
`crown_base_y + crown_h/2`), a **16-tri 8-blade low sward clump**
(`blade_clump_mesh16`, 2-segment 32-tri option) with the **radial sward density
profile** (12 / 7 / 1.5 clumps/m² at ≤5 / 5–12 / 12–22 m, ≈82.6k tris at 22 m)
and low-clump wind, a **512² dry sage/rabbitbrush shrub atlas**
(`ATLAS_SHRUB_DRY = 13`, +1 MiB → 56.25 MiB), SHRUB tri tiers 192 / 1,598 /
4,292 + deterministic `shrub_scatter_for_cell`, and **soft tree gating**
(`soft_trees_per_ha_gated`, `trees_for_cell_gated`, `street_tree_prior`,
`landuse_class_of`) with `scrub_eligible` / `shrubs_for_cell`.
**v0.9.0** adds the Wave 13 vegetation line: **hero near trees** for the ≤ 25 m
band (`build_tree_v9_hero_two_scale`, 22.2–22.9k tris over 3 species × 3
seeds, two-scale twig cards + 760 fill-twig cap, bound to the baked CC0 scanned
hero leaf atlas at slot `ATLAS_LEAF_HERO = 14` with ORM at slot
`ATLAS_LEAF_HERO_ORM = 15`, +8 MiB → **64.25 MiB**), **mid LOD crown C**
(`build_crown_c_lod(species, seed, LOD_MID, 1.0)`, tri-neutral vs v8 mid),
**sward blend ring** (`sward_blend_mesh` / `sward_blend_ring` 12–22 m at
3.0 clumps/m² + `sward_blend_feather_mesh` 22–26 m at 0.9/m², 59,936 tris as
one mesh), **Golden dry cover** (`dry_tuft_mesh` 6-tri crossed quads on the
dry shrub atlas, `dry_scatter_count(area, scrub_frac)` → 301 dry / 603 scrub
within 80 m, `dry_tufts_mesh` merged scatter, `dry_rock_positions` / 18 rocks),
and the **data-only seasonal tint table** (summer identity shipped; autumn/late
marked unimplemented per spike 0V NO-GO).
**v1.0.0** (Wave 14, spike 0V2) adds the **hero v10 two-level tree**
(`HeroLevel.Full` / `.Light` via `build_tree_v10_hero(species, seed, level)`:
shared wood skeleton with 1,500 fill twigs, `tree_skeleton_hash` invariant,
two-scale cards every 4th ×1.6, per-species card size (`hero10_size_k`), card
targets k=5/4 broadleaf+maple and k=6/5 conifer, Light cards an exact prefix
subset of Full; full 33.7–37.8k tris ≤ 40k, sky gap 23.1–26.0 %, pop 1.09 DN at
12 m / 0.21 DN at 25 m), the **sward horizon band** (`sward_feather_band_mesh`,
22–40 m at 0.3 clumps/m², 1,051 clumps / 16,816 tris, `1/r` height ramp
0.42 → 0.231, `sward_band_colour` terrain albedo match ×1.12 gain), and
`crown_gap_probe_cards` for the hero atlas.
**v1.1.0** (Wave 15 C.3) adds the **hero v11 bent-card tree**
(`build_tree_v11_hero(species, seed, level)`: a 1,300-twig *prepass* so the bark
is byte-identical across levels, 14,500 `Full` / 11,300 `Light` **bent
3D-oriented cards** with **inward-facing normals** for backlight, crown-size
normalization `hero11_crown_k` that holds the 15–30 % silhouette gap across
seeds — 37.3–37.7k / 30.9–31.3k tris, inward ratio 0.75–0.82, Light an exact
prefix subset), the **12–30 m sward band** (`sward_band_mesh`, 8-tri four-blade
clumps, 1.6/0.8 clumps/m², 2,542 clumps / 20,336 tris ≤ 25k/site,
`sward_horizon_tris_for`, `sward_band_colour_v11`), and **ground detail albedo +
normal tiles** (`ATLAS_GROUND_DETAIL_ALBEDO/NORMAL`, 512² tileable, luminance +
dry straw variation, +2 MiB). `build_tree_v10_hero` and every v1.0 sward recipe
stay frozen.

Status: **v1.1.0** (Blood 0.0.19). Pure data library: no `needs`, no failures,
no I/O, no GPU dependency. Dependencies `geom` and `png` (`Dep { name: "geom" }`,
`Dep { name: "png" }`). No app/sky vocabulary.

v0.5.0 is the Wave 9 Phase 4a realism leap over v0.4.0 (which remains
available as `build_tree_v4`, `tree_anchor_stats_v4`, `foliage_batch_*` and is
pinned by `tests/fixtures/flora_v4_measured.json`; v0.3.0 legacy geometry is
still `build_tree_legacy` / `tree_batch_add`):

- **Growth-model crowns** (`src/growth.blood`): each species has a real
  multi-level skeleton (broadleaf stout bole → 4–7 scaffold limbs → 2–4
  secondaries each → tertiary twigs; conifer straight leader + 10–14 tier
  rings with tier length decreasing upward and slight droop; pine bare lower trunk +
  irregular flat-topped crown clusters; columnar narrow fastigiate bundle;
  maple vase-rounded dome; shrub multi-stem; bare winter skeleton) and leaf
  clusters rendered as 3D card volumes — 2–3 cards per cluster at branch tips
  and twigs, 0.45–2.20 m varied sizes by species (crown-relative, LOD scaled), varied roll/pitch around branch outward,
  outward-biased normals, 4 shade bands, densely packed to fill the crown
  envelope. Crown coverage is measured by a 3-view raster probe
  (`crown_coverage`).
- **Leaf atlases v5** (`src/textures.blood`): 4×1024² 4×4 tile atlases
  (broadleaf summerr, maple, conifer, broadleaf spring) and 5×512² 2×2 tile
  atlases (ovate, pine, shrub, maple spring, ground) with 6 px transparent
  edge padding, per-tile alpha noise dither, 2 px RGB dilation into
  transparent texels + mean-colour fill for far texels (no black mip halos),
  and distinct shade bands. Spring variants are lighter/yellower.
- **Bark v5**: 512×1024 tileable albedo **and** 512×1024 tileable normal map
  per bark kind (oak grey-brown fissured, maple smooth grey, conifer reddish
  scales, pine plated orange-brown, columnar columnar bark, bare pale birch
  with lenticels); albedo is modulated by the relief height so ridge crests
  read lighter and furrows darker (coherent with the normal map); normal map
  probes mean/energy/periodicity.
- **Material calibration**: `TreeMaterial` / `flora_material(species)` →
  `{ translucency, roughness, specular, env_reflect, normal_strength,
  backlight_floor }` (broadleaf/maple 0.22, shrub/columnar 0.20, conifer 0.12,
  pine 0.14, bare 0; roughness 0.90–0.94; specular 0.04–0.06;
  env_reflect 0.01–0.02; normal_strength 1.0; backlight_floor 0.35 leafy,
  0.30 conifer/pine, 0 bare) plus `BACKLIT_SUN`, `BACKLIT_LIMIT_SRGB` (245/255),
  `foliage_backlit` / `foliage_backlit_vis`, `backlit_peak` /
  `backlit_floor_peak` implementing and testing the v0.13 back-lit energy rule
  (brightest leaf texel lit from behind at `BACKLIT_SUN` stays ≤ 245/255 sRGB,
  no clipping).
- **Instancing**: `TreeInstances` (positions, yaw, scale, tint rgb, uv_flip),
  `tree_instance_record` → 20-float gpu3d record (column-major Mat4 +
  linear tint + uv_flip), `export_instance_records` for canonical
  (species, LOD) meshes, and a cluster draw path (`export_card_records`
  atlas-card sprites, `export_trunk_records` canonical trunk prism,
  `export_instance_records` bare skeletons) that renders any 120-tree mixed
  3-LOD list in **14 draws** (6 card atlases + 5 trunk bark kinds + 3 bare
  LOD skeletons; ≤ 20 target).
- **Ground cover** (`src/ground.blood`): `grass_tuft_mesh(seed)` (3 crossed
  thin blade cards, 6 tris), `rock_mesh(seed)` (110-tri low-poly boulder,
  standalone `ATLAS_ROCK` texture), and `ground_cover_batch(...)` emitting density-masked 20-float instance records
  for tufts and sparse rocks over a flat or sloped rectangle.
- **Compatibility**: all v0.4 `TreeParts`, `FoliageBatch`, `MeshBuf`, `Rng`,
  `slot_tint`, `SpeciesSpec`, `LOD_*`, `SPECIES_*` API is preserved; `build_tree`
  and `tree_anchor_stats` dispatch to the v5 recipes; `build_tree_v4` /
  `tree_anchor_stats_v4` freeze v0.4 geometry.

**v0.5.1 (crown coherence + material/ground-cover polish)** responds to the
v0.5.0 vision FAIL review (fragmented lobe crowns, hidden trunks, confetti
foliage, patchy conifer, mint backlit highlights, blocky grass):

- **Single-envelope crowns with 3/2 variants.** `crown_form(species, seed)` →
  broadleaf/maple 0 round dome, 1 taller oval, 2 broad spreading; conifer 0
  taller narrower / 1 fuller; shrub 0 single mound / 1 multi-stem (2–3 stems);
  pine/columnar/bare 0/1. `crown_env_width_k(species, form)` scales crown
  width (broadleaf/maple 1.0/0.86/1.12; conifer 0.90/1.08; shrub 1.05/0.96;
  pine 1.0/1.10; columnar 1.0/0.92/1.12) and
  `crown_env_radius_form(species, form, t)` gives the smooth radial envelope
  (round/oval `sin(pi t^p)^q` peaking at 0.30–0.62 H; conifer full cone
  `(1-t)^0.92`/`^0.78`; pine flat-topped `(1-|2t-1|^4)^0.5`; columnar
  normalized `t^0.35(1-t)^b` flame; shrub low mound). `crown_env_radius` stays
  the frozen v0.3/v0.4 curve. `crown_fill` walks a scrambled height-band ×
  azimuth-sector lattice with cycling radial layers (outer 0.84–0.98, mid
  0.52–0.82, inner 0.24–0.54, any) so every band/sector gets clusters and the
  silhouette reads as one mass; an open inner core is left for pine
  (`t 0.18–0.92, r < 0.38`) and a small trunk window (`t < 0.10, r < 0.22`) for
  broadleaf/maple/pine. Tree cards are floored at `0.282 H` so the bole stays
  clear; v5 builders cap trunk lean at 4° and scale the crown-offset asymmetry
  in a `v5_axis` helper (tree_params unchanged → legacy/v4 fixtures frozen).
- **Visible bole, root flare, scaffolds.** v5 builders use flare 1.55–1.70,
  buttress roots/skirt, 3–6 scaffold limbs (broadleaf/maple) reaching into the
  lower/mid crown with secondaries and twigs, 12–16 columnar scaffold limbs,
  9–13 pine limbs + dead stub limbs on the clear bole; conifer = straight
  leader + **10–14 tier rings**, each ring 6–9 drooping bough cards radiating
  around the leader (phase-rotated per tier) plus lateral sub-boughs and an
  apex tuft → continuous cone.
- **Twig-spray leaf cards, calm brightness.** Each leaf tile is one coherent
  spray with a twig spine (12–35 leaves: broadleaf 26 lobed oak, maple 15
  palmate, ovate 24, shrub 30). Near card size windows: broadleaf/maple
  0.90–2.20 m, pine 0.70–1.60 m, conifer 0.75–1.70 m, columnar 0.55–1.50 m,
  shrub 0.45–1.25 m; 2–3 cards per cluster. Every tile's opaque luma is
  soft-clamped into `[0.86, 1.12] × tile mean` (`ATLAS_LUMA_LO/HI`) and shade
  band factors are `[0.90, 0.95, 1.00, 1.10]` (`card_shade_tint` ±10 %). Leaf
  palette is desaturated natural olive/forest (base ≈ `#5a6b4d`–`#5c6e4e`,
  mean saturation 0.286–0.335, hue 85–100°); spring variants are lighter and
  slightly yellower, not neon. Ghastly pinholes and hot lime specks are gone.
- **Calm bark.** Olive-brown palettes with softer relief shading (no orange-red
  saturation, lower contrast stripes); normal maps unchanged.
- **Translucency calibration.** `flora_material`: broadleaf 0.22, maple 0.22,
  shrub 0.20, columnar 0.20, conifer 0.12, pine 0.14, bare 0. `BACKLIT_LIMIT_SRGB
  = 245/255`; the rendered backlit probe (maple, foliage `receive_shadow =
  false`, sun ×3.6) peaks at RGB 241,209,175 (max channel 241 ≤ 245), clip px 0.
- **Crown coherence probes.** `CrownCoverage` (see below) now also reports
  `notch_mean`, `notch_max` (largest interior empty horizontal gap per
  crown-body row / row width, rows `t ∈ [0.12, 0.86]`), `compactness`
  (silhouette px / bbox area), `aspect` (foliage hit bbox w/h) and
  `trunk_visible_front/side` (lowest foliage height near the trunk axis / H).
- **Ground cover rebuild.** `grass_tuft_mesh` = 3 crossed thin blade cards at
  60° steps (6 tris, 0.34–0.50 m wide, 0.35–0.50 m tall, near-vertical
  up-biased normals). `ATLAS_GROUND` 2×2 is **all four grass blade-spray tiles**
  (binary alpha, 256 px, ~40 % opaque, arching upright blades from a narrow
  base fitted inside the tile box); the rock surface moved to the standalone
  256² `ATLAS_ROCK = 10` (`leaf_atlas(ATLAS_ROCK)`), so grass mip levels never
  bleed rock texels (the v0.5.0 rock tile inside the ground atlas turned
  distant grass quads into opaque mottled rock cards). `rock_mesh` UVs point at
  `ATLAS_ROCK` tile 0; `GroundCover.tris_per_tuft = 6`, 500 tufts = 3,000 tris.

**v0.6.0 (Wave 10 Phase 3 — wind, back-light floor, branch structure, grass
clump atlas and LOD budgets)** responds to the Wave 10 shader-leap plan (Decisions 7/8/9):

- **Per-species wind specs** (`src/wind.blood`): `WindSpec { amp, freq, height,
  dir }` (gpu3d `Wind`-compatible), `flora_wind(species)` and
  `flora_wind_seed(species, seed)`. Amp broadleaf/maple 0.085–0.09, conifer
  0.04, shrub 0.05, columnar 0.04, pine 0.05, bare 0.03; freq 0.80–1.25 rad/s;
  `dir = (1, 0)`; `height` matches the tree height (canonical or per-seed) so
  the gpu3d `local.y / height` bend reaches 1 at the crown apex. All v5/v6
  meshes have base at local y = 0 (root skirts dip ≤ 0.22 m below for terrain
  seating; pinned in `tests/fixtures/flora_v6_measured.json`). `wind_spec_valid`
  mirrors gpu3d validation; `wind_bend(height, y)` is the quadratic bend rule.
- **Back-light floor:** `flora_material(species)` gains `backlight_floor`
  (0.35 broadleaf/maple/shrub/columnar, 0.30 conifer/pine, 0 bare) and
  `BACKLIGHT_FLOOR_LEAFY` / `BACKLIGHT_FLOOR_CONIFER`;
  `foliage_backlit_vis(..., sun_vis)` and `backlit_floor_peak` implement the
  gpu3d v0.13 `max(sun_vis, floor)` transmission rule. Translucency values are
  unchanged; the worst-case backlit peak stays ≤ 245/255 (tested).
- **Visible branch structure (near LOD only):** broadleaf/maple raise the crown
  base to `CROWN_BASE_RAISED_FRAC = 0.335 H` and skip all leaf volumes centred
  below `LOW_BARE_BASE_FRAC = 0.435 H` (bare scaffold window; mid/far keep the
  closed shell); remaining lower-shell samples are thinned 30 %
  (`LOW_SHELL_THIN_K`). Primary scaffold limb radius × `SCAFFOLD_LIMB_RADIUS_K
  = 1.4` (broadleaf/maple, within 1.3–1.5) and ×1.30 (columnar/pine); maple/
  broadleaf near gain 2–3 under-crown scaffold limbs with secondaries.
  `SCAFFOLD_BARK_TINT = [0.78, 0.76, 0.72]` is exported for darker lower-limb
  draws. Near coverage stays high (broadleaf 0.958, maple 0.859, conifer 0.949),
  while the measured lower-crown window fill drops from 0.988 → 0.825
  (broadleaf) and 0.899 → 0.307 (maple) vs the closed mid shell.
- **Conifer whorl articulation:** 5–7 boughs per tier (was 6–9), alternating
  odd-tier radius step `CONIFER_TIER_STEP_K = 0.82` with +0.05 pitch, 3 needle
  volumes per bough (was 4) and a 40 % thinner inner core
  (`CONIFER_CORE_OPEN_K = 0.60`), keeping lateral sub-bough twigs; near
  coverage 0.933–0.994, notch ≤ 0.26.
- **Dense grass-blade atlas + clumps:** new `ATLAS_GRASS_BLADES = 11` (512²,
  2×2 tiles = 4 shade bands, ~300 thin arching blades per tile, 58–59 % opaque,
  binary alpha, RGB-dilated, green-dominant); `grass_clump_mesh(seed)` /
  `grass_clump_mesh_kind(seed, kind)` emit 12–15 crossed thin blade cards
  (24–30 tris, inside 18–36), 0.30–0.50 m tall, base y = 0, up-biased normals,
  blade-atlas UVs; `grass_clump_height`, `grass_clump_tris`, `clump_card_count`;
  `grass_clump_wind()` (amp 0.085, freq 1.20, height 0.50); `litter_mesh(seed)`
  (1–3 flat leaf-litter decals, 2–6 tris, 0.010–0.035 m high, broadleaf atlas);
  `ground_cover_batch_clump(...)` scatters density-masked clumps on flat/sloped
  ground with the 20-float instance-record format, capped at `GRASS_CLUMPS_MAX
  = 400` (32,000 B).
- **Budgets:** 24-seed near tri ranges stay inside 5–9k (max pine 7,964;
  broadleaf 7,135–7,494); 120-tree mixed 3-LOD batch **144,785 tris** (≤175,000
  budget; near 62,938 / mid 62,291 / far 19,556), 342,465 verts, 21 groups,
  **14 draws**; 120 near-only 734,594 tris, 12 draws. Textures: 48,496,640 B
  (≈ 46.25 MiB) — adds the 1 MiB grass-blade atlas; atlases remain ≤1024².
- **Frozen compatibility:** `build_tree_v5`, `tree_structure_v5`,
  `crown_coverage_v5`, `tree_anchor_stats_v5` and `build_v5_full_legacy` /
  `build_v5_meshes_v5` reproduce the v0.5.1 recipe pinned byte-for-byte by
  `tests/fixtures/flora_v5_measured.json`; new fixture
  `flora_v6_measured.json` pins v0.6.0.

**v0.7.0 (Wave 11 Phase 4a — lacy crowns, leaf ORM, blade clumps, species mix,
flutter)** responds to the Wave 11 high-end realism plan (Decision 6 lacy
crowns GO-partial, leaf ORM GO +8 MiB, 2048² atlases NO-GO, blades GO with
16 blades/clump, N·V golden rim NO-GO):

- **Lacy near crowns (broadleaf + maple only):** `lacy_crown_applies(species,
  lod)` is true only for `SPECIES_BROADLEAF`/`SPECIES_MAPLE` at `LOD_NEAR`.
  `LACY_CARD_COUNT_K = 1.5` (near card target 4,800 → **7,200 tris**, near
  total ≈9.5–10.0k), `LACY_CARD_SIZE_K = 0.60` (broadleaf), `LACY_CARD_SIZE_K
  _MAPLE = 0.91` (maple), `lacy_size_k_for(species)`, `LACY_GAP_BAND_MIN/MAX =
  0.08/0.16`. Half the near crown-fill samples anchor the cluster on the
  nearest scaffold point (twig-attached clusters inside the crown) and the
  radial fill layers are mid/inner-biased (`0.60+0.32u`, `0.42+0.34u`,
  `0.20+0.32u`, any `0.12+0.86u`) instead of the closed v0.6 shell. Envelope
  sky gap: broadleaf reference seeds 137/101/255 **14.8 / 16.2 / 15.5 %** (mean
  **15.5 %**, coverage 0.845, v0.6 0.3–4.2 %); maple 137/101/255 **8.0 / 14.9 /
  14.4 %** (coverage 0.851–0.920). Anchor invariant holds (`stray == 0` over
  24 seeds/species). Conifer/columnar/shrub/pine/bare and all mid/far LODs are
  **byte-identical to v0.6** (`build_tree_v6` / `tree_structure_v6` /
  `tree_anchor_stats_v6` / `crown_coverage_v6` / `crown_gap_probe_v6` frozen;
  `build_tree` / `tree_structure` / `tree_anchor_stats` / `crown_coverage` /
  `crown_gap_probe` dispatch to the v0.7 recipe). Explicit control:
  `build_tree_lacy(species, seed, count_pct, size_pct, lod)` /
  `lacy_size_k_for` — ×2 cards is NOT offered (0d NO-GO).
- **Leaf ORM atlases** (`src/leaf_orm.blood`): `OrmAtlas { kind, w, h, rgba }`
  for the two 1024² near foliage atlases (`ATLAS_BROADLEAF`, `ATLAS_MAPLE`) =
  **2 × 4,194,304 B = 8,388,608 B (+8 MiB)**; `leaf_orm_atlas(kind)`,
  `leaf_orm_texture(species)` (species → ORM atlas, unknown/bare → broadleaf),
  `leaf_orm_png(kind)`, `leaf_orm_png_species(species)`, `leaf_orm_bytes`,
  `leaf_orm_memory_total()`, `leaf_orm_kind_at`, `leaf_orm_species_supported`,
  `leaf_orm_valid`. Channels (linear, same tile layout as `leaf_atlas`):
  **R inner-leaf AO** `clamp(1 - 0.42·density, 0.55, 1.0)` (148–237/239),
  **G roughness** `clamp(0.88 + 0.08·(1-density), 0.84, 0.97)` (224–241/242),
  **B = 0** metalness, **A transmission mask** `0.20–0.80` (51–191/192) where
  `density` is local cutout-opaque density in an 11×11 window over the 256 px
  atlas tile. Transparent texels carry the tile mean ORM values (alpha is
  data, not a cutout) so minified mips never bleed zero. Upload **linear**
  (no sRGB), clamp, mips allowed; feed `MeshOpts.leaf_transmission = true`
  (gpu3d v0.14 uniform flag 128, sampler 6).
- **Geometric blade-grass clumps** (`src/blades.blood`): `blade_clump_mesh
  (seed)` / `blade_clump_mesh_kind(seed, kind)` → `ClumpMesh { seed, kind,
  atlas = 12, cards = 16, height, tris = 112, mesh }`; 16 tapered ribbon blades
  (3 segments + pointed tip = 7 tris each), **112 tris / 144 verts**, base
  exactly **y = 0**, curved up-biased per-vertex normals (mean ny ≈ 0.72–0.73
  + cross-blade), heights 0.341–0.428 m, width/depth 0.26–0.41 m, blade-atlas
  UVs. `blade_clump_tris(seed)` = 112, `blade_clump_verts(seed)` = 144,
  `blade_clump_height(seed, kind)` matches `grass_clump_height`. New
  **`ATLAS_BLADE_GEO = 12`** 512² single-blade atlas (2×2 tiles = 4 shade
  bands, 256 px tiles, binary alpha, 58 % opaque, RGB-dilated, green
  dominant) via `blade_geo_atlas()` / `blade_geo_png()` /
  `leaf_atlas(ATLAS_BLADE_GEO)` / `atlas_dims(12) = [512,512,2,2]` (1 MiB).
  Scatter: `ground_cover_batch_blades(seed, x0, z0, width, depth, density, y0,
  slope_x, slope_z, scale_min, scale_max)` and
  `ground_cover_batch_blades_grid(seed, x0, z0, width, depth, density,
  heights, nx, nz, scale_min, scale_max)` return `ClumpCover` with 20-float
  gpu3d records, cap **`BLADE_GEO_MAX_CLUMPS = 600`** (**12,000 floats =
  48,000 B**, **67,200 tris**), jittered 1.15 m cells gated by the same
  density mask; flat/slope y and bilinear terrain height seating. Caller seats
  clumps on terrain height (grid sampling handles DEM/heightfield). Card
  clumps (`grass_clump_mesh`, `ground_cover_batch_clump`) remain available.
- **Density-aware species mix** (`src/species_mix.blood`): class codes 0..5 =
  none / grass / scrub / tree / built / water (`VEG_CLASS_NONE = 0`,
  `VEG_CLASS_GRASS = 1`, `VEG_CLASS_SCRUB = 2`, `VEG_CLASS_TREE = 3`,
  `VEG_CLASS_BUILT = 4`, `VEG_CLASS_WATER = 5`, `VEG_CLASS_COUNT = 6`);
  `veg_class_has_trees` (tree, scrub). `species_mix_for(dominant_class,
  veg_fraction, trees_per_ha, seed) -> Vec<SpeciesWeight { species, weight }>`:
  tree → broadleaf + maple + conifer + pine (priors jittered ±20 % per species
  by seed, normalised to sum 1.0 exactly; seed 42 @12 trees/ha gives 0.4145 /
  0.2559 / 0.2347 / 0.0949), scrub → shrub (dominant, ≥0.60) + columnar small,
  grass → empty (clumps only; `clump_density_for` = 0.85·veg_fraction),
  built/none/water → empty, tree cells below `VEG_MIX_MIN_TREES_PER_HA = 1.0`
  or `VEG_MIX_MIN_FRACTION = 0.05` → empty; NaN/negative/unknown safe → empty.
  `clump_density_for(dominant_class, veg_fraction)` (grass 0.85×, scrub 0.45×,
  tree 0.30×, hard classes 0). `trees_for_cell(trees_per_ha, area_m2, cap)`
  = round(trees_per_ha·area/10000) clamped to `cap` (12/ha·1000 m² = 1;
  100/ha·5000 m² cap 50 = 50). Documented mapping: the app/terrain adapter
  passes its density-grid `dominant_class` code directly (0..5).
- **Wind flutter:** `flora_wind_flutter(species) -> WindFlutter { amp, freq }`
  (amplitude in metres, frequency rad/s) capped by `WIND_FLUTTER_AMP_MAX =
  0.035`, `WIND_FLUTTER_FREQ_MIN/MAX = 4.5/7.0`; broadleaf 0.030 / 6.2,
  maple 0.032 / 6.6, conifer 0.012 / 5.0 (needle boughs flutter least),
  pine 0.016 / 5.4, shrub 0.026 / 6.8, columnar 0.022 / 6.0, bare 0 / 0.
  `WindSpec` gains `flutter_amp` / `flutter_freq`; `flora_wind(species)` /
  `flora_wind_seed(species, seed)` fill them from `flora_wind_flutter`;
  `blade_wind()` returns `BladeWind { amp 0.085, freq 1.20, height 0.50,
  dir (1,0), flutter_amp 0.030, flutter_freq 6.2 }` matching
  `grass_clump_wind()` flutter fields. `wind_spec_valid` rejects negative
  `flutter_amp` and `flutter_freq == 0` with `flutter_amp > 0`.
- **Budgets:** 24-seed near tris (lacy) ≈9.5–10.1k for broadleaf/maple;
  broadleaf 9,553–9,673, maple 9,797–10,022 on fixture/reference seeds; other
  species unchanged. 120-tree mixed 3-LOD batch **151,987 tris** (near 70,140 /
  mid 62,291 / far 19,556; v0.6 144,785; ≤175,000), 356,869 verts, 21 groups,
  **14 draws**; 120 near-only **818,606 tris**, 12 draws. Textures:
  **57,933,824 B = 55.25 MiB** (46.25 MiB v0.6 + 8 MiB ORM + 1 MiB blade
  atlas); atlases stay ≤1024² — **2048² atlases are not shipped** (0d NO-GO).
- **Fixtures/PNGs:** `flora_v7_measured.json` pins lacy (6 fixture seeds + 6
  reference seeds), ORM stats/sha, blade atlas/clumps/scatter/wind, species
  mix cases, trees_for_cell, flutter, texture memory, batch120, anchors;
  `flora_v7_textures.tsv` + `leaf_orm_broadleaf.png`, `leaf_orm_maple.png`,
  `atlas_blade_geo.png`; existing 23 PNGs/TSVs unchanged. `--tiles-dir <dir>`
  writes the full **26-PNG** bake matrix + `manifest.tsv` + `NOTES.md` for an
  app/asset pipeline. v0.5/v0.6 fixtures stay byte-identical (verified).
- **gpu3d v0.14 recipe (named consumer):** upload leaf atlases sRGB + leaf ORM
  linear (clamp, mips); draw cards with `MeshOpts { albedo: leaf_atlas,
  orm: leaf_orm, leaf_transmission: true, alpha_test: true, alpha_cutoff: 0.5,
  double_sided: true, cast_shadow: true, wind: flora_wind_seed(sp, seed) }`
  (`Wind` carries `flutter_amp`/`flutter_freq`; gpu3d v0.14 uniform is 168
  floats, flag 128 = leaf transmission, slot 8 detail B normal, sampler 6
  detail2); shadows via `ShadowConfig.cutout_lod_max` / `gpu3d_shadow_new`
  (cutout LOD clamp); SSR stays optional (`gpu3d_ssr_*`, ≤ +0.7 ms gate,
  measured +0.125–0.161 ms at 12 steps); contact shadows default OFF. Blade
  clumps: bind `blade_geo_atlas()` (sRGB RGBA8 albedo with alpha test), draw
  `blade_clump_mesh(seed)` instances from `ground_cover_batch_blades*`
  records, `wind: blade_wind()` (base sway + blade flutter). N·V golden rim is
  NO-GO (rim comes from ORM transmission, not N·V).

**v0.8.0 (Wave 12 Phase 3c — crown C, low sward clump, dry scrub, soft gating)**
responds to Wave 12 Decision 7 (spike 0V GO; the literal 0V soft-tree formula
double-counts `class_fracs.tree/shrub` on veg-dominant cells, so the gated form
ships as the recommended one):

- **Crown C near (broadleaf + maple default; `crown_c_applies`):** the v0.7
  lacy near recipe becomes **variant B + all clusters twig-attached** —
  `CROWN_ERODE_COUNT_K = 2.0`, `CROWN_ERODE_SIZE_K = 0.5` (broadleaf),
  `CROWN_ERODE_SIZE_K_MAPLE = 0.80`, `CROWN_ERODE_SIZE_K_CONIFER = 0.62`,
  `CROWN_ERODE_SIZE_K_C = 1.10`, `crown_c_size_k(sp)` → 0.55 broadleaf /
  0.88 maple / 0.682 conifer; one card per leaf volume (`single_card`) with
  per-card hue tile/normal jitter, all fill clusters anchored on the nearest
  twig (`twig_all`). `split_interior_cards` splits cards into shell and
  interior (`CROWN_INTERIOR_RF = 0.62`, `ty ∈ [0.10, 0.88]`), drawn with
  **`CROWN_INTERIOR_TINT = 0.55`**; `build_crown_c(sp, seed, lod)` →
  `CrownC { bark, cards (shell), interior, species, seed, lod }`,
  `crown_c_merged(c)` merges shell+interior into the default `TreeParts.cards`
  (band-contiguous), and `crown_c_probe(sp, seed, lod)` → `CrownCProbe`
  reports gap/coverage, bark/shell/interior/total tris, interior fraction,
  luma p80 shell/interior + ratio, back-lit sRGB peak, card quads/tiles/bands.
  Multi-seed (broadleaf 101/137/255, maple 329/370/411, conifer 137/157/177):
  gap **0.148–0.261** (band 0.14–0.30), total **9,076–11,132 tris** (gate ≤
  12,000), interior fraction 0.50–0.73, luma ratio (albedo-only probe)
  0.537–0.557 with the 0.55 tint (spike 0V rendered p20/p80 was 0.435–0.514 ≤
  0.55), back-lit peak ≤ 0.527 sRGB (≤ 245/255), card tiles 9–15, shade bands
  3–4. Fixture/reference seeds: broadleaf 137 gap 24.2 % / 10,042 tris
  (bark 2,458 + shell 2,048 + interior 5,536), maple 370 gap 26.1 % / 9,446
  tris, conifer forced-C 137 gap 17.4 % / 11,132 tris. Default `build_tree` =
  `build_tree_v8`; v0.7 frozen as `build_tree_v7` / `crown_gap_probe_v7` /
  `crown_coverage_v7` / `tree_structure_v7` / `tree_anchor_stats_v7`.
- **Conifer crown-base fix:** `crown_center_v8(species, p)` uses
  `crown_base_y(p) + crown_h/2` (conifer 137: base 2.571 m, old centre 14.587 m
  = 1.35 H, new centre 6.684 m = 0.619 H; broadleaf/maple/columnar/pine/shrub
  unchanged). Default v8 conifer keeps the closed-shell v0.6/v0.7 recipe at
  all LODs with the fixed centre; `crown_center` (legacy) stays frozen for
  v0.4–v0.7 fixture parity.
- **Low sward clump + radial density** (`src/blades.blood`, `src/wind.blood`):
  `blade_clump_mesh16(seed)` / `blade_clump_low_mesh(seed, 1)` → 8 ribbon
  blades, **16 tris / 32 verts**, base y = 0, heights 0.341–0.428 m, sampling
  `ATLAS_BLADE_GEO`; `blade_clump_low_mesh(seed, 2)` → 32 tris / 48 verts;
  `blade_clump_low_mesh_ex(seed, segs, ring_r, h_k)` for tuned lawn tufts;
  `blade_low_wind()` / `blade_low_wind_spec()` = base sway 0.085 m / 1.20
  rad/s / 0.50 m, **no flutter**; `blade_wind()` unchanged. The 112-tri
  16-blade `blade_clump_mesh` stays available. Radial sward helper:
  `SWARD_NEAR/MID/OUTER_RADIUS_M = 5/12/22`, `SWARD_NEAR/MID/OUTER_DENSITY =
  12/7/1.5` per m², `sward_density_at(r)`, `sward_radial_clumps(r)`
  (22 m → 5,161.6 clumps), `sward_radial_tris(r, tris_per_clump)` (22 m × 16 =
  **82,586 tris**; ×32 = 165,172).
- **Dry scrub atlas + SHRUB tiers + scatter** (`src/textures.blood`,
  `src/species_mix.blood`): `ATLAS_SHRUB_DRY = 13` 512² 2×2 atlas derived from
  `ATLAS_SHRUB` with a fixed sage/rabbitbrush warm recolor (every opaque pixel
  R ≥ G ≥ B; avg 97/90/71, mean saturation **0.266** in 0.18–0.33; 1,048,576 B
  → texture set **58,982,400 B = 56.25 MiB**); `dry_shrub_atlas()`,
  `dry_shrub_png()`, `dry_shrub_tint(kind, seed)` (4 kinds: sage, rabbitbrush,
  dry olive, gold; R ≥ G ≥ B, sat 0.180–0.327, deterministic jitter),
  `dry_shrub_tint_for(seed)`, `tint_saturation`, `DRY_SHRUB_COUNT = 4`.
  `SHRUB_TRIS_FAR/MID/NEAR = 192 / 1,598 / 4,292` (seed 211; pinned in tests +
  `flora_v8_measured.json`). Scrub helpers: `SCRUB_MIN_FRAC = 0.15`
  (effective fraction `max(class_fracs.shrub, osm_scrub_frac)` — WorldCover
  shrub is 0 on all baked fixtures, OSM `natural=scrub` carries Golden),
  `scrub_frac`, `scrub_eligible`, `SCRUB_SHRUBS_PER_HA = 90`,
  `SCRUB_CELL_CAP = 480`, `SCRUB_SPACING_M = 2.4`, `shrubs_for_cell(...)`,
  `shrub_scatter_for_cell(seed, x0, z0, cell_m, shrub_frac, osm_scrub_frac,
  per_ha, cap)` → `Vec<ShrubInstance { x, z, yaw, scale, seed, kind, tint }>`
  (jittered, min spacing 2.4 m, scale 0.62–1.02, dry palette tint); caller
  applies road/building/slope clearance and terrain seating.
- **Soft tree gating** (`src/species_mix.blood`): `LANDUSE_NONE/RESIDENTIAL/
  MIXED/INDUSTRIAL/CORE = 0..4`, `landuse_class_of(building_landuse_str)`,
  `street_tree_prior(landuse, built_frac)` — residential 10→6 trees/ha across
  built 0.35→0.85, mixed 3, industrial 1, core 0, all gated 0 at built ≤0.20
  ramping to full at ≥0.40; `SoftTreeCell { trees_per_ha, tree_frac,
  shrub_frac, built_frac, dominant_class, landuse_prior }`,
  `soft_tree_cell_new(...)`, `soft_trees_per_ha_literal(c)` (literal 0V
  `tph·clamp(tree+0.6·shrub,0,1) + prior`, double-counts on veg-dominant
  cells), **`soft_trees_per_ha_gated(c)`** (recommended: veg-dominant
  tree/scrub keep full `trees_per_ha + prior`, others literal),
  `SOFT_BUILT_MIN_TPH = 2.0`, `trees_for_cell_gated(c, area_m2, cap)` (veg
  cells need tph ≥ 1.0, built cells gated tph ≥ 2.0, else 0; round/clamp cap).
  Real site grids (fixture `flora_v8_soft_sites.json`, generated by
  `scripts/gen_soft_sites_fixture.py` from the app fixtures): app scatter
  counts (spike 0V) **chicago_res 234 → 372** (kept veg 234/234 = 100 %,
  built_added 138), **golden 269 → 410** (kept 267, +143), **chicago 0 → 53**
  (+53), **chicago_ind 93 → 93** (+0); raw per-cell tree-unit totals
  (no spatial filter): chicago 864→965, chicago_res 7,092→7,355 (+263),
  chicago_ind 2,556→2,677 (+121), golden 3,636→3,810 (+174). Built-cell
  landuse classes (fixture): chicago core 9/mixed 3, chicago_res res 2/mixed 3,
  chicago_ind ind 6, golden mixed 6.
- **Fixtures/tests/docs:** `flora_v8_measured.json` (9 crown C probes,
  conifer base, 6 clump16 seeds, low wind, sward profile/totals, shrub tiers,
  4 dry tints, dry atlas stats/sha, texture total), `flora_v8_textures.tsv`,
  `atlas_shrub_dry.png`, `flora_v8_soft_sites.json` (1,600 cells + raw units +
  0V app counts); `flora_v7_measured.json` keeps frozen v0.7 numbers (only its
  `texture_memory_total` field tracks the current total). `--tiles-dir` now
  writes the **27-PNG** bake matrix (27 PNG, 16,194,662 PNG bytes,
  58,982,400 decoded bytes) + `manifest.tsv` + `NOTES.md`. **67 tests** pass on
  a fresh workspace copy (`blood check .` + `BLOOD_NO_VERDICT_CACHE=1 blood
  test . --release`).
- **v0.9.0 fixtures/tests/docs:** `flora_v9_measured.json` (9 hero
  two-scale rows = 3 species × seeds 137/157/177, 3 mid crown C rows vs v8
  mid, sward blend ring/feather/all counts+tris, dry-cover counts/rock
  scatter/merged scatter/atlas, seasonal implemented flags + candidate
  table, hero atlas slots/sizes/sha, texture total), `flora_v9_textures.tsv`,
  `atlas_leaf_hero.png` (795,816 B sha `df586bcb…`), `atlas_leaf_hero_orm.png`
  (369,819 B sha `43f3e041…`), `scripts/material_sources.json` (ambientCG
  LeafSet004+005 CC0 1.0 zips + baked shas); `flora_v8_measured.json` only
  updates `texture_memory_total` to 67,371,008 B (v0.8 numbers otherwise
  frozen). `--tiles-dir` now writes the **29-PNG** bake matrix (29 PNG,
  17,360,297 PNG bytes, 67,371,008 decoded bytes = 64.25 MiB) + `manifest.tsv`
  + `NOTES.md`. **78 tests** pass on a fresh workspace copy (`blood check .` +
  `BLOOD_NO_VERDICT_CACHE=1 blood test . --release`).
- **v1.0.0 fixtures/tests/docs:** `flora_v10_measured.json` (18 hero v10 rows =
  3 species × seeds 137/157/177 × full/light with bark/card/total tris and
  skeleton hash; `sward_horizon` clumps/tris/1/r heights/delta vs v9 feather;
  `band_tint` white/black/grey128 synthetic references); tests add 5 (hero
  v10 table + skeleton hash + prefix subset, silhouette gap band on the baked
  hero atlas, sward horizon counts/heights/determinism, band tint
  clamps/fixture ground tile, measured fixture) → **78 tests**.

## Contract

Everything lives in `namespace flora` (files `src/flora.blood`,
`src/textures.blood`, `src/cards.blood`, `src/growth.blood`,
`src/ground.blood`, `src/wind.blood`, `src/hero.blood`, plus the v0.7 modules
`src/leaf_orm.blood`, `src/blades.blood`, `src/species_mix.blood`). Output is
metres, +y up, local base at origin (ground y = 0). Recipe output is
byte-deterministic for `(species, seed, lod)`; fixtures pin the v0.9.0/v0.8.0
output and frozen v0.7.0/v0.6.0/v0.5.1/v0.4/v0.3 output. Textures are deterministic
PNG-encodable RGBA8.

### Constants

| Item | Value | Meaning |
| --- | --- | --- |
| `SPECIES_BROADLEAF` / `SPECIES_CONIFER` / `SPECIES_SHRUB` / `SPECIES_COLUMNAR` | 0..3 | Oak-like wide broadleaf, fir/spruce conifer, shrub, columnar. |
| `SPECIES_MAPLE` / `SPECIES_PINE` / `SPECIES_BARE` | 4 / 5 / 6 | Palmate maple dome, tall clear-trunk pine, bare/dead tree (no cards). |
| `SPECIES_COUNT` | 7 | Number of species presets. |
| `LOD_NEAR` / `LOD_MID` / `LOD_FAR` | 0 / 1 / 2 | Textured bark + full cards / simplified bark + fewer larger cards / 36–50-tri tint silhouette. |
| `SLOT_BARK_TRUNK` / `SLOT_BARK_BRANCH` | 0 / 1 | Far/bark tint slots (and legacy v0.3 slots). |
| `SLOT_FOLIAGE_DARK` / `SLOT_FOLIAGE_BASE` / `SLOT_FOLIAGE_LIGHT` | 2 / 5 / 7 | Foliage ramp (far silhouettes, legacy). |
| `SLOT_BARK_TRUNK_SUN` / `SLOT_BARK_CREVICE` | 8 / 9 | Sunlit trunk / crevice & knots (far, legacy). |
| `SLOT_COUNT` | 10 | Tint slots (≤ 10 draws per legacy batch). |
| `ATLAS_BROADLEAF` … `ATLAS_SHRUB` | 0..5 | Leaf atlas keys (`ATLAS_MAPLE`, `ATLAS_CONIFER`, `ATLAS_OVATE`, `ATLAS_PINE`, `ATLAS_SHRUB`). |
| `ATLAS_NONE` | 9 | Sentinel leaf-atlas key for bare trees. |
| `ATLAS_COUNT` | 9 | Number of leaf/ground atlases (0..8). |
| `ATLAS_ROCK` | 10 | Standalone 256² opaque rock surface texture (`leaf_atlas(ATLAS_ROCK)`; not mip-blended with grass). |
| `ATLAS_GRASS_BLADES` | 11 | Dense 512² grass-blade atlas for `grass_clump_mesh` (2×2 tiles, 4 bands, binary alpha, RGB-dilated). |
| `ATLAS_BLADE_GEO` | 12 | 512² single-blade atlas for `blade_clump_mesh` / `blade_clump_mesh16` (2×2 tiles, 4 bands, binary alpha, RGB-dilated). |
| `ATLAS_SHRUB_DRY` | 13 | v0.8 512² dry sage/rabbitbrush scrub atlas (2×2 tiles, derived from `ATLAS_SHRUB`, R ≥ G ≥ B, +1 MiB). |
| `ATLAS_LEAF_HERO` | 14 | v0.9 baked 1024² 4×4 hero leaf albedo atlas (scanned ambientCG LeafSet004+005, CC0 1.0, straight alpha, RGB dilated, +4 MiB). |
| `ATLAS_LEAF_HERO_ORM` | 15 | v0.9 baked 1024² 4×4 hero leaf ORM key (linear R AO / G roughness / B 0 / A transmission mask; companion of slot 14, +4 MiB). |
| `BARK_BROADLEAF` … `BARK_BARE` | 0..5 | Bark keys (`BARK_MAPLE`, `BARK_CONIFER`, `BARK_PINE`, `BARK_COLUMNAR`, `BARK_BARE`). |
| `BARK_COUNT` | 6 | Number of bark textures. |
| `ATLAS_TILE` | 256 | Tile edge in px for every leaf/ground atlas and the rock surface. |
| `BARK_W` / `BARK_H` | 256 / 512 | Bark texture size (periodic in both axes). |
| `BARK_V_M` | 1.45 | World metres per vertical bark repeat (prisms). |
| `CARD_SHADE_COUNT` | 4 | Card shade bands (0 darkest → 3 lightest). |
| `CARD_NORMAL_OUTWARD` | 0.72 | Blend weight of crown-outward direction in card vertex normals. |
| `ANCHOR_TOL_FRAC` | 0.45 | Stray-card tolerance as a fraction of `crown_r`. |
| `TAU` | 6.283185307179586 | Full turn (radians). |

### Deterministic RNG and seed helpers

`@derive(Copy) pub struct Rng { pub state: u64 }` — SplitMix64 stream state;
`mut` receivers advance the caller's binding.

- `rng_new(seed: u64) -> Rng`
- `rng_next(mut r: Rng) -> u64`
- `rng_unit(mut r: Rng) -> f64` — uniform `[0, 1)` from the top 53 bits.
- `rng_signed(mut r: Rng) -> f64` — uniform `[-1, 1)`.
- `hash_u(a: u64, b: u64, c: u64) -> u64` — SplitMix64 mixer of three u64s.
- `seed_mix(a: u64, b: u64) -> u64` — `hash_u(a, b, 0x243F6A8885A308D3)`.
- `hash_unit(a: u64, b: u64, c: u64) -> f64` — u64 hash mapped to `[0, 1)`.

### Wind specs (`src/wind.blood`)

`@derive(Copy) pub struct WindSpec { pub amp: f32, pub freq: f32, pub height: f32, pub dir: [f32; 2] }`
(gpu3d `Wind`-compatible). Constants: `WIND_DIR_DEFAULT = [1, 0]` (+X,
normalised), `WIND_AMP_MIN = 0.03`, `WIND_AMP_MAX = 0.10`, `WIND_FREQ_MIN = 0.80`,
`WIND_FREQ_MAX = 1.25` (rad/s).

- `flora_wind(species) -> WindSpec` — canonical per-species wind:
  broadleaf `{0.085, 1.00, H_canon, [1,0]}`, conifer `{0.040, 0.85, ...}`,
  shrub `{0.050, 1.25, ...}`, columnar `{0.040, 0.95, ...}`, maple
  `{0.090, 1.05, ...}`, pine `{0.050, 0.90, ...}`, bare `{0.030, 0.80, ...}`;
  `height` equals `tree_params(species, canonical_seed(species)).height`.
- `flora_wind_seed(species, seed) -> WindSpec` — same amp/freq/dir with
  `height = tree_params(species, seed).height`; use this for a specific tree so
  gpu3d's `bend = clamp(local.y / height, 0, 1)^2` reaches 1 at the apex.
  Unknown species → broadleaf.
- `grass_clump_wind() -> WindSpec` — `{0.085, 1.20, 0.50, [1,0]}`
  (`height = GRASS_CLUMP_HEIGHT_MAX`, the tallest clump).
- `blade_low_wind() -> BladeWind` / `blade_low_wind_spec() -> WindSpec` —
  v0.8 low sward clump wind: `{amp 0.085, freq 1.20, height 0.50}` with
  **`flutter_amp = 0`, `flutter_freq = 0`** (base sway only; no blade flutter
  on the dense low sward). `blade_wind()` keeps its `0.030 / 6.2` flutter.
- `wind_spec_valid(w) -> bool` — mirror of gpu3d `wind_valid`: finite, `amp >= 0`,
  `freq > 0`, `height > 0`, non-zero finite XZ dir.
- `wind_bend(height, local_y) -> f32` — `0` at/below base, quadratic ramp,
  `1` at/above `height`.
- Recipe: `o.wind = .Some(gpu3d.Wind.new(w.amp, w.freq, w.height, w.dir))` and
  `ctx.set_time(t)`; gpu3d sways geometry in all six vertex shaders (including
  shadow and AO depth) and reads the context time. **All v5/v6 tree meshes have
  their base at local y = 0** (root skirts dip ~0.13–0.22 m below for terrain
  seating; shrubs' card skirts dip ~0.18 m; pinned in `flora_v6_measured.json`
  `wind[].mesh_min_y/card_min_y`). Grass clumps have base exactly y = 0.

### Branch visibility probe

`@derive(Copy) pub struct BranchVisibility { species, seed, near_low_fill,
mid_low_fill, near_low_gap, mid_low_gap, near_coverage, mid_coverage,
near_limb_end_r, mid_limb_end_r, near_secondaries, mid_secondaries,
near_bark_tris, mid_bark_tris, near_low_card_frac, mid_low_card_frac,
near_window_card_frac, mid_window_card_frac }` — `branch_visibility(species,
seed)` compares near vs mid: `low_fill` from `crown_coverage` (front-view
silhouette coverage in the lower-crown window band y ∈ [0.355 H, 0.425 H]),
`*_card_frac` from card-centre heights (<0.46 H / inside the window band),
limb end radii, secondary counts and bark triangles. v0.6 branch constants:
`CROWN_BASE_RAISED_FRAC = 0.335`, `LOW_BARE_BASE_FRAC = 0.435`,
`LOW_SHELL_LIMIT_FRAC = 0.46`, `LOW_SHELL_THIN_K = 0.30`,
`LOW_WINDOW_BOT_FRAC = 0.355`, `LOW_WINDOW_TOP_FRAC = 0.425`,
`LOW_WINDOW_OPEN_K = 0.60`, `SCAFFOLD_LIMB_RADIUS_K = 1.40`,
`SCAFFOLD_BARK_TINT = [0.78, 0.76, 0.72]`, `CONIFER_TIER_STEP_K = 0.82`,
`CONIFER_CORE_OPEN_K = 0.60`.

### Textures: leaf atlases (`LeafAtlas`) and ground atlas

`leaf_atlas(kind)` → `LeafAtlas { kind, w, h, tiles_x, tiles_y, rgba }` for
kinds `ATLAS_BROADLEAF = 0`, `ATLAS_MAPLE = 1`, `ATLAS_CONIFER = 2`,
`ATLAS_OVATE = 3`, `ATLAS_PINE = 4`, `ATLAS_SHRUB = 5`,
`ATLAS_BROADLEAF_SPRING = 6`, `ATLAS_MAPLE_SPRING = 7`, `ATLAS_GROUND = 8`
(`ATLAS_COUNT = 9`, `ATLAS_NONE = 9` sentinel), the standalone rock
surface `ATLAS_ROCK = 10` (256², 1×1 tile, opaque), and the dense grass-blade
atlas `ATLAS_GRASS_BLADES = 11` (512², 2×2 tiles, 4 shade bands, ~300 thin
arching blades per tile, 58–59 % opaque, binary alpha, RGB-dilated; kept
separate from `ATLAS_GROUND` so clump blade mips never mix with tussock tiles),
`ATLAS_BLADE_GEO = 12` (512² single-blade geometry atlas), and the v0.8
**`ATLAS_SHRUB_DRY = 13`** (512² 2×2 dry sage/rabbitbrush shrub atlas derived
from `ATLAS_SHRUB` by a fixed recolor: every opaque pixel R ≥ G ≥ B, avg
(97,90,71), mean saturation 0.266; 1,048,576 B; `dry_shrub_atlas()`,
`dry_shrub_png()`, `dry_shrub_tint(kind, seed)` 4-kind palette with
saturation 0.180–0.327, `dry_shrub_tint_for(seed)`, `tint_saturation`).
v0.9 **`ATLAS_LEAF_HERO = 14`** + **`ATLAS_LEAF_HERO_ORM = 15`** are baked
offline (not procedurally synthesized) into `tests/fixtures/atlas_leaf_hero.png`
(795,816 B, sha256 `df586bcb…`) and `tests/fixtures/atlas_leaf_hero_orm.png`
(369,819 B, sha256 `43f3e041…`): both 1024² 4×4 tiles, layout identical to the
1024² leaf atlases (`tile = band + 4*variant`; `atlas_tile_rect`,
`atlas_tile_uv`, `atlas_band_variants` work), albedo straight-alpha with 6 px
RGB dilation, ORM linear **R = AO, G = roughness, B = 0, A = transmission
(same channel contract as `src/leaf_orm.blood` / gpu3d `leaf_transmission`)**.
`atlas_leaf_hero_info()`, `atlas_leaf_hero_albedo_sha256()`,
`atlas_leaf_hero_orm_sha256()` expose the metadata; sources/licence are pinned
in `scripts/material_sources.json` (ambientCG LeafSet004 + LeafSet005, CC0
1.0). `texture_memory_total()` = **67,371,008 B = 64.25 MiB**.
Dimensions: broadleaf,
maple, conifer, broadleaf_spring are 1024² with 4×4 tiles of
`ATLAS_TILE = 256`; ovate, pine, shrub, maple_spring, ground, grass_blades are
512² with 2×2 tiles.
`atlas_dims(kind)` returns `[w, h, tiles_x, tiles_y]`, `leaf_atlas_bytes(kind)`
the RGBA byte count (`17,825,792` total for the 9 atlases).

Per 256 px tile: leaves/needles are painted on a transparent background, the
outer 8 px stay fully transparent with `ATLAS_EDGE_PAD = 6` px inset for UV
safety, edge alpha is dithered, and `tile_dilate` (radius `ATLAS_DILATE_R = 2`)
copies opaque colour into adjacent transparent texels; remaining far
transparent texels receive the tile's mean opaque RGB (alpha stays 0) so
minified mips/A2C never blend black. Leaf tiles soft-clamp opaque luma into
`[ATLAS_LUMA_LO, ATLAS_LUMA_HI] × tile mean = [0.86, 1.12] × mean` (calm
brightness: no hot specks, no near-black pinholes). Each atlas has 4 shade
bands (`CARD_SHADE_COUNT = 4`, `ATLAS_BAND_FACTORS = [0.90, 0.95, 1.0, 1.10]`):
`atlas_tile_band(tile) = tile % 4`, `atlas_tile_for_band(kind, band, variant)`,
`atlas_band_variants(kind) = tiles / 4`. Tile UV helpers: `atlas_tile_rect`,
`atlas_tile_uv(kind, tile, s, t, rot, flip)`, `LeafAtlas.tile_count`,
`LeafAtlas.tile_rect`, `LeafAtlas.tile_uv`, `LeafAtlas.pixel(x, y)`.
`ATLAS_GROUND` is 2×2: **all four tiles are grass blade-spray sprites** (thin
arching blades from a narrow base, binary alpha via `tile_alpha_binarize`,
~40 % opaque, bands 0–3). The opaque rock surface is the standalone 256²
`ATLAS_ROCK` texture (`leaf_atlas(ATLAS_ROCK)`, `atlas_dims(ATLAS_ROCK) =
[256, 256, 1, 1]`) used by `rock_mesh`; keeping it out of the grass atlas
prevents mip levels from blending rock texels into distant grass cards. PNG
export: `leaf_atlas_png(kind)`.

### Textures: bark albedo + normal maps (`BarkTex` / `BarkNormal` / `BarkSet`)

`BARK_W = 512`, `BARK_H = 1024`, `BARK_V_M = 1.45` m per vertical V tile.
`bark_texture(kind)` → `BarkTex { kind, w, h, rgba }`; `bark_normal(kind)` →
`BarkNormal { kind, w, h, rgba }` (linear RGB = n*0.5+0.5, +X = +u, +Y = +v,
+Z out); `bark_set(kind)` → `BarkSet { kind, albedo, normal }`. Kinds:
`BARK_BROADLEAF = 0`, `BARK_MAPLE = 1`, `BARK_CONIFER = 2`, `BARK_PINE = 3`,
`BARK_COLUMNAR = 4`, `BARK_BARE = 5`, `BARK_COUNT = 6`. `bark_bytes()` /
`bark_normal_bytes()` = 2,097,152 each; all six albedo + six normal maps are
tileable in both axes (seam probes in tests); `BARK_NORMAL_K = 8.0` scales the
relief gradient; albedo is modulated by the relief height so normal-map
lighting reads coherently. PNG export: `bark_png(kind)`, `bark_normal_png(kind)`.
`texture_memory_total()` = **48,496,640 B ≈ 46.25 MiB** (4×1024² + 5×512²
leaf/ground atlases, 512² grass-blade atlas = 1 MiB, standalone 256² rock =
0.25 MiB, 6 bark albedo + 6 bark normal maps = 24 MiB). All atlases stay
≤1024² (no 2048² maps).

### v0.9.0 hero trees, mid crown C, sward blend, dry cover and seasonal table

**API (all in `namespace flora`; `src/growth.blood`, `src/hero.blood`, `src/textures.blood`):**

- Hero trees (`src/growth.blood`): `HERO_CARD_TARGET_K = 3.6`,
  `HERO_SIZE_K = 0.30`, `HERO_TWIG_CAP = 760`, `HERO_MAX_TRIS = 25000`,
  `HERO_NEAR_BAND_M = 25.0`, `HERO_BIG_K = 2.2`, `HERO_BIG_EVERY = 4`.
  `build_tree_v9_hero_two_scale(species, seed, count_k, size_k, twig_cap,
  big_k, big_every) -> TreeParts` — two-scale twig cards (every `big_every`-th
  card ×`big_k`), raised fill-twig cap, tight anchor tolerance
  (`0.012·crown_r`), twig radius ×0.55; `build_tree_v9_hero(species, seed)` /
  `build_tree_v9_hero_cfg(species, seed, count_k, size_k, twig_cap)` — single-
  scale hero variants; `hero_structure(species, seed, count_k, size_k,
  twig_cap) -> TreeStructure`. Hero cards bind `ATLAS_LEAF_HERO` (slot 14).
- Mid LOD crown C: `build_crown_c_lod(species, seed, lod, count_k) -> CrownC` —
  crown-C recipe at any LOD; **use `count_k = 1.0` at `LOD_MID`** (tri-neutral
  vs v8 mid), `2.0` costs ~+1.5k tris.
- Sward blend (`src/hero.blood`): `sward_blend_clumps(seed, inner_m, outer_m,
  n, s_in, s_out, y_in, y_out) -> Vec<SwardClump>`, `sward_blend_mesh(...) ->
  ClumpMesh`, `sward_blend_tris(inner_m, outer_m, density)`,
  `sward_blend_clump_count(...)`, defaults `sward_blend_ring(seed)` (12–22 m,
  3.0/m², scale 0.88→0.52, squash 1.0→0.42), `sward_blend_feather_mesh(seed)`
  (22–26 m, 0.9/m², 0.52→0.34, 0.42→0.18), `sward_blend_ring_all(seed)`
  (both in one mesh); constants `SWARD_BLEND_*` / `SWARD_FEATHER_*`.
- Dry cover (`src/hero.blood`): `dry_tuft_mesh(seed) -> GrassTuftMesh`
  (3 crossed quads = 6 tris, 18 verts, base y = 0, 0.32–0.58 m,
  `ATLAS_SHRUB_DRY`), `dry_tufts_mesh(seed, positions) -> GrassTuftMesh`
  (merged scatter, 6 tris per position), `dry_scatter_count(area_m2,
  scrub_frac) -> u64` (`scrub_frac >= 0.15` → 0.030/m² else 0.015/m²;
  80 m disc → **301** dry / **603** scrub), `dry_tuft_scatter_for_cell(
  shrub_frac, dry_biome, dist_m, cap)` (0 on non-dry when no scrub),
  `dry_tuft_positions_clustered(seed, dist_m, clusters)`,
  `dry_tuft_positions(seed, dist_m, n)`, `DRY_BIOME_DENSITY = 0.015`,
  `DRY_SCRUB_DENSITY = 0.030`, `dry_rock_scatter_count(area_m2)` (0.0009/m²
  → **18** within 80 m), `dry_rock_positions(seed, dist_m, n)`,
  `DRY_ROCK_DENSITY = 0.0009`; draw rocks with `rock_mesh(seed)` (110 tris,
  `ATLAS_ROCK`).
- Seasonal (`src/hero.blood`, data only): `SEASON_SUMMER/AUTUMN/LATE = 0/1/2`,
  `seasonal_tint_implemented(season)` (true only summer), `seasonal_tint(
  species, season)` (always identity — shipped path unchanged),
  `seasonal_tint_table(species, season)` (0V candidate multipliers as data),
  `seasonal_ground_tint` / `seasonal_bark_tint` (identity) and
  `seasonal_*_tint_table` candidates.

**Tri table (measured, fixture `flora_v9_measured.json`):**

| Item | Tris | Notes |
| --- | --- | --- |
| Hero two-scale, broadleaf seeds 137/157/177 | 22,492 / 22,542 / 22,644 | bark 5,212–5,364 + cards 17,280 (≤ 25k) |
| Hero two-scale, maple seeds 137/157/177 | 22,737 / 22,884 / 22,718 | bark 5,438–5,604 + cards 17,280 |
| Hero two-scale, conifer seeds 137/157/177 | 22,304 / 22,176 / 22,298 | bark 5,616–5,744 + cards 16,560 |
| Hero near band (≤ 25 m, ~4 trees) | +≈51.6k / site | 25–38 m stays crown C; never extend hero to 38 m (over +150k gate) |
| Mid crown C `count_k 1.0` vs v8 mid | 2,437/2,453/2,445 vs 2,439/2,453/2,445 | Δ −2/0/0 (gate ±50); `count_k 2.0` +1.5k |
| Sward blend ring 12–22 m | 3,204 clumps / 51,264 tris | analytic `sward_blend_tris` 51,270 |
| Feather 22–26 m | 542 clumps / 8,672 tris | analytic 8,685 |
| Combined `sward_blend_ring_all` | 3,746 clumps / 59,936 tris | one mesh, base y = 0 |
| Dry tuft single / 301 dry / 603 scrub | 6 / 1,806 / 3,618 tris | merged mesh = 6 tris per position |
| Dry rocks (80 m) | 18 × 110 = 1,980 tris | `rock_mesh` |
| Site estimate res / golden | +94.5k / +102.4k | ≤ +150k gate (spike 0V) |

**Atlas slots + ORM channel contract (gpu3d draw path):**

| Slot | Kind | Size | PNG | Content |
| --- | --- | --- | --- | --- |
| 14 | `ATLAS_LEAF_HERO` | 1024² 4×4 (256 px tiles) | `atlas_leaf_hero.png` 795,816 B sha `df586bcb…` | scanned ambientCG LeafSet004+005 (CC0 1.0) leaf sprig atlas; straight alpha, RGB dilated 6 px, tile = band + 4·variant |
| 15 | `ATLAS_LEAF_HERO_ORM` | 1024² 4×4 (256 px tiles) | `atlas_leaf_hero_orm.png` 369,819 B sha `43f3e041…` | linear **R = AO** (LeafSet AO, clamped ≥ 0.55; fallback 1 − 0.28·edge), **G = roughness** (LeafSet Roughness), **B = 0** (dielectric), **A = transmission mask** `0.22 + 0.55·opacity` ∈ [0.22, 0.77] |

Hero card draws: upload the two PNGs (decoded via `imaging`) — albedo sRGB
clamp + mips, ORM linear clamp + mips (the same bind as the species leaf ORM
path, `leaf_orm_atlas` contract: `MeshOpts.leaf_transmission` samples ORM
alpha). The ORM is **not** a cutout alpha (`alpha_test` uses the albedo);
sources + sha256 + licence are pinned in `scripts/material_sources.json` and
the committed bytes live in `tests/fixtures/` (also copied by `--tiles-dir`).
Because the atlas is a scanned bake, `leaf_atlas(ATLAS_LEAF_HERO)` does not
synthesize pixels; use the committed PNG/asset. Narrow 1024² atlas layout
helpers (`atlas_tile_rect`, `atlas_tile_uv`, `atlas_band_variants`,
`leaf_atlas_bytes`) work for slot 14.

**Seasonal tint table (data only; all multipliers linear on leaf albedo):**

| Species | Autumn (unimplemented) | Late (unimplemented) |
| --- | --- | --- |
| broadleaf | [2.10, 1.45, 0.52] | [1.95, 1.10, 0.38] |
| maple | [2.30, 1.25, 0.42] | [2.05, 0.95, 0.32] |
| conifer | [0.96, 0.98, 0.94] | [0.90, 0.93, 0.90] |
| pine | [0.98, 0.98, 0.90] | [0.93, 0.93, 0.86] |
| columnar | [1.02, 0.90, 0.58] | [0.96, 0.82, 0.52] |
| shrub | [1.20, 1.00, 0.55] | [1.14, 0.90, 0.48] |

Summer is identity; autumn/late are marked unimplemented (spike 0V NO-GO:
2/5 vision — a green scanned atlas multiplies to olive/chartreuse, not golden
rust; needs baked autumn atlas variants or a blend-to-colour material term).
`seasonal_tint` returns identity for every season so consumers cannot
accidentally ship the unimplemented path.

### v1.0.0 hero v10, sward horizon and band tint

**API (all in `namespace flora`; `src/growth.blood`, `src/hero.blood`):**

- Hero v10 (`src/growth.blood`):
  - `HeroLevel { Full, Light }` (`hero_level_code(level) -> u64` 0/1).
  - `build_tree_v10_hero(species, seed, level) -> TreeParts` — the shipped
    recipe. `Full` = 1,500 fill-twig cap, per-species card size
    `hero10_size_k` (broadleaf 0.30, maple 0.26, conifer 0.38), card target
    `hero10_count_k` (broadleaf/maple k=5, conifer k=6; × near card target
    4,800), two-scale mix (`HERO10_BIG_K = 1.6`, every `HERO10_BIG_EVERY = 4`th
    card). `Light` = same skeleton, lower target (broadleaf/maple k=4, conifer
    k=5); its card mesh is an exact **prefix subset** of `Full`'s per band.
  - `build_tree_v10_hero_cfg(species, seed, count_k, size_k, twig_cap, big_k,
    big_every) -> TreeParts` — tuning entry for sweeps.
  - `hero_v10_structure(species, seed, level) -> TreeStructure` and
    `hero10_structure(species, seed, count_k, size_k, twig_cap, big_k,
    big_every) -> TreeStructure` — tri/twig/card report.
  - `tree_skeleton_hash(parts) -> u64` — FNV-1a over the bark position floats;
    identical for `Full` and `Light` (shared-skeleton invariant; broadleaf 137 =
    `7701540656472736065`).
  - `hero10_size_k(species)`, `hero10_count_k(species, level)`,
    `hero_detail_for(dist_m) -> HeroLevel` (≤ 12 m Full, else Light; NaN →
    Light). Constants `HERO10_TWIG_CAP = 1500`, `HERO10_SIZE_K = 0.30`,
    `HERO10_BIG_K = 1.6`, `HERO10_BIG_EVERY = 4`, `HERO10_COUNT_K_FULL = 5.0`,
    `HERO10_COUNT_K_LIGHT = 4.0`, `HERO10_CONIFER_FULL_K = 6.0`,
    `HERO10_CONIFER_LIGHT_K = 5.0`, `HERO10_MAX_TRIS = 40000`,
    `HERO10_FULL_BAND_M = 12.0`, `HERO10_LIGHT_BAND_M = 25.0`.
  - `crown_gap_probe_cards(species, seed, cards, atlas: LeafAtlas, bark_tris)
    -> CrownGapProbe` — 3-view silhouette gap for a card mesh against a decoded
    hero atlas (`png.decode` of `tests/fixtures/atlas_leaf_hero.png`).
- Sward horizon (`src/hero.blood`):
  - `sward_feather_band_mesh(seed) -> ClumpMesh` (alias `sward_horizon_mesh`) —
    22–40 m annulus at `SWARD_HORIZON_DENSITY = 0.3` clumps/m², golden-angle
    scatter with the `1/r` vertical squash `sward_horizon_height_k(r) =
    clamp(0.42 · 22 / r, 0.16, 0.42)` (0.42 at 22 m → 0.231 at 40 m), scale
    0.52 → 0.30, 16-tri low clumps on `ATLAS_BLADE_GEO` 2×2 tiles, base y = 0.
  - `sward_horizon_clumps(seed) -> Vec<SwardClump>` (1,051 entries),
    `sward_horizon_clump_count() -> 1051`, `sward_horizon_tris() -> 16816`,
    constants `SWARD_HORIZON_INNER_M = 22.0`, `SWARD_HORIZON_OUTER_M = 40.0`,
    `SWARD_HORIZON_DENSITY = 0.3`, `SWARD_HORIZON_SCALE_IN/OUT = 0.52/0.30`,
    `SWARD_HORIZON_HEIGHT_K_IN/MIN = 0.42/0.16`.
  - `sward_band_colour(ground_rgba, w, h) -> [f32; 3]` — mean linear albedo of
    the lawn tile ÷ mean linear albedo of the blade atlas's opaque texels
    (a > 128), × `SWARD_BAND_LIGHT_GAIN = 1.12`, clamped [0.30, 1.60] per
    channel; bad/empty input → `[1, 1, 1]`. Draw the band with
    `MeshOpts.tint = sward_band_colour(tile…)` and `cast_shadow = false`.

**Tri table (measured, fixture `flora_v10_measured.json`; seeds 137/157/177):**

| Species | v9 hero | v10 Full (bark + cards) | v10 Light | Full gap | Light gap |
| --- | --- | --- | --- | --- | --- |
| broadleaf 0 | 22,492–22,644 | **33,652 / 33,702 / 33,804** (9,652–9,804 + 24,000) | 28,852 / 28,902 / 29,004 | 23.8 % | 28.6 % |
| maple 4 | 22,718–22,884 | **33,897 / 34,044 / 33,878** (9,897–10,044 + 24,000) | 29,097 / 29,244 / 29,078 | 23.1 % | 27.7 % |
| conifer 1 | 22,176–22,304 | **37,784 / 37,656 / 37,778** (10,056–10,184 + 27,600) | 33,184 / 33,056 / 33,178 | 26.0 % | 28.4 % |

Gap = `crown_gap_probe_cards` envelope sky gap on the baked hero atlas, gate
15–30 % full and light; bark hash identical full vs light (broadleaf 137
`7701540656472736065`); light band positions/normals/UVs/indices are an exact
prefix of full (`max_diff 0`). Spike 0V2 pop: whole-frame mean |Δ| **1.09 DN**
at 12 m (2.34 % px) and **0.21 DN** at 25 m (0.58 % px) — see KI-54/55 below.

**App wiring (hysteresis note):** `veg_grid` builds one canonical `Full` mesh
(≤ 12 m) and one `Light` mesh (12–25 m) per hero species; because the bark
mesh is identical (`tree_skeleton_hash`), upload the bark once and swap only
the card batches. The 12 m switch is a **density step by construction** (light
only drops cards; no branch/card moves), so apply **hysteresis in the app:
swap to Light at 14 m out, back to Full at 11 m in** to remove boundary
flicker. Beyond 25 m the app keeps crown C (`build_crown_c_lod`). For the sward
band: draw `sward_feather_band_mesh` with `MeshOpts.tint =
sward_band_colour(terrain_lawn_tile…)`, `cast_shadow = false`; keep
`sward_blend_ring` (12–22 m, 3.0/m²) and `sward_density_at` unchanged. Site
tris estimate: 2 Full + 2 Light broadleaf + band ≈ **+43.2k ≤ +150k** gate.
Spike 0V2 measured 1,051 clumps / 16,816 tris (v0.9 feather 542 / 8,672 →
**+8,144**), band footprint 255–268 px = 0.026 % of frame, band/inner luma-std
ratio 0.60–0.79, tint on the spike 0V lawn tile **[0.764, 0.791, 0.554]**.

### v1.1.0 hero v11, sward band and ground detail

**API (all in `namespace flora`; `src/growth.blood`, `src/cards.blood`,
`src/hero.blood`, `src/blades.blood`, `src/textures.blood`):**

- Hero v11 (`src/growth.blood`, `src/cards.blood`):
  - `build_tree_v11_hero(species, seed, level: HeroLevel) -> TreeParts` —
    `.Full` ≤ `HERO_V11_FULL_MAX_TRIS` (40,000), `.Light` ≤
    `HERO_V11_LIGHT_MAX_TRIS` (32,000). Full = 29,000 card tris (14,500 bent
    cards) + bark; Light = 22,600 card tris (11,300) + the *same* bark.
  - `build_tree_v11_hero_cfg(species, seed, count_k, size_k, twig_count,
    bend_k, bend_style, inward_k, crown_q) -> TreeParts` — tuning entry.
  - `hero_v11_structure(...)` / `hero11_structure(...) -> TreeStructure`,
    `hero11_inward_ratio(species, seed, level) -> f64`,
    `card_mesh_inward_ratio(cards, crown_c) -> f64` (share of card vertices
    whose normal points at the crown centre; shipped builds 0.75–0.82).
  - `hero11_size_k(species)` (0.34 / 0.346 / 0.42), `hero11_count_k(species,
    level)`, `hero11_crown_k(species, p)` / `hero11_crown_k_q(species, p, q)` /
    `hero11_crown_ref_area` / `hero11_crown_ref_range` / `card_size_mean` /
    `crown_env_area` — crown-size normalization (q = `HERO11_CROWN_Q` 0.40).
  - Bent card emitters `CARD_BEND_FOLD` (2 tris, folded along the quad
    diagonal) and `CARD_BEND_CREASE` (4 tris, vertical mid crease),
    `CARD_NORMAL_INWARD` 0.45, `HERO11_TWIG_COUNT` 1,300, `HERO11_BEND_K` 0.18.
  - `crown_twig_prepass(...)` (private) grows the twigs **before** any card so
    `tree_skeleton_hash(Full) == tree_skeleton_hash(Light)` and the Light card
    mesh is an exact prefix (`max_diff 0`).
  - `build_tree_v10_hero` / `build_tree_v9_hero*` / `hero10_*` are frozen
    (v1.0 fixture pins unchanged).
- Sward band (`src/hero.blood`, `src/blades.blood`):
  - `sward_band_mesh(seed) -> ClumpMesh` — 12–20 m at 1.6 clumps/m² + 20–30 m
    at 0.8/m² of `blade_clump_mesh8` **8-tri four-blade** clumps (scale 0.86 →
    0.66 → 0.48, squash 0.92 → 0.62 → 0.34), `ATLAS_BLADE_GEO` 2×2 tiles, base
    y = 0. 2,542 clumps / 20,336 tris (pin `SWARD_BAND_MAX_TRIS` 25,000).
  - `sward_band_clumps(seed)`, `sward_band_clump_count() -> 2542`,
    `sward_band_tris() -> 20347` (analytic ring estimate; the mesh is 20,336),
    `sward_horizon_tris_for(inner_m, outer_m, density, tris_per_clump) -> u64`.
  - `sward_band_colour_v11(ground_rgba, w, h) -> [f32; 3]` — v1.0 albedo match
    re-trimmed to `SWARD_BAND_LIGHT_GAIN_V11` 1.06 and mixed 22 %
    (`SWARD_BAND_DRY_MIX`) toward the dry straw tint (`SWARD_BAND_DRY_R/G/B`),
    clamped [0.30, 1.60].
  - Constants `SWARD_BAND_INNER_M/MID_M/OUTER_M` 12/20/30,
    `SWARD_BAND_DENSITY_IN/OUT` 1.6/0.8, `SWARD_BAND_TRIS_PER_CLUMP` 8,
    `SWARD_BAND_MAX_TRIS` 25,000, scale/height ramps.
  - The v1.0 radial profile (12/7/1.5 per m², 22 m), `sward_blend_ring`,
    `sward_blend_feather_mesh` and `sward_feather_band_mesh` are frozen.
- Ground detail (`src/textures.blood`):
  - `ATLAS_GROUND_DETAIL_ALBEDO = 16`, `ATLAS_GROUND_DETAIL_NORMAL = 17`,
    `GROUND_DETAIL_W/H = 512`.
  - `atlas_ground_detail_albedo() -> LeafAtlas` (opaque, tileable, lawn/soil
    with ±18 % luminance variation and dry straw patches; mean luma 0.478, dry
    share 8.4 %), `atlas_ground_detail_normal() -> LeafAtlas` (tangent-space
    normal from the same height field, mean nz 0.86), `ground_detail_albedo_png`,
    `ground_detail_normal_png`, `ground_detail_memory_bytes()` (2,097,152).
  - `texture_memory_total()` stays the frozen v1.0 palette (67,371,008);
    `texture_memory_total_v11()` = that + 2 MiB.

**Tri table (measured, `tests/fixtures/flora_v11_measured.json`; seeds
137/157/177):**

| Species | v11 Full (bark + cards) | v11 Light | Full gap | Light gap | inward |
| --- | --- | --- | --- | --- | --- |
| broadleaf 0 | 37,320 / 37,406 / 37,490 | 30,920 / 31,006 / 31,090 | 18.3–22.6 % | 22.8–27.3 % | 0.77–0.78 |
| maple 4 | 37,523 / 37,748 / 37,450 | 31,123 / 31,348 / 31,050 | 15.1–24.6 % | 18.4–29.6 % | 0.75–0.77 |
| conifer 1 | 37,648 / 37,496 / 37,402 | 31,248 / 31,096 / 31,002 | 18.1–21.6 % | 21.5–25.0 % | 0.82–0.82 |
| columnar 3 / pine 2 / shrub 5 | 37.2–37.6k | 30.3–31.2k | — | — | 0.77–0.80 |

Gap = `crown_gap_probe_cards` envelope sky gap on the baked hero atlas; every
one of the nine species×seed combos sits in 15–30 % for **both** levels (v1.0
held 24 % only at seed 137 — seeds 157/177 read 43 % / 37 %, out of band).
Full/light bark is identical (`tree_skeleton_hash` equality per pair) and the
light card mesh is an exact prefix subset (`max_diff 0`). Bent cards carry
2 tris each (folded quad, 4 verts); the crease style is 4 tris / 6 verts.

**App wiring.** Draw `sward_band_mesh` with `MeshOpts.tint =
sward_band_colour_v11(terrain_lawn_tile, w, h)` and `cast_shadow = false`;
upload the ground detail pair with mips (`albedo srgb = true`, `normal srgb =
false`) and sample the normal as the ground detail normal slot. Hero swaps keep
the v1.0 hysteresis (14 m out / 11 m in) — the level change is still a card
count step on one shared skeleton.

### gpu3d v0.13.x material v3 recipe (named consumer)

1. Upload atlases and bark maps once with mip options:
   `ctx.texture_mip(a.rgba, a.w, a.h, true, false)` for leaf/ground atlases
   and `leaf_atlas(ATLAS_GRASS_BLADES)` (RGBA8 **sRGB**, clamp),
   `ctx.texture_mip(b.albedo.rgba, b.w, b.h, true, true)` for bark albedo
   (sRGB, wrap) and `ctx.texture_mip(n.rgba, n.w, n.h, false, true)` for bark
   normal maps (**linear**, wrap). Anisotropic mips
   (`TextureOpts`, e.g. `MipMode.linear` via `texture_opts`) keep cutout edges
   crisp at oblique angles. `ATLAS_ROCK` (opaque 256²) uses the same sRGB path.
2. Bark material (opaque lit mesh):
   ```blood
   let m = flora.flora_material(sp)             // translucency 0 for bark draws
   let o = gpu3d.MeshOpts.default()
   o.albedo = .Some(bark_albedo_tex)            // sRGB
   o.normal_texture = .Some(bark_normal_tex)    // linear
   o.normal_strength = 1.0                      // m.normal_strength
   o.roughness = 0.90–0.94
   o.specular = 0.04–0.06
   o.env_reflect = 0.01–0.02
   o.translucency = 0.0
   o.backlight_floor = 0.0                      // bark never gets the foliage floor
   o.wind = .Some(gpu3d.Wind.new(w.amp, w.freq, w.height, w.dir)) // flora_wind_seed(sp, seed)
   o.cull_back = true
   ```
   For lower scaffold limbs a renderer may tint with `flora.SCAFFOLD_BARK_TINT`.
3. Foliage cutout material (cards):
   ```blood
   let w = flora.flora_wind_seed(sp, seed)      // height == this tree's mesh height
   o.albedo = .Some(leaf_atlas_tex)             // sRGB RGBA
   o.alpha_test = true
   o.alpha_cutoff = 0.5                         // binary cutout
   o.alpha_to_coverage = true                   // 4× MSAA ordered A2C softens edges
   o.double_sided = true                        // back-face normal flip
   o.translucency = m.translucency              // 0.22 broadleaf/maple, 0.20 shrub/columnar, 0.12 conifer, 0.14 pine
   o.backlight_floor = m.backlight_floor        // 0.35 leafy / 0.30 conifer+pine / 0 bare (gpu3d v0.13)
   o.roughness = m.roughness
   o.specular = m.specular
   o.env_reflect = m.env_reflect
   o.tint = [1, 1, 1]                           // shade is baked into the atlas tiles
   o.wind = .Some(gpu3d.Wind.new(w.amp, w.freq, w.height, w.dir))
   ```
   Call `ctx.set_time(t)` once per frame; gpu3d validates wind and applies the
   same sway in shadow/AO depth passes so shadows stay attached.
   `flora_backlit` recipe: with the sun behind the canopy, transmitted light is
   `albedo * max(dot(-N_world, L_world), 0) * translucency * max(sun_vis, backlight_floor)`
   (v0.13 floor keeps a warm minimum transmission in shadowed leaves; the v0.5
   rule was shadow-gated `sun_vis` only), direct wrapped diffuse is
   `albedo * max((ndl + 0.5*t) / (1 + 0.5*t), 0) * sun * sun_vis`. `foliage_backlit`
   / `foliage_backlit_vis` and `backlit_peak` / `backlit_floor_peak` in flora
   implement and test this rule. The energy rule `backlit_peak(species,
   brightest_texel_albedo_linear)` with `BACKLIT_SUN = [1.00, 0.96, 0.86]` stays
   ≤ `BACKLIT_LIMIT_SRGB` (245/255) for every species; the added floor peak is
   strictly below the unshadowed peak (warm R > B). See `docs/known-issues.md`
   KI-16/KI-26 for shadow-map self-shadowing limits.
4. **gpu3d v0.13 extras (optional):** `orm_texture` expects a linear RGBA map
   (R AO ambient+hemi, G roughness multiply, B metalness add) — flora ships
   albedo/normal only, so an app supplies or bakes its own ORM and binds it via
   `o.orm_texture = .Some(orm_tex)`; `detail_texture` + `detail_scale` +
   `detail_world_uv` add a luma/normal detail overlay (slot 9) e.g. a ground
   detail tile; `aerial` adds inexpensive aerial perspective for forest depth;
   env reflections use `GpuContext.set_env` or the six-face `EnvAtlas` /
   `EnvFaceSet` API (`capture_env_faces` / `set_env_faces`); `Ao.full_res =
   true` (radius ~0.5, bias 0.01–0.02, strength ~0.35) adds contact shadows
   for trunks/grass at ~0.8 ms GPU.
5. Draw bark meshes first, then cards; shadows: same opts + `cast_shadow =
   true` into `ShadowMap.draw_mesh`, `receive_shadow = true` on receivers.
6. **Instancing** (gpu3d v0.13 `InstanceBatch` +
   `draw_mesh_instanced`): feed 20-float records straight to
   `ctx.instance_batch(records)`; every record is column-major Mat4 + linear
   tint RGB + `uv_flip`. Two paths:
   - canonical meshes: `export_instance_records(ti, species, lod)` with
     `canonical_tree(species, lod).bark` + `.cards` (≤ 21 groups);
   - cluster draw path: `export_card_records(ti, atlas)` × `card_sprite_mesh(atlas)`
     (2-tri canonical leaf-card sprite), `export_trunk_records(ti, bark_kind)` ×
     `trunk_mesh()` (24-tri 10 m prism, bark albedo + normal), and
     `export_instance_records(ti, SPECIES_BARE, lod)` ×
     `canonical_tree(SPECIES_BARE, lod).bark` for bare skeletons — 14 draws for
     a 120-tree mixed 3-LOD list (6 atlases + 5 trunk bark kinds + 3 bare LODs).
     Card sprites and trunk prisms are shared meshes: their local height is not
     the per-instance tree height, so apply `MeshOpts.wind` on direct canonical
     meshes (or set a representative sprite/prism height) — see KI-26.
7. `TreeParts.slots` is empty in v5; far LOD now draws bark trunk + big cluster
   cards (`TreeParts.bark` / `.cards`), so no tint-only slots. Legacy v0.3
   slot geometry remains via `build_tree_legacy`.
8. `TreeDrawSpec` / `textures_for(species)` names the leaf atlas and bark kind
   (with normal map) a renderer needs; `card_shades == 0` means bark only.
   Ground-cover draws: `grass_clump_mesh` / `grass_clump_mesh_kind` with
   `leaf_atlas(ATLAS_GRASS_BLADES)`, cutout + `double_sided`, `wind =
   grass_clump_wind()`, `backlight_floor = flora_material(SHRUB).backlight_floor`;
   `litter_mesh` with `ATLAS_BROADLEAF`, cutout + double-sided, cast_shadow
   false.

### TreeDrawSpec / cards

- `@derive(Copy, Eq) pub struct TreeDrawSpec { pub leaf_atlas: u64, pub bark:
  u64, pub card_shades: u64 }`
- `textures_for(species: u64) -> TreeDrawSpec`:

| Species | `leaf_atlas` | `bark` | `card_shades` |
| --- | --- | --- | --- |
| broadleaf (0) | `ATLAS_BROADLEAF` | `BARK_BROADLEAF` | 4 |
| conifer (1) | `ATLAS_CONIFER` | `BARK_CONIFER` | 4 |
| shrub (2) | `ATLAS_SHRUB` | `BARK_BROADLEAF` | 4 |
| columnar (3) | `ATLAS_OVATE` | `BARK_COLUMNAR` | 4 |
| maple (4) | `ATLAS_MAPLE` | `BARK_MAPLE` | 4 |
| pine (5) | `ATLAS_PINE` | `BARK_PINE` | 4 |
| bare (6) | `ATLAS_NONE` | `BARK_BARE` | 0 |

  Unknown species → broadleaf. `tree_species_textured(sp)` (false only for
  bare), `tree_species_bark_only(sp)` (true only for bare).

- `card_shade_tint(band: u64) -> [f32; 3]` — linear RGB multipliers applied to
  the atlas albedo (±10 % around band 2): band 0 `[0.86, 0.88, 0.86]`, 1
  `[0.94, 0.95, 0.94]`, 2 `[1.0, 1.0, 0.99]`, 3 `[1.08, 1.08, 1.05]` (past 3
  clamps to 3).
- `card_shade_band(v: f64) -> u64` — 4 equal bands of `[0, 1]` (NaN → 0).
- `crown_center(species, p) -> geom.Vec3` — crown centre used by the normal
  rule and shade field.
- **Card normal rule:** each quad's geometric normal is oriented outward from
  the crown centre, then each vertex normal is
  `normalize(lerp(quad_normal, normalize(vertex - crown_center), CARD_NORMAL_OUTWARD))`
  (`CARD_NORMAL_OUTWARD = 0.72`). With gpu3d `double_sided = true`, back
  faces negate the interpolated normal (`[[front_facing]]`), so front and back
  faces both shade softly across the canopy; per-card shade bands add a
  4-step interior→rim gradient so cards in shade are not black.
- **Card geometry:** style 0 = two quads crossed around a random up-biased
  axis (0–50° tilt; shrubs up to 75°), style 1 = two quads in a V around a
  bough axis (conifer/pine boughs), style 2 = single quad. Every quad has
  its own 4 vertices, 2 tris, UVs into one random tile of the species atlas
  (random quarter-turn rotation + optional u-flip), 1 px tile inset.
- `pub struct CardMesh { pub atlas: u64, pub positions: Vec<f32>, pub normals:
  Vec<f32>, pub uvs: Vec<f32>, pub indices: Vec<u32>, pub shades: Vec<u8>,
  pub slot_tris: Vec<u64> }` — triangles grouped by shade band 0..3 in
  ascending order; `shades[t]` is the band of triangle `t`; `slot_tris[b]`
  the triangle count per band (contiguous ranges, length `CARD_SHADE_COUNT`).
  - `card_mesh_new(atlas)`, `card_mesh_tris(m)`, `card_mesh_verts(m)`,
    `card_mesh_band_tris(m, band)`, `card_mesh_bounds(m)`,
    `card_mesh_band(m, band) -> MeshBuf` (extracts one band with remapped
    indices), `CardMesh.append_xf_band(src, band, c, s, tx, ty, tz, scale)`,
    `card_mesh_from_bands(bands, atlas)`, `card_bands_new()`.

### Species presets and instance parameters (unchanged from v0.3.0)

`species_spec(species) -> SpeciesSpec` and `tree_params(species, seed) ->
TreeParams` are unchanged (19 splitmix64 units from `seed_mix(seed, species+1)`;
`health = 0.6 + 0.4 u16`, `branch_density = 0.55 + 0.45 u17`, `photo_drop =
u18`). See the tables below (same as v0.3.0):

| Parameter | broadleaf (0) | conifer (1) | shrub (2) | columnar (3) | maple (4) | pine (5) | bare (6) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| height (m) | `8 + u^1.35*10` | `10 + u^1.2*8` | variant laws 0.62–2.2 | `7 + u^1.2*8` | `7 + u^1.3*8` | `12 + u^1.15*10` | `6 + u^1.25*8` |
| trunk_h | `h*(0.30+0.12u)` | `0.97h` | 0 | `h*(0.24+0.09u)` | `h*(0.26+0.10u)` | `h*(0.52+0.20u)` | `h*(0.32+0.12u)` |
| trunk_r | `h*(0.020+0.008u)` | `h*(0.015+0.005u)` | 0 | `h*(0.016+0.005u)` | `h*(0.020+0.008u)` | `h*(0.015+0.005u)` | `h*(0.021+0.008u)` |
| crown_r | `h*(0.24+0.09u)` | `h*(0.17+0.06u)` | `h*(0.62+0.30u)` | `h*(0.10+0.04u)` | `h*(0.30+0.10u)` | `h*(0.20+0.07u)` | `h*(0.22+0.09u)` |
| crown_h | `h - trunk_h` | `h*(0.76+0.10(1-u2))` | `h` | `h - trunk_h` | `h - trunk_h` | `h - trunk_h` | `h - trunk_h` |
| lean max | 6.0° | 4.3° | 1.6° | 3.4° | 5.2° | 4.6° | 6.0° |
| variant | 0 round / 1 spreading | 0 fir / 1 drooping | 0 twiggy / 1 mound / 2 upright | 0 poplar / 1 cypress / 2 bushy | 0 round dome / 1 spreading | 0 irregular / 1 windswept | 0 snag / 1 broken |

Shrub height ranges: mound `0.62 + u^1.10*0.78`, twiggy `0.85 + u^1.15*0.95`,
upright `1.0 + u^1.15*1.20`. Pine clear trunk 52–72 % of height. Sapling
(trees only, `u14 < 0.16`): 56 % height, 18 % wider crown. All values are
pinned against `tests/fixtures/flora_reference.json` (independent Python
stdlib reference, 21 params cases, species presets, RNG/hash, tints).

### Mesh buffers and primitives

`pub struct MeshBuf { pub positions: Vec<f32>, pub normals: Vec<f32>, pub uvs:
Vec<f32>, pub indices: Vec<u32> }` — packed triangles. `mesh_new()`,
`mesh_tris(m)`, `mesh_verts(m)`, `mesh_bounds(m)`, `Bounds` /
`Bounds.empty()` / `Bounds.union(a, b)`.

Builder methods kept from v0.3.0 (all deterministic, outward flat normals):
`MeshBuf.vertex(x,y,z,nx,ny,nz,u,v) -> u32`, `flat_tri`, `oriented_tri`,
`quad`, `append_xf(src, c, s, tx, ty, tz, scale)`, `prism`, `trunk_prism`,
`blob`, `bough`, `frond`, `bough_spray`, `lod_tree3`, `lod_mound2`, `leaf`,
`needle_fan`, `root_skirt`, `collar` — used by the legacy v0.3 recipes and
the far silhouette.

New v0.4.0 bark primitives (UVs: u around × `u_rep` tiles, v in
`BARK_V_M` metres per repeat):

| Method | Shape and tri cost |
| --- | --- |
| `MeshBuf.bark_prism(a, b, r0, r1, sides, flare, rng, jitter, u_rep)` | tapered bark prism with UVs; `2 * sides` tris (4 * sides with flare) |
| `MeshBuf.bark_trunk(base, top, r_base, r_top, sides, flare, roots, rng, jitter)` | 5-ring bark trunk, 2 tiles around, v = world y / `BARK_V_M`; `8 * sides` tris |
| `MeshBuf.bark_root_skirt(cx, cz, r_up, sides, n_roots, phase, dip, rng)` | bark root-collar ring dipping `dip` below y = 0; `3 * sides` tris |
| `MeshBuf.bark_collar(at, dir, r, sides, rng)` | bark fork collar; `2 * sides` tris |

### Near/mid/far recipes (v5 growth model)

`build_tree(species, seed, lod)` returns `TreeParts { params, bark, cards,
slots }` where `slots` is empty for v5 (far trees carry `bark` + `cards`).
`build_tree_v5` is the explicit entry; `build_v5_meshes(species, seed, lod)`
returns `(MeshBuf, CardMesh)` without `TreeParts`. **v0.8 default:** near
broadleaf/maple use crown C (`build_crown_c` / `crown_c_merged`, interior split
with `CROWN_INTERIOR_TINT = 0.55`; `build_tree_v8` = default `build_tree`),
near conifer keeps the closed shell with the `crown_center_v8` base fix, and
the v0.7 recipe is frozen as `build_tree_v7`.

- **Near (`LOD_NEAR`)**: full growth-model skeleton (limbs, secondaries, whorl
  boughs, twigs, root flare/buttress roots; bark ~1,600–2,540 tris for trees)
  plus dense 3D leaf-cluster card volumes (each cluster = 2–3 cards, card
  sizes `card_size_range(species, params, LOD_NEAR)`: broadleaf/maple
  0.90–2.20 m, pine 0.70–1.60 m, conifer 0.75–1.70 m, columnar 0.55–1.50 m,
  shrub 0.45–1.25 m; varying roll/pitch around the branch outward direction,
  outward-biased normals, 4 shade bands). Total 5,000–9,000 tris for the six foliage
  species (4,000–5,000 shrub), bare = bark-only winter skeleton 700–2,000.
- **Mid (`LOD_MID`)**: same skeleton style with fewer, larger cards (×1.40
  size, fewer clusters, 120 twig-anchored fill volumes cap) — 1,500–3,000
  tris (shrub 1,500–2,000, bare 200–350).
- **Far (`LOD_FAR`)**: 16-tri bark trunk + billboard-ish cluster cards (2×
  card size, mostly outer-shell) — 150–400 tris (shrub 192, conifer 308,
  pine 316, broadleaf/maple/columnar 268), bare 88 tris bark skeleton.
- `tree_structure(species, seed, LOD_NEAR)` → `TreeStructure { species, seed,
  lod, limbs, secondaries, twigs, boughs, stems, clusters, cards, bark_tris,
  card_tris, trunk_r, limb_end_r, twig_end_r, height, crown_r }`.
  `card_size_range(species, p, lod)` and `card_tri_target(species, lod)`
  expose the density knobs.

Crown envelope helpers: `crown_env_radius(species, t)` (frozen legacy curve
used by v0.3/v0.4 builders), `crown_form(species, seed)` (deterministic crown
variant), `crown_env_width_k(species, form)`, `crown_env_radius_form(species,
form, t)` (v5 single-envelope crowns: round/oval `sin(pi t^p)^q`, conifer full
cone, pine flat-top superellipse, columnar beta flame, shrub mound),
`crown_base_y(p)`, `crown_env_point(species, p, t, az, r_frac)` (legacy),
`crown_taper_k(species, t)` (card-size taper toward conifer/columnar apices).

### TreeParts

`pub struct TreeParts { pub slots: Vec<MeshBuf>, pub bark: MeshBuf, pub cards:
CardMesh, pub species: u64, pub seed: u64, pub lod: u64, pub params:
TreeParams }` — `slots` has length `SLOT_COUNT` for legacy/v4 builds and is empty for v5
`build_tree`.

- `build_tree(species, seed, lod) -> TreeParts` — v5 growth-model build (same
  as `build_tree_v5`): near = full skeleton `bark` + dense cluster `cards`;
  mid = lighter skeleton + fewer/larger `cards`; far = 16-tri `bark` trunk +
  large cluster `cards`; `slots` is empty in v5. Unknown species → broadleaf;
  any LOD other than MID/FAR builds near.
- `build_tree_v4(species, seed, lod)` and `tree_anchor_stats_v4(species,
  seed)` — frozen v0.4 card recipes (far = tint slots) used by the frozen
  `flora_v4_measured.json` tests and `foliage_batch_add` (v4 batching stays
  available via `FoliageBatch`).
- `build_tree_legacy(species, seed, lod) -> TreeParts` — v0.3.0 opaque
  10-slot geometry (bark/cards empty), kept verbatim.
- `build_v5_meshes(species, seed, lod) -> (MeshBuf, CardMesh)` — v5 meshes
  without the `TreeParts` wrapper; `tree_structure(species, seed, lod)` reports
  skeleton counts/taper (near).
- `tree_parts_empty() -> TreeParts` — 10 empty slots, empty bark/cards,
  broadleaf seed-0 params.
- `tree_parts_tris(tp) -> u64` (slots + bark + cards),
  `tree_parts_verts(tp) -> u64`, `tree_parts_slot_tris(tp, slot) -> u64`,
  `tree_parts_bark_tris(tp) -> u64`, `tree_parts_card_tris(tp) -> u64`,
  `tree_parts_card_quads(tp) -> u64` (`card_tris / 2`),
  `tree_parts_bounds(tp) -> Bounds` (hull of non-empty slots/bark/cards;
  all empty → zero bounds).

### Anchor stats and crown coverage

`tree_anchor_stats(species, seed)` (= v5 recipe) and
`tree_anchor_stats_v5(species, seed)` (frozen) re-run the near recipe with
anchor tracking → `AnchorStats { clusters, branch_points, max_dist, stray }`;
a cluster is a stray if its nearest branch/twig anchor is further than 0.45 ×
`crown_r`. 24-seed fixture window: **stray == 0 for every species** and
`max_dist / crown_r` ≤ 0.44 across species (v0.6 pins v6 stats in
`flora_v6_measured.json`).

`crown_coverage(species, seed, lod)` → `CrownCoverage { species, seed, lod,
front, side, diag, min_view, mean_view, bbox_front, crown_px, hit_px,
notch_mean, notch_max, compactness, aspect, trunk_visible_front,
trunk_visible_side, low_fill }`: an orthographic software raster probe (64×88
grid, alpha cutoff `COVERAGE_ALPHA_CUTOFF = 128`, `COVERAGE_VIEWS = 3`
horizontal views at front +z, side +x, 45° diagonal) measuring what fraction of
the projected **form-aware** crown-envelope silhouette is covered by cutout
leaf cards, plus coherence metrics: `notch_mean` / `notch_max` (largest
interior empty horizontal gap between leaf hits per crown-body row — v6 rows
with crown `t ∈ [0.28, 0.86]` above the bare scaffold window, frozen v5 rows
`t ∈ [0.12, 0.86]` — ≥8 grid cells wide, divided by row silhouette width; mean
over rows and worst row), `compactness` (front silhouette pixels / silhouette
bbox area), `aspect` (front foliage hit bbox width / height),
`trunk_visible_front/side` (lowest foliage height within `1.6·trunk_r + 0.12 m`
of the trunk axis / tree height — the clear bole; 1.0 when the axis is
unblocked), and **`low_fill`** (front-view silhouette coverage in the lower
crown window band y ∈ [0.355 H, 0.425 H]; 0 for bare/pine with no silhouette
there). `crown_coverage_v5` keeps the frozen v0.5.1 probe. Fixture values for
seeds `101 + 57*species` (v0.6):

| Species | Near mean / min | Mid mean / min | Far mean / min | Near bbox | Notch mean / max | Compact | Aspect | Trunk front / side | Near low_fill | Mid low_fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| broadleaf | 0.958 / 0.956 | 0.976 / 0.975 | 0.930 / 0.922 | 0.955 | 0.000 / 0.000 | 0.754 | 1.285 | 0.345 / 0.357 | 0.825 | 0.988 |
| conifer | 0.949 / 0.942 | 0.834 / 0.827 | 0.652 / 0.592 | 0.900 | 0.009 / 0.125 | 0.577 | 0.509 | 0.123 / 0.123 | 0.978 | 0.891 |
| shrub | 0.910 / 0.900 | 0.857 / 0.855 | 0.746 / 0.735 | 0.880 | 0.004 / 0.030 | 0.789 | 1.466 | 0.064 / 0.041 | 0.980 | 0.992 |
| columnar | 0.912 / 0.904 | 0.884 / 0.877 | 0.692 / 0.673 | 0.876 | 0.006 / 0.067 | 0.794 | 0.452 | 0.345 / 0.345 | 0.982 | 0.959 |
| maple | 0.859 / 0.858 | 0.881 / 0.876 | 0.655 / 0.611 | 0.811 | 0.003 / 0.050 | 0.759 | 1.237 | 0.369 / 0.369 | 0.307 | 0.899 |
| pine | 0.990 / 0.990 | 0.970 / 0.967 | 0.825 / 0.799 | 0.934 | 0.003 / 0.030 | 0.894 | 1.398 | 0.603 / 0.614 | 0.000 | 0.000 |

Aggregate near mean 0.930, mid 0.900 (test gates: per-species near ≥ 0.80,
mid ≥ 0.75; broadleaf near ≥ 0.90; conifer ≥ 0.90; notch mean ≤ 0.10, notch
max ≤ 0.22 on fixture seeds (conifer sweep ≤ 0.26 for whorl separation);
broadleaf compactness ≥ 0.62 (sweep ≥ 0.62); trunk visible ≥ 0.28 H for
broadleaf/maple/columnar/pine in front and side views; aspect inside species
windows). Bare returns zeros. A 12-seed sweep test also gates near mean ≥ 0.82
(min-seed ≥ 0.78), mid mean ≥ 0.75 (min-seed ≥ 0.70), notch limits
(pine/maple/broadleaf ≤ 0.15, conifer/columnar ≤ 0.22, conifer sweep ≤ 0.26,
multi-stem shrub ≤ 0.40), compactness ≥ 0.50, trunk ≥ 0.28 H, and species
aspect windows (v0.6 broadleaf/maple crown bbox aspect ≤ 1.70). `branch_visibility`
probes the near/mid difference: broadleaf near low_fill 0.825 vs mid 0.988,
maple 0.307 vs 0.899; near window card-centre fraction 0.0004 (broadleaf) / 0
(maple) vs mid 0.030 / 0.135; near limb radius ×1.4 vs mid.

### Ground cover: grass clumps, litter, tufts and rocks

- `@derive(Copy) pub struct ClumpMesh { mesh: MeshBuf, seed: u64, atlas: u64,
  kind: u64, cards: u64, height: f64 }`; `clump_card_count(seed) =
  12 + hash%4`; `grass_clump_height(seed, kind)` (kind 0 meadow 0.32–0.48,
  1 dry/straw 0.34–0.48, 2 short turf 0.30–0.40; all within 0.30–0.50);
  `grass_clump_tris(seed) = 2 × cards` (24–30, inside 18–36);
  `grass_clump_mesh(seed)` (meadow) / `grass_clump_mesh_kind(seed, kind)` —
  12–15 crossed thin blade cards, 2 tris each, base y = 0, up-biased normals
  (`~0.98`), `ATLAS_GRASS_BLADES` tiles, golden-angle card placement, top
  sheared outward/biassed per card. Constants: `GRASS_CLUMP_CARDS_MIN/MAX =
  `12/15`, `GRASS_CLUMP_HEIGHT_MIN/MAX = 0.30/0.50`, `GRASS_CLUMP_TRIS_MIN/MAX =
  18/36`, `GRASS_CLUMP_VARIANTS = 3`, `GRASS_CLUMPS_MAX = 400`.
- **Low sward clump (v0.8):** `LOW_BLADE_COUNT = 8`, `LOW_CLUMP_TRIS_1SEG = 16`,
  `LOW_CLUMP_VERTS_1SEG = 32`, `LOW_CLUMP_TRIS_2SEG = 32`,
  `LOW_CLUMP_VERTS_2SEG = 48`; `blade_clump_mesh16(seed)` /
  `blade_clump_low_mesh(seed, segs)` — 8 ribbon blades from `ATLAS_BLADE_GEO`,
  one segment → **16 tris / 32 verts**, base y = 0, heights 0.341–0.428 m;
  `blade_clump_low_mesh_ex(seed, segs, ring_r, h_k)` for caller tuning (lawn
  tuft e.g. ring 0.18 m, h_k 0.65); `blade_clump16_tris/verts(seed)` return
  the pinned counts; `blade_low_wind()` / `blade_low_wind_spec()` = base sway
  only (no flutter). The 16-blade 112-tri `blade_clump_mesh` stays available.
- **Radial sward density helper (v0.8):** `SWARD_NEAR_RADIUS_M = 5`,
  `SWARD_MID_RADIUS_M = 12`, `SWARD_OUTER_RADIUS_M = 22`,
  `SWARD_NEAR_DENSITY = 12`, `SWARD_MID_DENSITY = 7`,
  `SWARD_OUTER_DENSITY = 1.5` clumps/m²; `sward_density_at(radius_m)` (≤5 m
  → 12, 5–12 m → 7, 12–22 m → 1.5, >22 m/negative → 0);
  `sward_radial_clumps(max_radius_m)` (22 m → 5,161.637 clumps) and
  `sward_radial_tris(max_radius_m, tris_per_clump)` (22 m × 16 = **82,586
  tris**; ×32 = 165,172; 2.3–2.5× the v0.7 clump budget — selved to 16-tri
  clumps). The app/terrain scatter implements the radial placement; flora
  exports the density/total helpers.
- `@derive(Copy) pub struct LitterMesh { mesh: MeshBuf, seed: u64, atlas: u64,
  tris: u64 }`; `litter_mesh(seed)` — 1–3 flat quads (2–6 tris, `litter_tris`),
  y 0.010–0.035 m, slight tilt, up-biased normals, random `ATLAS_BROADLEAF`
  tiles, double-sided cutout use (leaf-litter decals).
- `@derive(Copy) pub struct ClumpCover { records: Vec<f32>, count: u64,
  max_clumps: u64, tris_per_clump: u64 }`; `ground_cover_batch_clump(seed, x0,
  z0, width, depth, density, y0, slope_x, slope_z, scale_lo, scale_hi)` —
  jittered 1.15 m cells gated by `density × ground_density_at` mask, y from
  `y0 + slope_x*(x-x0) + slope_z*(z-z0)`, 20-float instance records
  (column-major translate·rotate_y·scale + linear tint + uv_flip), capped at
  400 clumps (32,000 B). `tris_per_clump = 24`. Seed-77 20×20 m at density 0.6
  → 117 clumps / 9,360 B; 100×100 at density 1 → 400 clumps / 32,000 B.
- Existing `grass_tuft_mesh(seed)` (6 tris), `rock_mesh(seed)` (110 tris,
  `ATLAS_ROCK`) and `ground_cover_batch(...)` stay unchanged.

### FoliageBatch (v4 batching)

`pub struct FoliageBatch { pub bark: Vec<MeshBuf> (len BARK_COUNT), pub cards:
Vec<CardMesh> (len ATLAS_COUNT * CARD_SHADE_COUNT, index atlas*4 + band),
pub slots: Vec<MeshBuf> (len SLOT_COUNT, far silhouettes), pub count, pub
near_count, pub mid_count, pub far_count, pub near_tris, pub mid_tris, pub
far_tris: u64 }`

- `foliage_batch_new() -> FoliageBatch`
- `foliage_batch_add(mut b, species, seed, lod, x, z, scale)` — builds the
  instance (seeded yaw `hash_unit(seed, 0x59A7, 1) * TAU`), merges bark into
  `bark[bark_key]`, each card band into `cards[atlas_key*4 + band]`, far
  silhouettes into `slots[slot]`; accumulates tri/count totals.
- `foliage_batch_tris(b)`, `foliage_batch_verts(b)`,
  `foliage_batch_draw_groups(b)` (non-empty bark + card + slot groups),
  `foliage_batch_bark_tris(b, kind)`,
  `foliage_batch_card_tris(b, atlas, band)`,
  `foliage_batch_slot_tris(b, slot)`, `foliage_batch_bounds(b)`.
- Draw recipe per group: bark groups with their bark texture (tint white);
  card groups with their atlas + `card_shade_tint(band)` + cutout opts; slot
  groups with `slot_tint(slot)`.

### TreeBatch (legacy v0.3 batching)

`pub struct TreeBatch { pub slots: Vec<MeshBuf>, pub count, pub near_count,
pub far_count, pub near_tris, pub far_tris, pub mid_count, pub mid_tris: u64 }`
— one merged mesh per tint slot (≤ 10 draws). `tree_batch_new()`,
`tree_batch_add(mut b, species, seed, lod, x, z, scale)` (now merges
`build_tree_legacy` geometry), `tree_batch_tris(b)`, `tree_batch_verts(b)`,
`tree_batch_slot_tris(b, slot)`, `tree_batch_bounds(b)`. The v0.3 measured
120-tree mixed batch (20 near + 50 mid + 50 far cycling 7 species) is still
114,797 tris in 10 slots.

### LOD helper

`lod_for_distance(dist, near_dist, mid_dist, far_dist) -> Option<u64>`:
`Some(LOD_NEAR)` when `dist <= near_dist`, else `Some(LOD_MID)` when
`dist <= mid_dist`, else `Some(LOD_FAR)` when `dist <= far_dist`, else `None`.
NaN → `None`; negative distances are near.

### Budgets and measured counts (v6)

24-seed window (`seed = 1000 + i*37 + species*11`, i = 0..24), pinned in
`tests/fixtures/flora_v6_measured.json` (v0.5.1 numbers stay pinned in
`flora_v5_measured.json` via the frozen v5 recipe):

| Species | Near 24-seed | Near budget | Mid 24-seed | Mid budget | Far tris | Far budget |
| --- | --- | --- | --- | --- | --- | --- |
| broadleaf (0) | 7,135–7,494 | 5,000–9,000 | 2,433–2,483 | 1,500–3,000 | 268 | 150–400 |
| conifer (1) | 7,410–7,738 | 5,000–9,000 | 2,480–2,626 | 1,500–3,000 | 308 | 150–400 |
| shrub (2) | 4,264–4,368 | 3,900–5,000 | 1,584–1,622 | 1,500–2,000 | 192 | 150–400 |
| columnar (3) | 7,364–7,500 | 5,000–9,000 | 2,454–2,504 | 1,500–3,000 | 268 | 150–400 |
| maple (4) | 7,369–7,656 | 5,000–9,000 | 2,447–2,483 | 1,500–3,000 | 268 | 150–400 |
| pine (5) | 7,498–7,964 | 5,000–9,000 | 2,502–2,584 | 1,500–3,000 | 316 | 150–400 |
| bare (6) | 782–1,582 | 700–2,000 | 238–314 | 200–350 | 88 | 60–120 |

- **120-tree mixed 3-LOD batch** (`TreeInstances`: 10 near, 30 mid, 80 far
  across 7 species): **144,785 tris** (near 62,938 / mid 62,291 / far 19,556),
  342,465 verts, 21 (species, LOD) groups → **14 instanced draws** with the
  cluster path (6 card atlases + 5 trunk bark kinds + 3 bare LOD skeletons;
  target ≤ 12–20; budget ≤ 175,000 tris).
- 120 near-only: 734,594 tris, 12 draws (6 card atlases + 5 trunk bark kinds
  + 1 bare near skeleton; all 7 species at LOD_NEAR).
- Texture memory: 48,496,640 B ≈ 46.25 MiB total (v0.5.1 45.3 MiB + 1 MiB
  grass-blade atlas); all atlases ≤ 1024², generated deterministically.
- Crown coverage / branch probes above; budgets pinned in tests ± this table.
- Ground cover: `grass_tuft_mesh` 6 tris (3 crossed blade cards, 0.34–0.50 m
  wide × 0.35–0.50 m tall), `grass_clump_mesh` 24–30 tris (12–15 blade cards,
  0.30–0.50 m tall), `litter_mesh` 2–6 tris, `rock_mesh` 110 tris (standalone
  `ATLAS_ROCK`), `ground_cover_batch` records = count × 20 floats; 500 tufts =
  3,000 tris via one instanced draw (`GroundCover.tris_per_tuft = 6`,
  `tris_per_rock = 110`). Seed-77 sample: 216 tufts, 15 rocks; 400 clumps =
  9,600 tris max (at 24 tris each) / 32,000 B records.

### Guarantees

- **Deterministic and pure.** No clocks, randomness, I/O or services; the same
  `(species, seed, lod)` produces identical bark/card buffers, and the same
  atlas/bark kind produces identical RGBA8 bytes (asserted bitwise in tests).
- **Valid topology.** Bark/legacy meshes: finite positions, unit flat
  normals, outward winding, no degenerate triangles. Card meshes: finite
  positions, unit normals, UVs inside valid atlas tiles (1 px inset), indices
  in range, shade bands sorted with matching `slot_tris`, 2 quads tris per
  vertex pair (`verts = 2 * tris`).
- **Textures.** Leaf atlases: transparent corners (alpha 0 in every 8×8 corner),
  interior coverage 8–95 % (measured 8.6–52 % for dense needles/grass),
  green-dominant interior, opaque luma within [0.86, 1.12] × tile mean,
  desaturated olive palette (sat 0.286–0.335, hue 85–100°). Bark: 256×512 opaque, periodic (seam |ΔL| within
  1.8× interior |ΔL| + 1), luminance range ≥ 50 with dark fissures and light
  ridges. All PNG fixtures match library output by SHA-256.
- **No NaN on normal inputs.** Unknown species/kinds/LODs, out-of-range
  slots/bands/tiles and empty buffers have documented safe behaviour.
- **Budgets.** Per-species near/mid/far budgets as tabled (v6 120-tree mixed
  batch 144,785 tris ≤ 175,000; near-only 734,594); far 36–50 tris;
  grass clump 24–30 tris, 0.30–0.50 m, base exactly y = 0; scatter ≤ 400
  clumps = 32,000 B records.
- **Anchored cards.** `tree_anchor_stats` reports `stray == 0` on 24-seed
  sweeps for all species (and 128-seed sweeps for the frozen v5 recipe); bare
  has zero clusters. Card centres are clamped above `0.70 * card_size` so cards
  do not dip deep below ground; trees near min_y −0.13 to −0.22 m (roots), far
  ≥ −0.11; grass clump min_y = 0; litter y 0.010–0.035.
- **Wind specs.** `flora_wind`, `flora_wind_seed`, `grass_clump_wind` all valid;
  tree height equals `tree_params.height`; `wind_bend` 0 at base, 1 at top;
  invalid specs rejected; base-at-y=0 bounds pinned across 7 species × 3 LODs.
- **Back-light floor.** `flora_material(...).backlight_floor` set per species
  (0.35/0.30/0); shadowed warm transmission positive, R > B; floor peak <
  unshadowed peak; worst-case backlit peak ≤ 245/255 sRGB for all species.
- **Branch visibility.** Broadleaf/maple near lower-crown window fill < mid by
  > 0.15; near window card fraction < 30 % of mid; near limb radius > 1.2× mid;
  near coverage ≥ 0.80 for every species (broadleaf/conifer ≥ 0.90); exposed
  trunk 0.32–0.46 H for broadleaf/maple/columnar.

## Non-goals

- No rendering, GPU, shader or Metal code (the named consumer is gpu3d
  v0.13.x; flora stays pure and returns buffers + RGBA8 textures + wind specs).
- No world placement/collision avoidance, growth simulation, species ecology,
  or per-frame animation state (wind is a parameter spec + CPU bend helper;
  gpu3d runs the vertex-shader sway).
- No alpha-to-coverage / mipmap generation / texture compression (renderer
  side); cutout is binary alpha at `alpha_cutoff`. No 2048² atlases, no flower
  meshes, no ORM textures (app-supplied; flora ships albedo/normal only).
- No guarantee that future recipe tweaks preserve v0.5.1 or v0.4.0 byte output;
  fixtures pin the frozen recipes of those versions only.

## Named second consumers

Any 3D terrain/landscape app, **game forest scatterer**, or simulation
needing procedural vegetation:

- **Game forests**: build per-species/per-LOD canonical meshes
  (`canonical_tree`), place instances with `TreeInstances`,
  `tree_instances_add(mut ti, species, seed, lod, x, z, scale)` (or model
  matrices directly via `tree_instance_record`), upload
  leaf atlases and bark albedo+normal maps once, feed
  `export_card_records` / `export_trunk_records` into
  `GpuContext.instance_batch` and draw with `draw_mesh_instanced` (14 draws
  for 120 mixed trees), attach `flora_wind_seed` via `MeshOpts.wind` on direct
  trees (or representative heights on shared sprites), apply
  `flora_material(species).backlight_floor`, and scatter
  `grass_clump_mesh` / `litter_mesh` / `grass_tuft_mesh` / `rock_mesh` records
  with `ground_cover_batch_clump` / `ground_cover_batch` over terrain
  height/slope callbacks (reuse the flat/sloped records or add height per
  cell).
- **Landscape visualizations**: use `build_tree` near/mid for hero trees and
  far for mid-distance bands, `flora_material(species)` for calibrated
  translucency/roughness/specular/env_reflect/backlight_floor with
  `BACKLIT_SUN` documented for low-sun scenes, `flora_wind_seed` with
  `GpuContext.set_time`, and `bark_set(kind)` textures with `normal_texture` +
  `normal_strength = 1.0`.
- **Reference harnesses (this workspace)**: the v0.6 scratch review renderer
  (`~/.hermes/cache/scratch/flora-v6-probe/ws/plasma/flora6test`, gpu3d
  v0.13.1 `GpuContext` + PostChain + ShadowMap + wind + backlight_floor) renders
  `tree_closeup_day.png`, `wind_t0.png`/`wind_t15.png` (`ctx.set_time(0/1.5)`),
  `backlit_sunset.png`, `grass_closeup.png`, `species_lineup.png`,
  `forest_day.png` (plus conifer/bark/ground diagnostics) under
  `~/.hermes/cache/scratch/flora-v6-probe/out/`; the earlier v0.5.1 rig
  (`flora-v5-probe`) used gpu3d v0.12.0 material v2. `flora` contains no
  sky/app vocabulary.

## Example

```blood
// Build one textured tree and inspect it.
let tp = flora.build_tree(flora.SPECIES_MAPLE, 101u64, flora.LOD_NEAR)
let spec = flora.textures_for(flora.SPECIES_MAPLE)
// spec.leaf_atlas == flora.ATLAS_MAPLE, spec.bark == flora.BARK_MAPLE, spec.card_shades == 4
let bark_tris = flora.tree_parts_bark_tris(tp)
let card_tris = flora.tree_parts_card_tris(tp)
// Upload leaf atlas (clamped, sRGB RGBA8) and bark (wrapped, sRGB RGBA8):
//   let la = flora.leaf_atlas(spec.leaf_atlas)      // la.w, la.h, la.rgba
//   let bk = flora.bark_texture(spec.bark)          // bk.w, bk.h, bk.rgba
// Draw tp.bark with albedo=bark_tex (tint white), then tp.cards per band:
//   for band in 0..flora.CARD_SHADE_COUNT {
//     let m = flora.card_mesh_band(tp.cards, band)
//     // MeshOpts { albedo: leaf_tex, alpha_test: true, alpha_cutoff: 0.5,
//     //             double_sided: true, tint: flora.card_shade_tint(band) }
//   }

// Batch 120 mixed trees across all LODs: bark per kind, cards per
// (atlas, shade band), far silhouettes per tint slot.
let batch = flora.foliage_batch_new()
let i = 0u64
while i < 20u64 {
    let seed = 5000u64 + i * 131u64
    let x = -70.0 + i.to_f64() * 7.0
    flora.foliage_batch_add(mut batch, i % 7u64, seed, flora.LOD_NEAR, x, 0.0, 1.0)
    i += 1u64
}
// Mid/far instances use the same call; counts land in mid_count/far_count.
let tris = flora.foliage_batch_tris(batch)
let groups = flora.foliage_batch_draw_groups(batch)
// Pick LOD by distance:
let lod = flora.lod_for_distance(35.0, 20.0, 45.0, 90.0) // .Some(flora.LOD_MID)
```

## Testing

`blood check .` then `BLOOD_NO_VERDICT_CACHE=1 blood test . --release` (from
the repo root): **84 tests** (78 v1.0 + 6 new v1.1 tests: hero v11 tri caps per
species/level + shared skeleton + prefix subset + bent-card geometry, inward
normal ratio > 0.25 multi-species + bend styles, silhouette gap 15–30 % over
three species × three seeds, sward band 12–30 m / 8-tri clumps / ≤ 25k pin /
band tint, ground detail dims + sha pins + luminance/dry/normal probes, and the
`flora_v11_measured.json` fixture — the 78 v1.0 tests below). v1.0 layer: hero v10 tri table /
shared skeleton hash / light prefix subset, silhouette gap 15–30 % on the
baked hero atlas, sward horizon 22–40 m counts / 1/r heights / determinism,
band tint clamps + ground-tile reference, and the `flora_v10_measured.json`
fixture — the 73 v0.9 tests are: 67 v0.8 + 6 new v0.9 tests: hero tree two-scale
≤25k over three seeds + atlas slot, mid crown C count_k 1.0 tri-neutral,
sward blend ring/feather, dry-cover counts/merged mesh/rocks, seasonal table
implemented/data-only split, and the v9 measured + baked PNG fixtures) cover:
v0.9 hero/mid/sward/dry/seasonal; v0.8 crown C/clump16/dry atlas/soft gating;
and v0.7/v0.6/v0.5.1/v0.4/v0.3 frozen budgets;
rng/hash/params/species presets; atlas generation, dimensions, padding,
dilation/no-black-halo, band contrast, spring variants, ground atlas rooms,
grass-blade atlas density/binary alpha/dilation; bark albedo+normal probes
(512×1024, luma range, periodic seams, normal mean/nz/std/rms_xy, PNG
accessors) and committed PNG fixture hashes/TSV tables; card UV/tile bounds,
band shading, outward normals; topology, winding, bounds, LOD family; growth
skeleton levels, taper and archetype aspects; crown coverage probes (3 views,
near/mid/far thresholds + aggregate, low_fill window); crown envelope helpers;
material calibration + backlit energy rule + backlight floor; instancing
records (matrix semantics, tint, uv_flip, group export, ≤ 20 draw plan, card/
trunk/bare record expansion); trunk/sprite meshes; ground meshes/UVs; grass
clump cards/tris/height/normals/wind base; litter decals; clump scatter
(density mask, slope height, 400 cap/32 KB records, determinism); frozen v0.3,
v0.4 and v0.5.1 fixtures (`build_tree_legacy`/`build_tree_v4`/`build_tree_v5`,
`flora_v5_measured.json` unchanged) and the v0.6 measured fixture
(`tests/fixtures/flora_v6_measured.json`: geometry/species stats, coverage &
branch probes, wind, materials, grass atlas/clumps/scatter/litter, batch120,
anchors).

## Limits (see `docs/known-issues.md`)

v1.1.0 limits (KI-58..KI-62): the 40k tri cap fixes the card count, so the
"2–4× more, smaller cards" brief lands as **+21–25 % cards** at ≈ the v1.0 card
size (14,500 vs 12,000 Full, 11,300 vs 9,600 Light) — a 4-tri crease card halves
the count and pushes the gap past 30 %, so the shipped bent card is the 2-tri
diagonal fold; the v1.1 canopy holds the 15–30 % gap band only with the
`hero11_crown_k` crown-size normalization (q = 0.40, clamped 0.55–2.20) — a plain
v1.0-style fixed size leaves seeds 157/177 at 43 %/37 %; the normalization makes
cards on a 16 m crown ≈ 1.2× the reference absolute edge, so "smaller cards"
holds at the reference crown, not on the largest trees; the sward band replaces
the v1.0 12–22 m ring + 22–40 m horizon (68,080 tris) with 20,336 tris but stops
at 30 m, so ground beyond 30 m is the terrain material's job; ground detail
tiles are procedural (no scanned source) and `texture_memory_total()` stays the
frozen v1.0 palette — consumers wanting the v1.1 budget must call
`texture_memory_total_v11()`; the band tint's dry mix is calibrated on the
procedural detail tile, not on a scanned lawn (re-trim per biome); and v11 GPU
cost is unqualified (library-only).

v1.0.0 limits (KI-53..KI-57): conifer `Light` saves little (33.1k vs 37.8k —
bough whorls fill sparsely at k=5); the 12 m Full→Light swap is a density step
by construction (light is a prefix subset of full, ~2.3 % px / 1.09 DN at
12 m) so the app must apply hysteresis **14 m out / 11 m in**; the bare-rig
hero closeup judge is unstable at 5 m (2–4/5 on the same capture, median 3;
10 m read 4/5, v9 control 2/5) with consistent residual defects (straight
fill-twig wires, flat repeated cards, flat lighting, sparse lower crown) — the
Q4 gate belongs to in-app captures; `sward_band_colour` is an albedo-mean
match + fixed 1.12 gain calibrated on one lawn tile (spike 0V tint [0.764,
0.791, 0.554]; re-trim per biome if `lawn_tone_v7` differs); GPU deltas are
unqualified (spike 0V2 load 4.7–26.6, site frame +0.14…+0.39 ms) and the 40 m
band outer edge is subpixel in tested framings but a high-vantage capture may
show a longer grass strip. v0.9.0 limits (KI-45..KI-52): the hero tree still uses the crown-C skeleton
(bare spear limbs, ribbon fork, no fine twig network outside the 760 fill
twigs) and two-scale cards (every 4th ×2.2) read bimodal at 5 m; the hero
atlas is a baked CC0 ambientCG LeafSet004+005 sprig atlas (17–37 % opaque per
tile, not branch sprays) and is a committed external PNG rather than a pure
generator; hero near band is **≤ 25 m only** (extending to 38 m pushes the res
site over the +150k gate) and its GPU cost is not quiet-qualified (bare-rig
estimate +0.1–0.3 ms); the sward blend ring hides but does not remove the
22 m detail horizon on a flat synthetic ground (band/inner luma-std 0.97);
dry tufts alone do not lift Golden Q5 to 3 (terrain v0.7 dry material is the
binding constraint; bare-rig 2–3/5); and the seasonal autumn/late tint table
is **data only** — autumn/late are unimplemented (2/5 vision as a linear
multiply on the green scanned atlas; needs baked autumn atlas variants or a
blend-to-colour material term).

Card-based foliage remains cards: at hero closeup individual cards read as
flat textured quads, crossed pairs/triples show planar facets, and leaf
atlases are painterly 2D sprites rather than geometry. v0.8.0 defaults
broadleaf/maple near to crown C (eroded single twig-attached cards, shell +
interior 0.55 tint; near 9.1–11.1k tris, sky gap 14.8–26.1 %), fixes the
conifer crown centre (`crown_base_y + crown_h/2`), adds the 16-tri 8-blade low
sward clump + radial density profile (12/7/1.5 per m²; 82.6k tris at 22 m),
a 512² dry shrub atlas (+1 MiB), SHRUB tiers 192/1,598/4,292, deterministic
`shrub_scatter_for_cell`, and soft tree gating (`soft_trees_per_ha_gated`,
`trees_for_cell_gated`, `street_tree_prior`); texture set **56.25 MiB** with
atlases ≤1024² (no 2048², 0d NO-GO). The v0.7 lacy recipe stays frozen as
`build_tree_v7`; mid/far LODs and non-broadleaf/maple/conifer species remain
byte-identical to v0.7.

v0.8 crown C limits (KI-39): the albedo-only luma probe reads 0.537–0.557
with the 0.55 interior tint (spike 0V's rendered p20/p80 ratio measured
0.435–0.514 ≤ 0.55); crown C defaults only broadleaf/maple near, while
`crown_c_probe` / `build_crown_c` also force conifer C for gate reproduction.
Lacy near crowns (KI-32, v0.7 frozen): the ×0.60 card shrink (×0.91 maple) is tuned on
the 0d reference seeds. Broadleaf 137/101/255 land at 14.8/16.2/15.5 % gap
(mean 15.5 %, coverage 0.845); maple 8.0/14.9/14.4 % (coverage 0.85–0.92).
Other seeds vary: broadleaf fixture seed 101 is 16.2 %, maple fixture seed
329 is 19.7 % gap (coverage 0.803, still ≥0.80); tall/low-health broadleaf
crowns can fall to ~0.60 coverage in a 12-seed probe (mean 0.766, min 0.603). Lacy is deliberately not applied to conifer/columnar/shrub/pine (v0.6
coverage gates would fail) or to mid/far. 2048² atlases were vetoed (0d
NO-GO) — the leaf ORM stays 1024². ORM alpha is overloaded as the transmission
mask (not a cutout; transparent texels carry tile-mean values), so it must be
uploaded linear and never alpha-tested. Blade clumps are 16 flat ribbon blades
(no LOD, no collision, base ring sits on terrain via caller/grid), 600 clumps
≈ 67.2k tris; card clumps remain for distant/cheap scenes. Species mix uses
hand-tuned deterministic priors, not ecological survey data. gpu3d v0.14
wiring (`leaf_transmission`, `Wind.flutter_*`, `cutout_lod_max`) is the
consumer's job — `flora` stays GPU-free.

Honest v0.7 scratch review verdicts (vision on spike 0d reference sheets in
`~/.hermes/cache/scratch/wave11-spike-0d/out/`; the v0.7 library reproduces
the 0d broadleaf lacy recipe numerically — see `tests/fixtures/NOTES.md`):
`sheet_crown_lacy.png` **3.5/5** — the lacy bottom-right crown reads as gapped,
twig-clustered foliage with visible inner branches/sky pockets, but the gap
distribution is uneven (solid apex, patchy mid/lower-right), the exposed Y
scaffold looks stiff, clusters are noisy cards and the ground shadow stays a
solid blob; `sheet_backlit.png` **4/5** — transmission produces a warm
golden-lime rim with darker interior and preserved leaf detail, essentially
unclipped (0d strict foliage-mask peak ~219,189,115 ≤ 245); `sheet_blade_cards
.png` **2/5 overall** (close-up ~3, distance ~1) — geometric blades read
individually up close but clumps have straight-sided/boxy silhouettes and
collapse to dark blocks/specks at distance; `sheet_atlas_ab.png` **8/10** —
1024² holds up for the painterly foliage style at normal distances, 2048²
gives no visible payoff (supports the 0d NO-GO); `sheet_dapple.png` **3/10**
current vs **9/10** ideal — card-shadow dapple is near-solid and clumpy rather
than perforated sun flecks. N·V golden rim rejected (NO-GO); the rim comes from
ORM transmission. Full v0.7 Limits entries and KI-32..KI-38 in
`docs/known-issues.md`.

Honest v0.6 scratch review verdicts (gpu3d v0.13.1 wind + backlight_floor +
set_env; `~/.hermes/cache/scratch/flora-v6-probe/out/`; two vision rounds):

- `tree_closeup_day.png` (broadleaf seed 137, near LOD): **2.5/5** — the lower
  branch scaffold is now plainly visible and the crown reads as one coherent
  mass; but it reads as a simple Y/slingshot under an abruptly undercut crown
  (no secondary branch hierarchy), the trunk is thin for the crown, and the
  fork junction is knotty. A second framing with a taller seed (211) scored
  **2/5** because the bare scaffold band looked like a shelf of poles; seed
  137 is the recorded shot.
- `wind_t0.png` / `wind_t15.png` (`ctx.set_time(0)` / `(1.5)`, same camera):
  **3/5** — 66,958 px changed (>2/255, max diff 187) in a bbox from the crown
  down to the ground shadow, with 1,521 changed px in the ground shadow rows:
  wind sway is present and shadows follow (gpu3d applies the same wind in the
  shadow depth pass). No detached foliage; motion reads as a gentle breeze,
  not a strong bend. `wind_t15` visual: mild rightward shear, no shadow break.
- `backlit_sunset.png` (maple, `receive_shadow = true`, floor = 0.35): **2–2.5/5**
  — numeric scan over foliage pixels: max RGB **241, 193, 160**, 0 clipped
  pixels (≤245 rule holds); the floor removes the v0.5.1 mint/pale patch defect
  and keeps the shadowed crown from crushing, but the glow reads as a faint
  neutral/olive lift rather than a golden sunset rim; no clipped highlights.
- `grass_closeup.png` (400-clump cap scatter, 193 clumps in close frame +
  litter decals, wind): **3/5** — clumps read as dense thin upright blades (not
  flat cards/confetti) with green/brown variation; residual limits: boxy
  footprints and flat bases, very vertical/stiff blades, noisy dithered cast
  shadows detached from some bases, litter decals subtle. A tighter camera
  pass scored 2.5/5 (oversized cropped foreground clump) — the recorded shot
  uses camera `(0.2, 0.62, 3.1)`.
- `species_lineup.png` (21 trees, near/mid/far): **~2.3–2.4/5** overall (near
  2.6, mid 2.3, far 2.0; bare snag 3.5 near / 3.0 far; broadleaf family 2.3–3.0;
  conifer whorls 1.5–2) — consistent palette and lighting, but the near
  sampler's wide crown crowds the snag, the mid snag is occluded, broadleaf
  crowns remain egg/ball-like, and conifer tiers still merge at
  near/mid distance (5–7 boughs/tier + odd-tier radius step is not enough to
  read as crisp whorls at this camera).
- `forest_day.png` (12 near + 60 mid + 110 far instanced, 400 clump understory
  + 5,723 tufts): **2–2.25/5** — readable forest, consistent fog and shadows;
  new clumps add understory scale but at this distance read as salt-and-pepper
  dots on a flat ground plane, spacing still orchard-like, flat horizon.
- `conifer_closeup.png`, `bark_closeup.png`, `ground_cover.png`, `dbg_grass.png`
  rendered for diagnostics; v0.5.1's conifer 3/5 / bark 3/5 / ground 2.5/5
  limitations carry forward (tier articulation improved in geometry but still
  fuzzy at distance; bark unchanged; flat placeholder ground).

Numeric gates all pass: near coverage fixture seeds 0.859–0.990 (aggregate
mean 0.930, mid 0.900); near min 0.858 (maple); notch mean ≤ 0.009 on fixture
seeds and ≤ 0.003 average in the 12-seed sweep (conifer sweep worst 0.231 ≤
0.26, shrub 0.071 ≤ 0.40); broadleaf compactness 0.754 (sweep min 0.742);
trunk visible 0.345–0.603 H; branch window low_fill near 0.825 (broadleaf) /
0.307 (maple) vs mid 0.988 / 0.899; near limb radius ×1.4 mid; atlas luma
window 0.854–1.138 × mean, saturation 0.286–0.335, hue 85–100°; grass-blade
atlas 58–59 % opaque; batch120 144,785 tris ≤ 175,000, 14 draws ≤ 20; near120
734,594 tris, 12 draws; textures 46.25 MiB ≤ 55 MiB; backlit peak 241 ≤ 245.

Remaining friction: gpu3d wind does not rotate normals (lighting stays fixed
while geometry sways) and uses local `.y / height` (base at y = 0; root skirts
dip ~0.2 m below and are pinned); instanced cluster draws share a sprite mesh
whose local height is not the per-instance tree height, so wind on the
instanced path must use representative heights or direct canonical meshes.
The backlight floor lifts shadowed transmission uniformly, which flattens
sunset contrast into a faint warm lift rather than a directional rim.
Grass clumps are 12–15 flat crossed blade cards with vertical bristle
profiles and boxy scatter footprints; far LOD remains big cluster cards (no
tint silhouette, no hysteresis); the v0.6 branch window intentionally opens
the near lower crown (mid/far stay closed) so near/mid silhouettes differ
slightly; the frozen v0.5.1/v0.4 recipes remain available and unchanged.
Vision verdicts and residual limits are recorded in `docs/known-issues.md`
(KI-13..KI-25 carried, KI-26..KI-31 v0.6, KI-32..KI-38 v0.7 frozen,
KI-39..KI-44 v0.8) and `tests/fixtures/NOTES.md`.
