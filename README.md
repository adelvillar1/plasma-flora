# flora

Use when you need deterministic procedural vegetation with real growth-model
crowns and texture-driven foliage on **gpu3d v0.12.0 material v2**: 7 species
(broadleaf/oak, conifer fir/spruce, shrub, columnar, maple, pine, bare) built
from per-species multi-level branch skeletons (bole → scaffold limbs →
secondary branches → twigs) wrapped in dense 3D leaf-cluster card volumes, 3
LOD levels, 9 procedural RGBA atlases (1024²/512², RGB-dilated halo-free,
seasonal spring/summer variants + ground cover), 6 tileable 512×1024 bark
albedo maps **plus 6 matching normal maps**, calibrated translucency/roughness
materials with a tested back-lit energy rule, gpu3d v0.12.0 `InstanceBatch`
record helpers (20-float per-instance records), and ground-cover builders
(grass tufts + boulders + density-masked scatter).

Status: **v0.5.0** (Blood 0.0.19). Pure data library: no `needs`, no failures,
no I/O, no GPU dependency. Dependencies `geom` and `png` (`Dep { name: "geom" }`,
`Dep { name: "png" }`). No app/sky vocabulary.

v0.5.0 is the Wave 9 Phase 4a realism leap over v0.4.0 (which remains
available as `build_tree_v4`, `tree_anchor_stats_v4`, `foliage_batch_*` and is
pinned by `tests/fixtures/flora_v4_measured.json`; v0.3.0 legacy geometry is
still `build_tree_legacy` / `tree_batch_add`):

- **Growth-model crowns** (`src/growth.blood`): each species has a real
  multi-level skeleton (broadleaf stout bole → 4–7 scaffold limbs → 2–4
  secondaries each → tertiary twigs; conifer straight leader + 9–14 whorls
  with tier length decreasing upward and slight droop; pine bare lower trunk +
  irregular flat-topped crown clusters; columnar narrow fastigiate bundle;
  maple vase-rounded dome; shrub multi-stem; bare winter skeleton) and leaf
  clusters rendered as 3D card volumes — crossed pairs/triples per cluster at
  branch tips and twigs, 3–5 cards per cluster, 0.35–1.80 m varied sizes
  (crown-relative, LOD scaled), varied roll/pitch around branch outward,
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
  `{ translucency, roughness, specular, env_reflect, normal_strength }`
  (broadleaf/maple 0.30, shrub/columnar 0.28, conifer 0.18, pine 0.20, bare 0;
  roughness 0.90–0.94; specular 0.04–0.06; env_reflect 0.01–0.02;
  normal_strength 1.0) plus `BACKLIT_SUN`, `BACKLIT_LIMIT_SRGB`,
  `foliage_backlit` and `backlit_peak` implementing and testing the back-lit
  energy rule (brightest leaf texel lit from behind at `BACKLIT_SUN` stays
  ≤ 250/255 sRGB, no clipping).
- **Instancing**: `TreeInstances` (positions, yaw, scale, tint rgb, uv_flip),
  `tree_instance_record` → 20-float gpu3d record (column-major Mat4 +
  linear tint + uv_flip), `export_instance_records` for canonical
  (species, LOD) meshes, and a cluster draw path (`export_card_records`
  atlas-card sprites, `export_trunk_records` canonical trunk prism,
  `export_instance_records` bare skeletons) that renders any 120-tree mixed
  3-LOD list in **14 draws** (6 card atlases + 5 trunk bark kinds + 3 bare
  LOD skeletons; ≤ 20 target).
- **Ground cover** (`src/ground.blood`): `grass_tuft_mesh(seed)` (crossed
  alpha-cutout grass card clusters, 12–16 tris), `rock_mesh(seed)` (110-tri
  low-poly boulder into the rock tile of the ground atlas), and
  `ground_cover_batch(...)` emitting density-masked 20-float instance records
  for tufts and sparse rocks over a flat or sloped rectangle.
