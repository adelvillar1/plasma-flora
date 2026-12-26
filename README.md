# flora

Use when you need deterministic procedural vegetation with texture-driven
foliage: 7 species (broadleaf/oak, conifer fir/spruce, shrub, columnar,
maple, pine, bare) emitted as a textured bark mesh + alpha-cutout leaf-card
mesh with 3 LOD levels, procedural RGBA leaf-cluster atlases and tileable
bark textures (PNG-encodable, pure pixel code), a 4-band card shade ramp,
per-tint-slot far silhouettes, seeded per-instance variation and batch
accumulators for any 3D renderer (gpu3d v0.10.0 `alpha_test` /
`double_sided` cutout material).

Status: **v0.4.0** (Blood 0.0.19). Pure library: no `needs`, no failures, no
I/O, no GPU dependency. Dependencies `geom` and `png` (`Dep { name: "geom" }`,
`Dep { name: "png" }`). No app/sky vocabulary.

v0.4.0 replaces the opaque faceted v0.3.0 foliage representation (folded leaf
blades, needle fans and mass lobes) with **textured cutout cards + bark
textures**:

- Pure procedural texture generators: 6 leaf-cluster atlases with
  transparent background (oak lobed, maple palmate 5-lobed, conifer
  fir/spruce needle boughs, simple ovate columnar shoots, pine needle tufts,
  small-leaf shrub sprays) and 6 vertically tileable 256×512 bark textures.
- Card-based tree geometry: crossed (2-quad) leaf cards for broadleaf species,
  V-pair bough cards for conifers/pines, anchored along the existing
  branch/twig skeleton, each with a random atlas tile, quarter-turn rotation
  and flip, a crown-outward blended normal and a 4-band shade slot;
  health/density thinning; `TreeParts.bark` (textured trunk/limbs/twigs with
  bark UVs) + `TreeParts.cards` (`CardMesh`, per-card shade bands) +
  `TreeParts.slots` (far-LOD tint-only silhouette).
- `TreeDrawSpec` / `textures_for(species)` names the atlases a renderer must
  upload; `LeafAtlas` / `BarkTex` expose `w`, `h`, `rgba`, tile UV helpers and
  PNG encoding via `png.encode`.
- Three LODs: near = bark + full card set; mid = simplified bark + fewer,
  larger cards; far = the v0.3 36–50-tri silhouette in tint slots (avoids
  cutout shimmer at distance).
- Legacy v0.3 geometry is preserved verbatim as `build_tree_legacy`,
  `tree_anchor_stats_legacy` and `tree_batch_add` (tint slots only).

API changes vs v0.3.0: `TreeParts` gained `bark: MeshBuf` and `cards:
CardMesh`; `build_tree` now returns v4 textured build (v0.3 behaviour via
`build_tree_legacy`); `tree_parts_tris`/`verts`/`bounds` include bark + cards;
`tree_batch_add` uses the legacy slot geometry; new `FoliageBatch` for
textured near/mid + far slot batching. All v0.3 constants, params, tint
slots and legacy functions are unchanged.

## Contract

Everything lives in `namespace flora` (files `src/flora.blood`,
`src/textures.blood`, `src/cards.blood`). Output is metres, +y up, local base
at origin (ground y = 0). Recipe output is byte-deterministic for
`(species, seed, lod)`; fixtures pin the v0.4.0 output. Textures are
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

### Textures: leaf atlases (`LeafAtlas`)

`pub struct LeafAtlas { pub kind: u64, pub w: u64, pub h: u64, pub tiles_x:
u64, pub tiles_y: u64, pub rgba: Vec<u8> }` — RGBA8, straight sRGB RGB +
linear alpha, transparent background, row-major from the top-left.

- `leaf_atlas(kind: u64) -> LeafAtlas` — builds atlas `kind` (unknown kinds
  clamp to `ATLAS_BROADLEAF`).
