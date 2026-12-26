# flora

Use when you need deterministic procedural vegetation geometry — detailed
stylized low-poly broadleaf, conifer, shrub and columnar trees with seeded
per-instance variation, near/far LOD, an 8-slot tint table and per-slot batch
merging — emitted as neutral mesh buffers for any 3D renderer.

Status: **v0.2.0** (Blood 0.0.19). Pure library: no `needs`, no failures, no
I/O, no GPU dependency. Single dependency `geom` (`Dep { name: "geom" }`).
No app/sky vocabulary.

v0.2.0 is the detail/realism pass after the v0.1.0 render review: non-planar
conifer boughs with droop/twist/sub-fronds and visible supporting limbs,
layered columnar crowns with 3 sub-profiles and flared trunks, multi-scale
broadleaf lobes anchored to visible secondary branches plus root collar, and
readable twiggy/mound/upright shrubs with visible stems. Public API names are
unchanged; `TreeParams` gained no fields; `ANCHOR_TOL_FRAC`, `AnchorStats` and
`tree_anchor_stats` are additive.

## Contract

Everything lives in `namespace flora`. Output is metres, +y up, local base at
origin (ground y = 0). All triangles are flat-shaded with unit normals,
outward winding forced by an outward hint, and UV `[0, 0]` (tint-only solids).
Recipe output is byte-deterministic for `(species, seed, lod)`; fixtures pin
the v0.2.0 geometry.

### Constants

| Item | Value | Meaning |
| --- | --- | --- |
| `SPECIES_BROADLEAF` / `SPECIES_CONIFER` / `SPECIES_SHRUB` / `SPECIES_COLUMNAR` | 0..3 | Species ids; unknown ids clamp to broadleaf. |
| `SPECIES_COUNT` | 4 | Number of species presets. |
| `LOD_NEAR` / `LOD_FAR` | 0 / 1 | Detailed mesh / single-slot silhouette. |
| `SLOT_BARK_TRUNK` | 0 | Trunk bark tint slot. |
| `SLOT_BARK_BRANCH` | 1 | Limb/branch bark tint slot. |
| `SLOT_FOLIAGE_DARK` | 2 | Darkest foliage shade. |
| `SLOT_FOLIAGE_BASE` | 5 | Base foliage mid tone (`#4d6140`). |
| `SLOT_FOLIAGE_LIGHT` | 7 | Sunlit foliage top shade. |
| `SLOT_COUNT` | 8 | Total tint slots (≤ 8 draws per batch). |
| `ANCHOR_TOL_FRAC` | 0.45 | Stray-cluster tolerance as a fraction of `crown_r` (see `tree_anchor_stats`). |
| `TAU` | 6.283185307179586 | Full turn (radians). |

### Deterministic RNG and seed helpers

`@derive(Copy) pub struct Rng { pub state: u64 }` — SplitMix64 stream state;
`mut` receivers advance the caller's binding.

- `rng_new(seed: u64) -> Rng`
- `rng_next(mut r: Rng) -> u64` — next SplitMix64 output.
- `rng_unit(mut r: Rng) -> f64` — uniform `[0, 1)` from the top 53 bits.
- `rng_signed(mut r: Rng) -> f64` — uniform `[-1, 1)`.
- `hash_u(a: u64, b: u64, c: u64) -> u64` — SplitMix64 mixer of three u64s.
- `seed_mix(a: u64, b: u64) -> u64` — `hash_u(a, b, 0x243F6A8885A308D3)`.
- `hash_unit(a: u64, b: u64, c: u64) -> f64` — u64 hash mapped to `[0, 1)`.

### Tint slots

`slot_tint(slot: u64) -> [f32; 3]` returns **linear-light** RGB multipliers
(sRGB hex converted with IEC 61966-2-1). Slots past 7 clamp to slot 7. Use as
a per-draw `MeshOpts.tint` on white/untextured geometry (one draw per
non-empty slot).

| Slot | Hex | Linear RGB (f32) | Role |
| --- | --- | --- | --- |
| 0 | `#4a4238` | 0.0685, 0.0545, 0.0395 | bark trunk |
| 1 | `#5d5241` | 0.1095, 0.0844, 0.0529 | bark branch |
| 2 | `#2e3c28` | 0.0273, 0.0452, 0.0212 | foliage darkest |
| 3 | `#38472f` | 0.0395, 0.0630, 0.0284 | foliage dark |
| 4 | `#425236` | 0.0545, 0.0844, 0.0369 | foliage mid-dark |
| 5 | `#4d6140` | 0.0742, 0.1195, 0.0513 | foliage base |
| 6 | `#5a6e46` | 0.1022, 0.1559, 0.0612 | foliage mid-light |
| 7 | `#6b804f` | 0.1470, 0.2159, 0.0782 | foliage sunlit top |