- **Compatibility**: all v0.4 `TreeParts`, `FoliageBatch`, `MeshBuf`, `Rng`,
  `slot_tint`, `SpeciesSpec`, `LOD_*`, `SPECIES_*` API is preserved; `build_tree`
  and `tree_anchor_stats` dispatch to the v5 recipes; `build_tree_v4` /
  `tree_anchor_stats_v4` freeze v0.4 geometry.

## Contract

Everything lives in `namespace flora` (files `src/flora.blood`,
`src/textures.blood`, `src/cards.blood`, `src/growth.blood`,
`src/ground.blood`). Output is metres, +y up, local base at origin
(ground y = 0). Recipe output is byte-deterministic for `(species, seed, lod)`;
fixtures pin the v0.5.0 output (and frozen v0.4/v0.3 output). Textures are
deterministic PNG-encodable RGBA8.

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
| `ATLAS_NONE` | 6 | Sentinel leaf-atlas key for bare trees. |
| `ATLAS_COUNT` | 6 | Number of leaf atlases. |
| `BARK_BROADLEAF` … `BARK_BARE` | 0..5 | Bark keys (`BARK_MAPLE`, `BARK_CONIFER`, `BARK_PINE`, `BARK_COLUMNAR`, `BARK_BARE`). |
| `BARK_COUNT` | 6 | Number of bark textures. |
| `ATLAS_TILE` | 256 | Tile edge in px for every leaf atlas. |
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

### Textures: leaf atlases (`LeafAtlas`) and ground atlas

`leaf_atlas(kind)` → `LeafAtlas { kind, w, h, tiles_x, tiles_y, rgba }` for
kinds `ATLAS_BROADLEAF = 0`, `ATLAS_MAPLE = 1`, `ATLAS_CONIFER = 2`,
`ATLAS_OVATE = 3`, `ATLAS_PINE = 4`, `ATLAS_SHRUB = 5`,
`ATLAS_BROADLEAF_SPRING = 6`, `ATLAS_MAPLE_SPRING = 7`, `ATLAS_GROUND = 8`
(`ATLAS_COUNT = 9`, `ATLAS_NONE = 9` sentinel). Dimensions: broadleaf, maple,
conifer, broadleaf_spring are 1024² with 4×4 tiles of `ATLAS_TILE = 256`;
ovate, pine, shrub, maple_spring, ground are 512² with 2×2 tiles.
`atlas_dims(kind)` returns `[w, h, tiles_x, tiles_y]`, `leaf_atlas_bytes(kind)`
the RGBA byte count (`17,825,792` total for the 9 atlases).

Per 256 px tile: leaves/needles are painted on a transparent background, the
outer 8 px stay fully transparent with `ATLAS_EDGE_PAD = 6` px inset for UV
safety, edge alpha is dithered, and `tile_dilate` (radius `ATLAS_DILATE_R = 2`)
copies opaque colour into adjacent transparent texels; remaining far
transparent texels receive the tile's mean opaque RGB (alpha stays 0) so
minified mips/A2C never blend black. Each atlas has 4 shade bands
(`CARD_SHADE_COUNT = 4`, `ATLAS_BAND_FACTORS = [0.72, 0.88, 1.0, 1.12]`):
`atlas_tile_band(tile) = tile % 4`, `atlas_tile_for_band(kind, band, variant)`,
`atlas_band_variants(kind) = tiles / 4`. Tile UV helpers: `atlas_tile_rect`,
`atlas_tile_uv(kind, tile, s, t, rot, flip)`, `LeafAtlas.tile_count`,
`LeafAtlas.tile_rect`, `LeafAtlas.tile_uv`, `LeafAtlas.pixel(x, y)`.
`ATLAS_GROUND` is 2×2: tiles 0–2 are grass-blade clumps (dense, 512² ground
cover), tile 3 is the opaque rock/soil tile used by `rock_mesh`. PNG export:
`leaf_atlas_png(kind)`.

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
`texture_memory_total()` = **47,185,920 B = 45.0 MiB** (4×1024² + 5×512² atlases
= 21 MiB, 6 bark albedo = 12 MiB, 6 bark normal = 12 MiB).

### gpu3d v0.12.0 material v2 recipe (named consumer)