- `LeafAtlas.tile_count(a) -> u64`, `LeafAtlas.tile_rect(a, tile) -> [f32; 4]`
  (`[u0, v0, u1, v1]`, 1 px inset, row-major, wraps modulo tile count),
  `LeafAtlas.tile_uv(a, tile, s, t) -> [f32; 2]`.
- `LeafAtlas.pixel(a, x, y) -> [u8; 4]` (out-of-range → zeros).
- `atlas_tile_rect(kind, tile) -> [f32; 4]` and
  `atlas_tile_uv(kind, tile, s, t, rot, flip) -> [f32; 2]` — pure UV helpers
  (no pixel generation; `rot` quarter-turns, `flip` mirrors u).
- `atlas_dims(kind) -> [u64; 4]` (`[w, h, tiles_x, tiles_y]`),
  `leaf_atlas_bytes(kind) -> u64`,
  `leaf_atlas_png(kind) -> Vec<u8>` (PNG via `png.encode`),
  `texture_memory_total() -> u64` (all 6 atlases + 6 barks).

| Atlas | Kind | Size | Tiles | Bytes | Content |
| --- | --- | --- | --- | --- | --- |
| Broadleaf (oak) | 0 | 1024² | 4×4 | 4,194,304 | Diagonal twig + 2 side twigs with 18–22 oak-lobed leaves, midrib + 4 side veins per leaf, green variation + rare yellow/dry leaves, dense centre, ragged silhouette, transparent corners |
| Maple | 1 | 1024² | 4×4 | 4,194,304 | Twig + side twigs with ~12 palmate 5-lobed maple leaves, veins, green/autumn variation |
| Conifer (fir/spruce) | 2 | 1024² | 4×4 | 4,194,304 | Central twig + 10 drooping sub-twigs with dense fine needles, dark interior/underside vs lighter tips |
| Ovate (columnar) | 3 | 512² | 2×2 | 1,048,576 | Vertical shoot with alternating simple ovate leaves, midribs + veins |
| Pine | 4 | 512² | 2×2 | 1,048,576 | Twig with 3 long-needled paired fascicle rosettes per tile |
| Shrub | 5 | 512² | 2×2 | 1,048,576 | 3–4 twigs from the base with dense small ovate leaves |
| **All 6 atlases** | | | 56 tiles | **15,728,640** | |

Measured atlas coverage (opaque alpha ≥ 128 per 256 px tile, permille of tile
area; from `tests/fixtures/flora_textures.tsv`): broadleaf 260–305 (min/avg
260/282, max 305), maple 256–289 (avg 277), conifer 190–214 (avg 201), ovate
190–228 (avg 209), pine 86–100 (avg 94), shrub 170–222 (avg 201). Corner 8×8
alpha max is 0 for every tile. Interior opaque pixels average RGB: broadleaf
(74,105,54), maple (86,112,51), conifer (58,91,47), ovate (77,110,54), pine
(71,104,52), shrub (78,106,49) — green-dominant (G > R > B). PNG fixture sizes:
582,496 / 640,664 / 751,510 / 97,052 / 84,125 / 116,765 bytes.

### Textures: bark (`BarkTex`)

`pub struct BarkTex { pub kind: u64, pub w: u64, pub h: u64, pub rgba: Vec<u8> }`
— opaque RGBA8 (alpha 255), 256×512, periodic in both axes (periodic value
noise + wrapped overlays).

- `bark_texture(kind: u64) -> BarkTex` (unknown kinds clamp to
  `BARK_BROADLEAF`), `BarkTex.pixel(b, x, y) -> [u8; 4]`,
  `bark_bytes() -> u64` (524,288), `bark_png(kind) -> Vec<u8>`.