(Exact linear values are asserted against `tests/fixtures/flora_reference.json`;
the table is rounded to 4 decimals for display.)

`shade_slot(v: f64) -> u64` maps a shade value to a foliage slot `2..=7` in
six equal bands (`v < 1/6` → 2 … `v ≥ 5/6` → 7); values clamp to `[0, 1]` and
NaN maps to slot 2.

### Species presets and instance parameters

`pub struct SpeciesSpec { pub species, height_min, height_span, height_exp,
trunk_frac_min, trunk_frac_span, trunk_r_frac_min, trunk_r_frac_span,
crown_r_frac_min, crown_r_frac_span, lean_max, flare, sides: ... }`
(`species`/`sides` u64, rest f64). `species_spec(species: u64) -> SpeciesSpec`
returns the preset (unknown ids return broadleaf's).

| Parameter | broadleaf | conifer | shrub | columnar |
| --- | --- | --- | --- | --- |
| height (m) | `8 + u^1.35 * 10` | `10 + u^1.2 * 8` | variant ranges 0.62–2.2 | `7 + u^1.2 * 8` |
| trunk_h | `h * (0.30 + 0.12 u)` (×0.92 sapling) | `h * 0.97` | 0 | `h * (0.24 + 0.09 u)` |
| trunk_r | `h * (0.016 + 0.007 u)` | `h * (0.013 + 0.005 u)` | 0 | `h * (0.014 + 0.005 u)` |
| crown_r | `h * (0.24 + 0.09 u)` (×1.18 sapling) | `h * (0.17 + 0.06 u)` (×1.18) | `h * (0.62 + 0.30 u)` | `h * (0.10 + 0.04 u)` (×1.18) |
| crown_h | `h - trunk_h` | `h * (0.76 + 0.10 (1-u2))` | `h` | `h - trunk_h` |
| lean max | 5.0° (`0.0875`) | 3.49° (`0.061`) | 0.97° (`0.017`) | 2.98° (`0.052`) |
| trunk sides / flare / roots | 9 / 1.88 / 4 (+4 buttress roots) | 9 / 1.55 / 3 | — | 8 / 1.80 / 3 (+3 buttress roots) |
| tiers / limbs / whorls / stems | 5–6 primary limbs | 9–13 whorls | 5–6 stems (twiggy/upright) | per sub-profile: 6–7 / 8–9 / 6–7 crown tiers |
| lobes (secondaries/stems) | 2–3 (mature +1 secondary per limb) | 5–6 (bough base) | 5–6 | 2–3 |
| variant (sub-form) | 0 round / 1 spreading | 0 fir / 1 drooping | 0 twiggy / 1 mound / 2 upright | 0 pyramidal poplar / 1 slender cypress spire / 2 bushy column |
| near tris (measured 24-seed window) | 1912–3406 | 1892–2778 | 386–696 | 1530–2680 |
| near tris (128-seed dev sweep) | 1912–3462 | 1770–2778 | 372–740 | 1530–2680 |
| budget bounds (tests) | 1800–3600 | 1400–2800 | 350–800 | 1400–2800 |
| far LOD tris / slots | 36 / 1 | 36 / 1 | 24 / 1 | 36 / 1 |

Shrub height ranges by variant: mound (variant 1) `0.62 + u^1.10 * 0.78`
(0.62–1.40 m); twiggy (variant 0) `0.85 + u^1.15 * 0.95` (0.85–1.80 m);
upright (variant 2) `1.0 + u^1.15 * 1.20` (1.00–2.20 m). Columnar `variant` is
drawn from `u15` (`< 0.30` → 0, `< 0.62` → 1, else 2); `tiers` is `6–7` for
variants 0/2 and `8–9` for variant 1.

`pub struct TreeParams { pub species, seed, height, trunk_h, trunk_r, crown_r,
crown_h, lean_x, lean_z, yaw, shade, tiers, lobes, variant, crown_ox,
crown_oz, crown_skew, branch_spread, lobe_density: ... , pub sapling: bool }`
(u64 fields `species`, `seed`, `tiers`, `lobes`, `variant`; rest f64). Same
field set as v0.1.0.

`tree_params(species: u64, seed: u64) -> TreeParams` draws 16 splitmix64 units
from `seed_mix(seed, species + 1)` and derives: height, trunk_h, trunk_r,
crown_r, crown_h, lean vector (`|lean| ≤ lean_max * height`, i.e. 0–5°),
seeded yaw, foliage `shade` bias 0..1, tier/limb/whorl count, secondary/stem
`lobes`, sub-form `variant`, crown asymmetry offset `(crown_ox, crown_oz)`
(broadleaf `0.08–0.38 × crown_r`, others `0.10–0.30 × crown_r`), `crown_skew`
in −1..1, `branch_spread` 0..1, `lobe_density` 0..1 and the `sapling` flag
(trees only: `u14 < 0.16` → 56 % height, 18 % wider crown, 0.92 fork
fraction). `trunk_h` is the bole height for broadleaf/columnar, the near-apex
trunk length for conifer (0.97 h), and 0 for shrubs; `crown_h` is the crown
vertical extent.

### Mesh buffers and primitives

`pub struct MeshBuf { pub positions: Vec<f32>, pub normals: Vec<f32>,
pub uvs: Vec<f32>, pub indices: Vec<u32> }` — packed flat-shaded triangles.

- `mesh_new() -> MeshBuf`, `mesh_tris(m) -> u64`, `mesh_verts(m) -> u64`
- `@derive(Copy) pub struct Bounds { pub min_x, pub min_y, pub min_z, pub max_x,
  pub max_y, pub max_z: f64 }`; `Bounds.empty() -> Bounds`, `Bounds.union(a, b)
  -> Bounds`, `mesh_bounds(m) -> Bounds` (empty mesh → zero bounds).

Builder methods (all `mut m: MeshBuf` receivers, deterministic `mut rng: Rng`
where randomness is needed):

| Method | Shape and tri cost |
| --- | --- |
| `MeshBuf.vertex(x,y,z, nx,ny,nz, u,v) -> u32` | append one vertex. |
| `MeshBuf.flat_tri(a,b,c, n, ua,ub,uc)` | one flat triangle. |
| `MeshBuf.oriented_tri(a,b,c, desired, ua,ub,uc)` | flat triangle oriented toward `desired`; zero-area skipped. |
| `MeshBuf.quad(p0..p3, desired, u0..u3)` | two oriented flat triangles. |
| `MeshBuf.append_xf(src, c, s, tx,ty,tz, scale)` | merge `src` rotated by yaw `(c,s)`, scaled, translated; indices rebased. |
| `MeshBuf.prism(a, b, r0, r1, sides, flare, rng, jitter)` | tapered branch prism (2 rings, 3 with `flare > 1.001`); `2 * sides` tris (or `4 * sides`). |
| `MeshBuf.trunk_prism(base, top, r_base, r_top, sides, flare, roots, rng, jitter)` | 5-ring horizontal-ring trunk with base flare and `roots` angular root ridges; `8 * sides` tris (72 at sides 9). |
| `MeshBuf.blob(center, rx, ry, rz, yaw, sides, rng)` | irregular faceted foliage clump (jittered equator + apexes); `2 * sides` tris (8/10/12 for 4/5/6). |
| `MeshBuf.bough(hub, az, len, width, thick, drop, rng)` | legacy v0.1.0 conifer drooping branch wedge (3 diamond rings + tip cap); 18 tris. Kept for API compatibility. |
| `MeshBuf.frond(root, dir, len, width, thick, droop, twist, rings, rng)` | non-planar drooping 4-sided diamond-section spray along `dir` with progressive roll `twist`, tip sag `droop`, per-ring zigzag and jitter; `rings` 2 → 10 tris, 3 → 18 tris. |
| `MeshBuf.bough_spray(hub, az, pitch, len, width, thick, drop, twist, n_sub, rng)` | conifer bough: 3-ring drooping spine frond starting at `pitch` plus `n_sub` splayed 2-ring sub-fronds (lateral, rolled, drooping); `18 + 10 * n_sub` tris. |
| `MeshBuf.lod_tree3(y0,r0, y1,r1, y2,r2, y_apex, sides, rot, lx,lz, height)` | lean-offset 3-ring far tree silhouette + apex fan + base cap; `6 * sides` tris (36 at 6). |
| `MeshBuf.lod_mound2(y0,r0, y1,r1, y_apex, sides, rot)` | 2-ring far shrub mound + apex + base cap; `4 * sides` tris (24 at 6). |

### Near recipes

- **Broadleaf** (`build_tree(SPECIES_BROADLEAF, …)`): 9-sided, 5-ring flared
  trunk (flare 1.88 mature / 1.62 sapling, 4 root ridges) with 3–4 short
  radial root-collar buttress prisms (slot 0); 5–6 curved 5-sided primary
  limbs attached from the lower bole (0.58→0.98 `trunk_h` + crown) through a
  two-segment leader, elevation flattened toward the crown top; each limb
  spurs 2–3 curved 4-sided secondaries (mature trees +1) with 2–3 three-sided
  twigs per secondary, thicker secondary/twig wood and alternating
  mid-secondary clumps so branch structure shows through the crown (slot 1).
  Foliage is multi-scale: 5 six-sided large core lobes per limb (0.13–0.27
  `crown_r`), 5-sided medium lobes at secondary tips/midpoints (0.10–0.18),
  4-sided small outer twig clusters (0.065–0.118), plus a leader column with
  9 sparse lateral spurs (medium + small + occasional core) and an apex tuft.
  Crown asymmetry: limbs toward `crown_skew`/offset side are longer, a limb on
  the sparse side is shortened (branch-loss gap), leader spurs thin on the
  sparse side. A budget-aware secondary cap and leader trim keep the near mesh
  inside 1800–3600 tris. Foliage slots 2..7 by height + instance `shade`.
- **Conifer** (`SPECIES_CONIFER`): 9-sided flared trunk with 3 root ridges
  (slot 0); 9–13 irregular whorls (curved rise + ±0.42 whorl jitter + 22 %
  paired whorls, ±0.10-span hub height jitter), one deterministic branch-loss
  gap tier, per-whorl radius/mass asymmetry (20 % sparse whorls, skew term),
  bottom tier shortened (×0.78), 4–7 boughs per whorl (skips at gap/sparse
  tiers). Each bough is a `bough_spray`: per-bough droop 10–35°, downward
  start pitch, ±0.5–1.1 rad roll twist, 1–2 lateral sub-fronds, rounded
  (thicker) diamond section; the inner 30–42 % of every bough below t = 0.78
  (and the gap tier) is a bare 3-sided wood limb from the trunk (slot 1) so
  limbs are visible between sprays. Apex: 2 splayed sprays + 3 upward leader
  fronds rooted along the trunk tip + an irregular tuft overlapping the top
  whorl. Budget-aware bough cap (running tris) holds 1400–2800 tris.
- **Shrub** (`SPECIES_SHRUB`): variant 0 twiggy bush — 5–6 curved 4-sided
  stems, 2–3 twigs each with mid-twig clusters, stem-tip medium/small pairs
  and 3 low basal twig tufts (visible twiggy skeleton); variant 1 mound —
  6–8 stems radiating into a multi-scale dome (large 6-sided core lobes at
  stem tops, medium 5-sided mid-stem lobes, small 4-sided outer edge clusters,
  alternating low skirt clusters, visible twigs poking through); variant 2
  upright — 5–6 upright stems with 5 vertical 4/5-sided clusters each
  (starting at 0.32 along the stem so the base stays visible), visible twigs
  with small outer clusters and an apex cluster. Stems/twigs use slots 0/1.
- **Columnar** (`SPECIES_COLUMNAR`): 8-sided strongly flared trunk (flare
  1.80, 3 root ridges) with 3 buttress root prisms and a two-segment central
  leader through the crown (slot 1). 3 sub-profiles by `variant`: 0
  pyramidal poplar (6–7 tiers, radius falloff 0.84/t^0.95), 1 slender cypress
  spire (8–9 tiers, 0.72 scale, steeper falloff, steeper limbs), 2 bushy
  column (6–7 tiers, 1.14 scale, fuller low shoulders). Each tier has a
  vertically elongated 6-sided axis core (bottom tier core shortened so no
  pendant below the crown), 2–3 steep 4-sided limbs with 2–3 secondaries and
  clustered foliage: large 6-sided core lobe at the limb end, 5-sided medium
  lobe on the limb mid, small 4-sided outer clusters + drooping companions at
  secondary tips; one deterministic gap tier shrinks the core and shortens the
  limbs so the leader/branches and trunk show through; tier radii carry
  shoulder modulation and skew. Budget-aware limb cap holds 1400–2800 tris,
  and a 5-sided apex spire cluster caps the leader.

### Anchor stats

- `pub const ANCHOR_TOL_FRAC: f64 = 0.45`
- `pub struct AnchorStats { pub clusters: u64, pub branch_points: u64,
  pub max_dist: f64, pub stray: u64 }`
- `tree_anchor_stats(species: u64, seed: u64) -> AnchorStats` — re-runs the
  near recipe with an internal tracker that records every foliage cluster
  centre (blob/lobe/ellipsoid centres, bough spine points) and every wood
  anchor point (limb/secondary/twig prism ends and bend points, bough roots /
  spine points, trunk-top points), then measures the nearest-anchor distance
  for each cluster. `stray` counts clusters farther than
  `crown_r * ANCHOR_TOL_FRAC` from any anchor point. Unknown species falls
  back to broadleaf; the far LOD is not tracked. Measured over 128-seed
  sweeps: `stray == 0` for all species and seeds; the largest
  cluster-to-anchor distance is ≤ 0.40 × `crown_r` (broadleaf ≤ 0.16,
  conifer ≤ 0.40, shrub ≤ 0.24, columnar ≤ 0.33).

### TreeParts

`pub struct TreeParts { pub slots: Vec<MeshBuf>, pub species: u64, pub seed:
u64, pub lod: u64, pub params: TreeParams }` — 8 slot buffers, always length
`SLOT_COUNT`.

- `build_tree(species: u64, seed: u64, lod: u64) -> TreeParts` — near mesh
  (`lod != LOD_FAR`) spread across all 8 slots, or far silhouette in one
  foliage slot (`LOD_FAR`). Unknown species → broadleaf. Pure and total.
- `tree_parts_empty() -> TreeParts` — 8 empty slots and broadleaf seed-0
  params.
- `tree_parts_tris(tp) -> u64`, `tree_parts_verts(tp) -> u64`,
  `tree_parts_slot_tris(tp, slot) -> u64` (out of range → 0),
  `tree_parts_bounds(tp) -> Bounds` (hull of non-empty slots; all empty →
  zero bounds).

### TreeBatch

`pub struct TreeBatch { pub slots: Vec<MeshBuf>, pub count: u64, pub
near_count: u64, pub far_count: u64, pub near_tris: u64, pub far_tris: u64 }`
— one merged mesh per tint slot (single draw per non-empty slot, ≤ 8 draws).

- `tree_batch_new() -> TreeBatch`
- `tree_batch_add(mut b: TreeBatch, species, seed, lod, x, z, scale)` —
  builds the instance and merges all slots at `(x, 0, z)` with a seeded yaw
  `hash_unit(seed, 0x59A7, 1) * TAU` and uniform `scale`; accumulates counts
  and near/far triangle totals.
- `tree_batch_tris(b) -> u64`, `tree_batch_verts(b) -> u64`,
  `tree_batch_slot_tris(b, slot) -> u64`, `tree_batch_bounds(b) -> Bounds`.

Measured 120-tree mixed batch (72 near: 18 each broadleaf + conifer + shrub +
columnar; 48 far cycling the 4 species): **142,138 tris** (near 140,554, far
1,584), 426,414 vertices, 8 non-empty slots (≤ 8 draws) — inside the ≤
200,000-triangle / 8-draw budget.

### LOD helper

`lod_for_distance(dist: f64, full_dist: f64, far_dist: f64) -> Option<u64>`:
`Some(LOD_NEAR)` when `dist <= full_dist`, else `Some(LOD_FAR)` when
`dist <= far_dist`, else `None` (cull). NaN → `None`. Negative distances are
near.

### Guarantees

- **Deterministic and pure.** No clocks, randomness, I/O or services; the same
  `(species, seed, lod)` produces identical position/normal/uv/index buffers
  (asserted bitwise in tests).
- **Valid topology.** Positions/normals/uvs finite; normals unit length;
  no degenerate triangles; all indices in range; triangle winding agrees with
  each flat normal; every triangle has its own 3 vertices (flat shading).
- **No NaN on normal inputs.** Unknown species, out-of-range LOD/slot ids and
  empty buffers have documented safe behaviour.
- **Budgets.** Near tris per species inside the documented budget ranges
  (broadleaf 1800–3600, conifer 1400–2800, shrub 350–800, columnar 1400–2800
  on the 24-seed test window; 128-seed sweeps stay inside as measured above);
  far LOD 24–36 tris in one slot; mixed 120-tree batch ≤ 200k tris, ≤ 8 slots.
- **Anchored clusters.** Every near-mesh foliage cluster centre lies within
  `ANCHOR_TOL_FRAC * crown_r` of a recorded branch/stem anchor point
  (`tree_anchor_stats` asserts `stray == 0`).
- **Bounds.** Base at y = 0; root buttresses, root ridges and shrub clumps may
  dip slightly below the ground plane (observed minimum ≈ −0.42 m, asserted >
  −0.8).

## Non-goals

- No rendering, GPU, texture, alpha-card/leaf-image or shader code (use
  `gpu3d` or any other renderer with `MeshBuf` + `slot_tint`).
- No world placement/scatter, collision avoidance, wind/animation, growth
  simulation or species ecology.
- No per-vertex colours, UV atlases, LOD switching policy beyond
  `lod_for_distance`, or billboards.
- No guarantee that future recipe tweaks preserve v0.2.0 byte output; the
  fixtures pin this version only.

## Named second consumers

Any 3D terrain/landscape scene: map/trail/terrain apps that need roadside or
forest tree props, or Godot-like demo scenes that batch per tint slot and
draw with `slot_tint`. `flora` contains no sky/app vocabulary; the Skies Above
ground-pass integration is one instance of this generic consumer pattern.

## Example

```blood
// Build one tree and inspect it.
let tp = flora.build_tree(flora.SPECIES_BROADLEAF, 101u64, flora.LOD_NEAR)
let tris = flora.tree_parts_tris(tp)
let b = flora.tree_parts_bounds(tp)
let anc = flora.tree_anchor_stats(flora.SPECIES_BROADLEAF, 101u64)
// anc.stray == 0: every foliage cluster is anchored to a branch point.

// Batch 120 trees: one merged mesh per tint slot, one draw per slot.
let batch = flora.tree_batch_new()
let i = 0u64
while i < 18u64 {
    let seed = 5000u64 + i * 131u64
    let x = -80.0 + i.to_f64() * 8.7
    flora.tree_batch_add(mut batch, flora.SPECIES_BROADLEAF, seed, flora.LOD_NEAR, x, 20.0, 1.0)
    flora.tree_batch_add(mut batch, flora.SPECIES_CONIFER, seed + 17u64, flora.LOD_NEAR, x, 50.0, 1.0)
    flora.tree_batch_add(mut batch, flora.SPECIES_SHRUB, seed + 33u64, flora.LOD_NEAR, x, 80.0, 1.0)
    flora.tree_batch_add(mut batch, flora.SPECIES_COLUMNAR, seed + 47u64, flora.LOD_NEAR, x + 4.0, 110.0, 1.0)
    i += 1u64
}
// Per slot: draw batch.slots[s] with tint flora.slot_tint(s) (skip empty slots).
// Pick LOD by distance:
let lod = flora.lod_for_distance(35.0, 40.0, 180.0) // .Some(flora.LOD_NEAR)
```

## Testing

From the library directory:

```sh
blood check .
blood test .          # 19 tests: RNG/hash/tint/species/params fixtures,
                      # determinism, topology/normals/winding, budgets,
                      # 24-seed variation stats, silhouettes, anchor stats,
                      # columnar sub-profiles, far-slot LOD, measured geometry
                      # fixture, 120-tree batch, LOD helper, append_xf/bounds
```

Fixtures: `tests/fixtures/flora_reference.json` (independent Python stdlib
reference), `tests/fixtures/flora_measured.json` (captured from actual
`build_tree` runs); see `tests/fixtures/NOTES.md` for provenance and
regeneration. Verify from a fresh workspace copy with caches excluded:
`rsync` the workspace without `.git`/`.blood`, then
`cd ws/flora && blood check . && BLOOD_NO_VERDICT_CACHE=1 blood test .`
(all 19 executed).

## Limits

Opaque geometry only (no alpha cards/textures), quantized 6-shade foliage and
per-slot batching (no per-instance tint), flat-shaded faceted clumps that read
as stylized low-poly rather than photoreal at hero closeup, and no collision
checks between clumps and branches. Vision review of the v0.2.0 sheets rated
the set ~3–4/5 ("coherent stylized low-poly asset row"; matures still read
somewhat open/sparse, conifer apex still has an exposed upper leader gap on
some seeds). See `docs/known-issues.md` for the full ledger.