1. Upload atlases and bark maps once with mip options:
   `ctx.texture_mip(a.rgba, a.w, a.h, true, false)` for leaf/ground atlases
   (RGBA8 **sRGB**, clamp), `ctx.texture_mip(b.albedo.rgba, b.w, b.h, true,
   true)` for bark albedo (sRGB, wrap) and `ctx.texture_mip(n.rgba, n.w, n.h,
   false, true)` for bark normal maps (**linear**, wrap). Anisotropic mips
   (`TextureOpts`, e.g. `MipMode.linear` via `texture_opts`) keep cutout edges
   crisp at oblique angles.
2. Bark material (opaque lit mesh):
   ```blood
   let m = flora.flora_material(sp)             // translucency 0 for bark
   let o = gpu3d.MeshOpts.default()
   o.albedo = .Some(bark_albedo_tex)            // sRGB
   o.normal_texture = .Some(bark_normal_tex)    // linear
   o.normal_strength = 1.0                      // m.bark/... normal_strength
   o.roughness = 0.90–0.94
   o.specular = 0.04–0.06
   o.env_reflect = 0.01–0.02
   o.translucency = 0.0
   o.cull_back = true
   ```
3. Foliage cutout material (cards):
   ```blood
   o.albedo = .Some(leaf_atlas_tex)             // sRGB RGBA
   o.alpha_test = true
   o.alpha_cutoff = 0.5                         // binary cutout
   o.alpha_to_coverage = true                   // 4× MSAA ordered A2C softens edges
   o.double_sided = true                        // back-face normal flip
   o.translucency = m.translucency              // 0.30 broadleaf/maple, 0.28 shrub/columnar, 0.18 conifer, 0.20 pine
   o.roughness = m.roughness
   o.specular = m.specular
   o.env_reflect = m.env_reflect
   o.tint = [1, 1, 1]                           // shade is baked into the atlas tiles
   ```
   `flora_backlit` recipe: with the sun behind the canopy, transmitted light is
   `albedo * max(dot(-N_world, L_world), 0) * translucency` scaled by
   `shadow_vis`; direct wrapped diffuse is
   `albedo * max((ndl + 0.5*t) / (1 + 0.5*t), 0) * sun * shadow_vis`. The
   energy rule `backlit_peak(species, brightest_texel_albedo_linear)` with
   `BACKLIT_SUN = [1.00, 0.96, 0.86]` stays ≤ `BACKLIT_LIMIT_SRGB` (250/255)
   for every species (tested). Note gpu3d multiplies the back term by the
   shadow-map visibility (see `docs/known-issues.md` KI-16: dense crowns
   self-shadow, so backlit glow reads strongest on unshadowed rim leaves or
   with `receive_shadow = false` on foliage for a translucent test render).
4. Draw bark meshes first, then cards; shadows: same opts + `cast_shadow =
   true` into `ShadowMap.draw_mesh`, `receive_shadow = true` on receivers.