| Bark | Kind | Content | Luma min / max / mean | Seam vs inner mean |ΔL| | PNG bytes |
| --- | --- | --- | --- | --- |
| Broadleaf/oak | 0 | Deep furrowed ridges, dark fissures, moss in furrows, pale lichen flecks | 21.04 / 140.39 / 76.09 | x 4.556 vs 5.171; y 4.094 vs 4.084 | 224,161 |
| Maple | 1 | Medium vertical grey-brown ridges, fine grain | 33.81 / 118.61 / 76.95 | x 4.117 vs 4.762; y 3.941 vs 4.053 | 164,932 |
| Conifer | 2 | Scaly/flaky brown-grey plates with dark cracks, reddish flakes | 12.45 / 109.96 / 67.64 | x 4.290 vs 4.602; y 3.854 vs 4.137 | 194,232 |
| Pine | 3 | Reddish plates with dark fissures, grey weathering in cracks | 40.58 / 137.04 / 92.02 | x 3.601 vs 3.969; y 3.687 vs 4.090 | 229,788 |
| Columnar/poplar | 4 | Smooth pale grey-brown, vertical streaks + wrapped lenticels | 78.36 / 160.31 / 141.14 | x 3.092 vs 2.879; y 2.962 vs 2.770 | 145,508 |
| Bare/dead | 5 | Weathered grey furrows with pale exposed wood streaks | 33.56 / 153.65 / 97.70 | x 5.104 vs 4.872; y 5.240 vs 5.068 | 186,980 |

Bark memory: 6 × 524,288 = 3,145,728 bytes. **Total texture memory: 18,874,368
bytes = 18.0 MiB** (6 leaf atlases 15.0 MiB + 6 barks 3.0 MiB). `texture_memory_total()`
returns this exact value. A consumer need only upload the atlases of the
species it draws (per-species: leaf atlas + bark).

### Drawing textures for gpu3d v0.10.0 (named consumer recipe)

1. Build the atlases you need with `leaf_atlas(kind)` / `bark_texture(kind)`,
   and upload them: **RGBA8 sRGB** for both (`ctx.texture(rgba, w, h, true)` for
   leaf atlases — the mesh sampler clamps; `ctx.texture_wrapped(rgba, w, h,
   true)` for bark so vertical repeats tile).
2. Draw the **bark mesh** first (`TreeParts.bark` or `FoliageBatch.bark[bark_key]`):
   opaque lit mesh, `MeshOpts.albedo = .Some(bark_tex)`, `cull_back = true`
   (default), `tint` `[1,1,1]` (bark colour is baked in the texture).
3. Draw the **card meshes** with the cutout material:

   ```blood
   let o = gpu3d.MeshOpts.default()
   o.albedo = .Some(leaf_atlas_tex)     // RGBA8 sRGB upload
   o.alpha_test = true                   // discard sampled alpha < cutoff
   o.alpha_cutoff = 0.5                  // valid [0,1]
   o.double_sided = true                 // cull none + back-face normal flip
   o.tint = flora.card_shade_tint(band)  // per shade band 0..3
   o.receive_shadow = true
   rt.draw_mesh(card_mesh, cam, o)
   ```
4. Shadows: the same card `MeshOpts` (with `cast_shadow = true`) in
   `ShadowMap.draw_mesh` gives cutout shadows; `draw_mesh_depth` gives matching
   cutout depth in the AO pre-pass (gpu3d v0.10.0 handles both from
   `alpha_test`/`alpha_cutoff`/`double_sided`/`albedo`).
5. Far LOD (`TreeParts.slots` / `FoliageBatch.slots`) is tint-only geometry:
   draw with `MeshOpts.tint = slot_tint(slot)` on white albedo (no atlas).
6. Choose atlases with `textures_for(species)` → `{ leaf_atlas, bark,
   card_shades }`; `card_shades == 0` means bark only (bare tree).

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

### Near recipes (LOD_NEAR = 0, textured)

Every arborescent near tree is a bark mesh (5-ring flared trunk from y = −0.10,
bark root skirt + 4–5 buttress roots dipping ~0.15 m below y = 0, 1–3 burls,
5-sided/4-sided/3-sided bark limbs with collars, secondaries and tertiary
twigs) plus leaf cards placed at limb/secondary/twig tips, along limb spans,
at crown-axis bridge points and in a crown-envelope fill (all anchored to
recorded branch points; `tree_anchor_stats` reports `stray == 0`).