5. **Instancing** (gpu3d v0.12.0 `InstanceBatch` +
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
6. `TreeParts.slots` is empty in v5; far LOD now draws bark trunk + big cluster
   cards (`TreeParts.bark` / `.cards`), so no tint-only slots. Legacy v0.3
   slot geometry remains via `build_tree_legacy`.
7. `TreeDrawSpec` / `textures_for(species)` names the leaf atlas and bark kind
   (with normal map) a renderer needs; `card_shades == 0` means bark only.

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
  the atlas albedo: band 0 `[0.52, 0.56, 0.58]`, 1 `[0.78, 0.80, 0.80]`, 2
  `[1.02, 1.02, 0.97]`, 3 `[1.24, 1.22, 1.12]` (past 3 clamps to 3).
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
returns `(MeshBuf, CardMesh)` without `TreeParts`.

- **Near (`LOD_NEAR`)**: full growth-model skeleton (limbs, secondaries, whorl
  boughs, twigs, root flare/buttress roots; bark ~1,600–2,540 tris for trees)
  plus dense 3D leaf-cluster card volumes (each cluster = 3–5 crossed cards,
  card sizes `card_size_range(species, params, LOD_NEAR)` ≈ 0.35–1.80 m,
  varying roll/pitch around the branch outward direction, outward-biased
  normals, 4 shade bands). Total 5,000–9,000 tris for the six foliage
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

Crown envelope helpers: `crown_env_radius(species, t)` (broadleaf/bare dome
filling lower ~70%, maple vase dome, conifer spire ≥ 0.03, pine flat-top,
columnar fastigiate column, shrub low dome), `crown_base_y(p)`,
`crown_env_point(species, p, t, az, r_frac)`, `crown_taper_k(species, t)`
(card-size taper toward conifer/columnar apices).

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

`tree_anchor_stats(species, seed)` (= `tree_anchor_stats_v5`) re-runs the v5
near recipe with anchor tracking → `AnchorStats { clusters, branch_points,
max_dist, stray }`; a cluster is a stray if its nearest branch/twig anchor is
further than 0.45 × `crown_r`. 24-seed fixture window: stray == 0 for 6 of 7
species and 2 total for columnar (out of >3,400 clusters); `max_dist / crown_r`
≤ 0.459 across species.

`crown_coverage(species, seed, lod)` → `CrownCoverage { species, seed, lod,
front, side, diag, min_view, mean_view, bbox_front, crown_px, hit_px }`: an
orthographic software raster probe (64×88 grid, alpha cutoff
`COVERAGE_ALPHA_CUTOFF = 128`, `COVERAGE_VIEWS = 3` horizontal views at front
+z, side +x, 45° diagonal) measuring what fraction of the projected crown
envelope silhouette is covered by cutout leaf cards. Fixture values for seeds
`101 + 57*species`:

| Species | Near mean / min | Mid mean / min | Far mean / min | Near bbox |
| --- | --- | --- | --- | --- |
| broadleaf | 0.864 / 0.769 | 0.888 / 0.842 | 0.803 / 0.770 | 0.893 |
| conifer | 0.691 / 0.676 | 0.603 / 0.585 | 0.432 / 0.412 | 0.652 |
| shrub | 0.731 / 0.678 | 0.750 / 0.696 | 0.740 / 0.716 | 0.647 |
| columnar | 0.691 / 0.648 | 0.704 / 0.691 | 0.601 / 0.584 | 0.689 |
| maple | 0.766 / 0.755 | 0.683 / 0.663 | 0.535 / 0.509 | 0.733 |
| pine | 0.804 / 0.781 | 0.772 / 0.742 | 0.692 / 0.660 | 0.757 |

Aggregate near mean 0.758, mid 0.733 (test gates: per-species near mean ≥ 0.66,
mid ≥ 0.58, far ≥ 0.40; aggregate near ≥ 0.72, mid ≥ 0.68). Bare returns
zeros. Per-species heights/crown fractions, aspect archetypes (24-seed
width/height average: broadleaf ≈0.64, conifer ≈0.53, shrub ≈1.35, columnar
≈0.43, maple ≈0.91, pine ≈0.62, bare ≈0.53) are asserted in tests.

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

### Budgets and measured counts (v5)

24-seed window (`seed = 1000 + i*37 + species*11`, i = 0..24), pinned in
`tests/fixtures/flora_v5_measured.json`:

| Species | Near 24-seed | Near budget | Mid 24-seed | Mid budget | Far tris | Far budget |
| --- | --- | --- | --- | --- | --- | --- |
| broadleaf (0) | 7,178–7,634 | 5,000–9,000 | 2,663–2,715 | 1,500–3,000 | 268 | 150–400 |
| conifer (1) | 6,918–7,318 | 5,000–9,000 | 2,670–2,740 | 1,500–3,000 | 308 | 150–400 |
| shrub (2) | 4,078–4,160 | 3,900–5,000 | 1,718–1,744 | 1,500–2,000 | 192 | 150–400 |
| columnar (3) | 7,120–7,262 | 5,000–9,000 | 2,846–2,892 | 1,500–3,000 | 268 | 150–400 |
| maple (4) | 7,456–7,930 | 5,000–9,000 | 2,725–2,793 | 1,500–3,000 | 268 | 150–400 |
| pine (5) | 7,114–7,630 | 5,000–9,000 | 2,842–2,924 | 1,500–3,000 | 316 | 150–400 |
| bare (6) | 782–1,582 | 700–2,000 | 238–314 | 200–350 | 88 | 60–120 |

- **120-tree mixed 3-LOD batch** (`TreeInstances`: 10 near, 30 mid, 80 far
  across 7 species): **149,943 tris** (near 61,484 / mid 68,903 / far 19,556),
  351,529 verts, 21 (species, LOD) groups → **14 instanced draws** with the
  cluster path (6 card atlases + 5 trunk bark kinds + 3 bare LOD skeletons;
  target ≤ 12–20; v0.4 was 32 merged groups).
- 120 near-only: 718,552 tris, 12 draws (6 card atlases + 5 trunk bark kinds
  + 1 bare near skeleton; all 7 species at LOD_NEAR).
- Texture memory: 45.0 MiB total (see bark section); all textures generated
  deterministically from code.
- Crown coverage numbers above; budgets pinned in tests ± this table.
- Ground cover: `grass_tuft_mesh` 12–16 tris, `rock_mesh` 110 tris,
  `ground_cover_batch` records = count × 20 floats; 500 tufts = 8,000 tris
  via one instanced draw (`GroundCover.tris_per_tuft = 16`,
  `tris_per_rock = 110`).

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
  interior coverage 8–95 % (measured 8.6–30.6 % for dense/sparse needles),
  green-dominant interior. Bark: 256×512 opaque, periodic (seam |ΔL| within
  1.8× interior |ΔL| + 1), luminance range ≥ 50 with dark fissures and light
  ridges. All PNG fixtures match library output by SHA-256.
- **No NaN on normal inputs.** Unknown species/kinds/LODs, out-of-range
  slots/bands/tiles and empty buffers have documented safe behaviour.
- **Budgets.** Per-species near/mid/far budgets as tabled; far 36–50 tris;
  120-tree mixed v4 batch 71,439 tris ≤ 150,000.
- **Anchored cards.** `tree_anchor_stats` reports `stray == 0` on 128-seed
  sweeps for all species; bare has zero clusters. Card centres are clamped
  above `0.70 * card_size` so cards do not dip deep below ground; trees near
  min_y −0.15 to −0.22 m (roots), far ≥ −0.08.

## Non-goals

- No rendering, GPU, shader or Metal code (the named consumer is gpu3d
  v0.10.0; flora stays pure and returns buffers + RGBA8 textures).
- No world placement/scatter, collision avoidance, wind/animation, growth
  simulation or species ecology.
- No alpha-to-coverage / mipmap generation / texture compression (renderer
  side); cutout is binary alpha at `alpha_cutoff`.
- No guarantee that future recipe tweaks preserve v0.4.0 byte output; the
  fixtures pin this version only.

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
  for 120 mixed trees), and scatter `grass_tuft_mesh` / `rock_mesh` records
  with `ground_cover_batch` over terrain height/slope callbacks (add height
  per cell or reuse the flat/sloped records).