- **Broadleaf (oak)**: oak-lobed cards at twin scale (0.30–0.46 × `crown_r`,
  crossed pairs), 5–6 limbs + secondaries + tertiary twigs + 8–10 leader
  spurs + dome shell fill; card count ≈ 355 pairs on seed 101 (1,420 card
  tris).
- **Maple**: palmate cards (0.32–0.50 × `crown_r`), 6–7 steep scaffolds +
  secondaries + twigs + dome shell; ≈ 473 pairs on seed 329.
- **Conifer (fir/spruce)**: whorled wood limbs with 5–7 boughs per whorl;
  V-pair bough cards (0.32–0.60 × `crown_r`), extra whorl-skirt and crown
  shell cards; dense dark interior, lighter tips; ≈ 558 pairs on seed 158.
- **Pine**: tall clear trunk (52–72 % of height) with burls + broken stub;
  5–7 high whorls, 3–4 ascending limbs with secondaries; tufted needle-tuft
  cards + crown shell; ≈ 365 pairs on seed 386.
- **Columnar**: 3 sub-profiles (pyramidal poplar / slender cypress / bushy
  column), 6–9 tiers of bark limbs + secondary/tertiary twigs; ovate cards
  (0.38–0.58 × `crown_r` × v_scale) + conical spire shell; ≈ 335 pairs on
  seed 272.
- **Shrub**: twiggy / mound / upright stems + twigs, small-leaf cards
  (0.38–0.58 × `crown_r`), low skirt fill; ≈ 101 pairs on seed 215.
- **Bare/dead**: bark mesh only (trunk, 4–6 limbs, secondaries, tertiary
  twigs, forked twigs, leader); zero cards on near and mid.

Health thins cards (shell and fill points gated by `health`, fill clusters
gated by `0.45 + 0.55 * health` etc.); limb/spur counts scale with health and
`branch_density`.

### Mid LOD (LOD_MID = 1, textured)

Same bark architecture with fewer rings/sides (trunk 7 sides, 6-sided root
skirt, 3–4 buttresses) and simplified limbs/secondaries; fewer, larger cards
(`size_k = 1.45`). Per-species ranges over 24 seeds: broadleaf 458–554,
conifer 462–582, shrub 118–160, columnar 389–521, maple 506–602, pine
754–994, bare 268–292 tris. Mid vs near bbox over 128 seeds: height ratio
0.90–1.34 (broadleaf 0.91–1.06), width ratio 0.46–1.45.

### Far LOD (LOD_FAR = 2, tint-only silhouette)

`build_far` (unchanged from v0.3.0): 36–50 tris per instance in `slots`
(3-ring lean-offset crown `lod_tree3` sides 6/7 in one shade slot + 8-tri bark
trunk prism; conifer 44, shrub 36 via `lod_mound2` sides 9, bare 44 all in
`SLOT_BARK_TRUNK`). `bark` and `cards` are empty. Far vs near bbox over 128
seeds: height ratio 0.71–1.03, width ratio 0.46–1.32.

### TreeParts

`pub struct TreeParts { pub slots: Vec<MeshBuf>, pub bark: MeshBuf, pub cards:
CardMesh, pub species: u64, pub seed: u64, pub lod: u64, pub params:
TreeParams }` — `slots` always length `SLOT_COUNT`.

- `build_tree(species, seed, lod) -> TreeParts` — v4 textured build: near =
  `bark` + full `cards`; mid = simplified `bark` + fewer/larger `cards`; far =
  silhouette in `slots` (empty bark/cards). Unknown species → broadleaf; any
  LOD other than MID/FAR builds near.
- `build_tree_legacy(species, seed, lod) -> TreeParts` — v0.3.0 opaque
  10-slot geometry (bark/cards empty), kept verbatim.