- **Landscape visualizations**: use `build_tree` near/mid for hero trees and
  far for mid-distance bands, `flora_material(species)` for calibrated
  translucency/roughness/specular/env_reflect with `BACKLIT_SUN` documented
  for low-sun scenes, and `bark_set(kind)` textures with `normal_texture` +
  `normal_strength = 1.0`.
- **Reference harnesses (this workspace)**: the v0.5.0 scratch review
  renderer (`~/.hermes/cache/scratch/flora-v5-probe/ws/plasma/flora5test`,
  gpu3d v0.12.0 `GpuContext` + PostChain + ShadowMap) exercises tank/ground
  meshes, material v2, A2C and instancing; the earlier v0.4 scratch rig
  (`~/.hermes/cache/scratch/wave8-flora-v4`) and the Skies Above ground-pass
  are earlier consumers of the same generic pattern. `flora` contains no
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

`blood check .` then `BLOOD_NO_VERDICT_CACHE=1 blood test .` (from the repo
root): **44 tests** (32 updated/kept from v0.4.0 + 12 new v0.5.0 tests) cover:
rng/hash/params/species presets; atlas generation, dimensions, padding,
dilation/no-black-halo, band contrast, spring variants, ground atlas rooms;
bark albedo+normal probes (512×1024, luma range, periodic seams, normal
mean/nz/std/rms_xy, PNG accessors) and committed PNG fixture hashes/TSV
tables; card UV/tile bounds, band shading, outward normals; topology, winding,
bounds, LOD family; growth skeleton levels, taper and archetype aspects;
crown coverage probes (3 views, near/mid/far thresholds + aggregate); crown
envelope helpers; material calibration + backlit energy rule; instancing
records (matrix semantics, tint, uv_flip, group export, ≤ 20 draw plan, card/
trunk/bare record expansion); trunk/sprite meshes; ground meshes/UVs; scatter
records (determinism, density mask, flat/sloped plane height); frozen v0.3
and v0.4 fixtures (via `build_tree_legacy`/`build_tree_v4`) and v0.5 measured
fixtures (`tests/fixtures/flora_v5_measured.json`).