- `tree_parts_empty() -> TreeParts` — 10 empty slots, empty bark/cards,
  broadleaf seed-0 params.
- `tree_parts_tris(tp) -> u64` (slots + bark + cards),
  `tree_parts_verts(tp) -> u64`, `tree_parts_slot_tris(tp, slot) -> u64`,
  `tree_parts_bark_tris(tp) -> u64`, `tree_parts_card_tris(tp) -> u64`,
  `tree_parts_card_quads(tp) -> u64` (`card_tris / 2`),
  `tree_parts_bounds(tp) -> Bounds` (hull of non-empty slots/bark/cards;
  all empty → zero bounds).

### Anchor stats

- `ANCHOR_TOL_FRAC = 0.45`; `@derive(Copy) pub struct AnchorStats { pub
  clusters: u64, pub branch_points: u64, pub max_dist: f64, pub stray: u64 }`
- `tree_anchor_stats(species, seed) -> AnchorStats` — v4 near recipe: every
  card centre must lie within `crown_r * ANCHOR_TOL_FRAC` of a recorded
  branch/wood anchor point. Measured over 128-seed sweeps: `stray == 0` for all
  species and seeds; worst `max_dist / crown_r`: broadleaf 0.326, conifer
  0.228, shrub 0.261, columnar 0.225, maple 0.242, pine 0.223; bare has
  `clusters == 0`, `max_dist == 0`, `stray == 0`.
- `tree_anchor_stats_v4` is the v4 implementation; `tree_anchor_stats_legacy`
  runs the v0.3 cluster tracker on the legacy recipe.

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

### Budgets and measured counts (v4)

24-seed test window (`seed = 1000 + i*37 + species*11`, i = 0..24) and
128-seed dev sweep of the same formula:

| Species | Near 24-seed | Near 128-seed | Near budget (tests) | Mid 24-seed / 128-seed | Mid budget | Far tris |
| --- | --- | --- | --- | --- | --- | --- |
| broadleaf (0) | 1866–3202 | 1866–3208 | 1600–4000 | 458–554 / 439–554 | 350–800 | 50 |
| conifer (1) | 2152–4002 | 1864–4002 | 1600–4500 | 462–582 / 462–582 | 350–800 | 44 |
| shrub (2) | 544–824 | 524–832 | 400–1000 | 118–160 / 118–160 | 80–220 | 36 |
| columnar (3) | 1763–2507 | 1753–2663 | 1500–3200 | 389–521 / 389–521 | 350–800 | 50 |
| maple (4) | 2190–3472 | 2190–3610 | 1800–4200 | 506–602 / 490–602 | 350–800 | 50 |
| pine (5) | 2278–3504 | 2250–3690 | 1800–4500 | 754–994 / 754–994 | 650–1100 | 50 |
| bare (6) | 1086–1702 | 814–1712 | 700–2000 | 268–292 / 268–292 | 200–350 | 44 |

Card counts (card tris / 4 = crossed pairs; mid conifer boughs are single
quads): broadleaf card tris 1132–2080 (283–520 pairs); conifer 1340–2944
(335–736); shrub 324–640 (81–160); columnar 964–1484 (241–371); maple
1276–2196 (319–549); pine 1048–1788 (262–447); bare 0. Bark tris: broadleaf
697–1154, conifer 524–1074, shrub 164–248, columnar 769–1187, maple 896–1452,
pine 1202–1902, bare 814–1712.

The v4 budgets are lower than v0.3.0 (2.2k–4.0k near tris vs 3.6k–6.8k)
because cards + bark replace mass lobes + leaf blades; the visual density
comes from textured cards.

Batches (measured, same seeds as `tests/fixtures/flora_v4_measured.json`):