## Limits (see `docs/known-issues.md`)

Card-based foliage remains cards: at hero closeup individual cards read as
flat textured quads, crossed pairs/triples show planar facets, and leaf
atlases are painterly 2D sprites rather than geometry. v0.5.0 adds growth
skeletons, dense multi-card cluster volumes, coherent normal-mapped bark,
halo-free mip-safe atlases and a 5–9k near budget, but the **scratch gpu3d
v0.12.0 review renders still score ~2–3/5** — see KI-13..KI-20 for the
subsystem breakdown (broadleaf ~2/5, conifer ~2/5, bark ~3/5, forest
~2–3/5 open woodland, backlit ~2.5/5 without warm glow, ground cover
~1.5–2/5 under A2C/mip minification, lineup legibility poor, white/washed
ground with fog). No skeletal animation, no winter/dead leaf variants, no
GPU wind sway (sway helper omitted; see KI-19), no planar reflection etc.
120-tree mixed batch sits at 149,943 tris (≤150k), 14 draws (≤20); texture
set is 45.0 MiB (at the top of the 36–48 MiB allowance); crown coverage
aggregate near 0.758 / mid 0.733 (conifer/columnar/maple below the 75–85 %
target on some views — conifer near 0.691, mid 0.603; maple mid 0.683).
Far LOD is card clusters (no tint-only silhouette) so it no longer "pops";
it is cluster cards at 2× size with heavy overlap. The v0.4 frozen recipes
remain for anyone pinning old geometry; v0.3 legacy remains unchanged.
Vision verdicts and residual limits are recorded in `docs/known-issues.md`
and `tests/fixtures/NOTES.md`.

Card-based foliage still shows planar construction at true close range (some
cards read flat, edge-on cards thin to slivers), binary alpha cutout has hard
edges with no mipmaps/alpha-to-coverage (gpu3d has no mips; shimmer at
distance), the trunk and root flare remain simple prism geometry, and the
scratch rig's white ground/hard horizon exaggerates grounding weakness.
Interior leaf detail merges into texture noise at whole-tree framing; crowns
are still lopsided/tiered on some seeds (maple upper crown, conifer mid gaps,
columnar upper spire). The far silhouette is a convex tint-only shape and pops
against textured near/mid. Mixed-scene draw groups are 32 (one per bark kind +
atlas × shade band + far slot), not ≤ 10. Vision review of the v0.4.0 sheets
(see `tests/fixtures/NOTES.md` and `docs/known-issues.md`): overall ~2.5–3.5/5
at hero closeup (shrub 3–3.5, pine 3–3.5, maple ~3, broadleaf ~2.5–3, conifer
~2.5, columnar ~3, in-scene ~3), ~3.5–4/5 at mid/game distance; before/after
vs v0.3.0 is a large step up in foliage readability (real oak/maple/needle
shapes, bark), but not photoreal.