- **120-tree mixed 3-LOD batch** (20 near + 50 mid + 50 far cycling the 7
  species): **71,439 tris** (near 45,203, mid 23,918, far 2,318), 182,401
  vertices, **32 draw groups** (6 bark kinds + 19 non-empty card groups + 7
  far slots; ≤ 150k tris).
- 20-tree in-scene near-only mixed batch (the render sheet's grid): 44,639
  tris, 108,193 verts, 26 draw groups.
- 120 near-only mixed trees: **258,890 tris**, 631,914 verts, 30 draw groups.
- Legacy 120-tree mixed batch (`TreeBatch`): 114,797 tris, 344,391 verts,
  10 slots.

Draw-group note: a textured scene's draw count is one per non-empty bark kind
plus one per non-empty `(leaf atlas, shade band)` (max 6 × 4 = 24) plus far
tint slots (≤ 10). A single-species scene is ≤ 5 draws (1 bark + 4 bands);
the far-only path stays within the 10 tint slots. The spec's "≤ ~10 draw
groups" is met for single-species and far-only; the fully mixed 3-LOD batch
uses 32 groups because each species atlas × 4 shade bands is a separate texture
+ tint draw (documented in Limits / KI-10).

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

Any 3D terrain/landscape or simulation app needing procedural trees: upload
the atlas/bark RGBA8 textures once, draw bark meshes opaque and leaf cards with
the cutout material (`alpha_test`, `alpha_cutoff`, `double_sided`, `albedo`,
`tint = card_shade_tint(band)`), batch with `FoliageBatch` per texture + shade
band. `flora` contains no sky/app vocabulary; the Skies Above ground-pass and
the scratch review renderer (`~/.hermes/cache/scratch/wave8-flora-v4`) are two
instances of this generic consumer pattern.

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

From the library directory:

```sh
blood check .
blood test .          # 32 tests: RNG/hash/tint/species/params/variation/
                      # silhouette references, atlas alpha/coverage/colour/
                      # determinism, bark tileability/luminance, PNG fixture
                      # hashes, draw spec + shade bands, per-species card UVs/
                      # bands/crown normals, band extraction + append_xf_band,
                      # determinism/topology for 3 LODs × 7 species, legacy
                      # 10-slot builder, bare bark-only, budgets, LOD bbox
                      # family, anchor stats, columnar/maple/pine/bare
                      # variants, bark + legacy primitives, far slot model,
                      # sanity/empty, legacy + v4 measured fixtures, batch,
                      # foliage batch, 4-arg LOD helper, append_xf, bounds
```

Fixtures in `tests/fixtures/`:

- `atlas_<name>.png` (6 PNG leaf atlases) and `bark_<name>.png` (6 PNG bark
  textures) — committed PNGs, byte-identical to `leaf_atlas_png` /
  `bark_png` output.
- `flora_textures.tsv` — per atlas: id, name, w, h, tiles, raw bytes, PNG
  bytes, PNG SHA-256, coverage permille min/avg/max, corner alpha max,
  interior opaque / green counts, avg RGB.
- `flora_bark.tsv` — per bark: id, name, w, h, bytes, PNG bytes, SHA-256,
  luma min/max/mean, seam vs inner |ΔL| both axes, opaque px.
- `flora_v4_measured.json` — 14 v4 geometry cases (near/mid/far tris, verts,
  bark/cards/bands, bounds), 7 species 24-seed stats, 120-tree mixed 3-LOD
  batch, near-only 120, anchor stats per species.
- `flora_measured.json` + `flora_reference.json` — unchanged v0.3.0 legacy
  fixtures (legacy geometry + Python reference for params/RNG/tints).

Regenerate all v0.4.0 fixtures from the repo root with:

```sh
blood run --release flora.main     # examples/gen_fixtures.blood
```

Verify from a fresh workspace copy with caches excluded: rsync the workspace
without `.git`/`.blood`, then `cd ws/flora && blood check . &&
BLOOD_NO_VERDICT_CACHE=1 blood test .` (all 32 executed).

## Limits (see `docs/known-issues.md`)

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
