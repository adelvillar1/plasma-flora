# flora

Use when you need deterministic procedural vegetation geometry — detailed
stylized low-poly trees and shrubs with three LOD levels (near / mid / far),
trunk → limb → secondary → twig branch architecture, bark collars, knots and
buttress root flares, folded leaf blades / needle-fan fringes over mass lobes,
7 species forms, seeded per-instance variation and per-tint-slot batch merging
— emitted as neutral mesh buffers for any 3D renderer.

Status: **v0.3.0** (Blood 0.0.19). Pure library: no `needs`, no failures, no
I/O, no GPU dependency. Single dependency `geom` (`Dep { name: "geom" }`).
No app/sky vocabulary.

v0.3.0 is the "one level deeper" detail/realism pass over v0.2.0:
three LODs (`LOD_NEAR` / `LOD_MID` / `LOD_FAR`), finer branching with fork
collars and tertiary twigs, buttress root flare with a ground skirt dipping
~0.15 m below y = 0, optional trunk knots/burls, opaque folded leaf blades
(2 tris each) and conifer needle fans, two new species forms (maple-like
rounded broadleaf, pine) plus a bare/dead tree, per-instance `health`,
`branch_density` and `photo_drop` variation, a 10-slot tint table and higher
detail budgets. API changes are additive except the documented enum/argument
changes: `LOD_FAR` is now `2` (was `1`), `LOD_MID` is `1`, `SPECIES_COUNT`
is `7` (was `4`), `SLOT_COUNT` is `10` (was `8`), `lod_for_distance` takes
four thresholds and `TreeBatch` gained `mid_count` / `mid_tris`.

## Contract

Everything lives in `namespace flora`. Output is metres, +y up, local base at
origin (ground y = 0). All triangles are flat-shaded with unit normals,
outward winding forced by an outward hint, and UV `[0, 0]` (tint-only solids;
no alpha cards or image textures). Recipe output is byte-deterministic for
`(species, seed, lod)`; fixtures pin the v0.3.0 geometry.

### Constants

| Item | Value | Meaning |
| --- | --- | --- |
| `SPECIES_BROADLEAF` / `SPECIES_CONIFER` / `SPECIES_SHRUB` / `SPECIES_COLUMNAR` | 0..3 | v0.2.0 ids kept stable: oak-like wide broadleaf, fir/spruce conifer, shrub, columnar. |
| `SPECIES_MAPLE` / `SPECIES_PINE` / `SPECIES_BARE` | 4 / 5 / 6 | Appended: maple-like rounded dense broadleaf, tall clear-trunk pine with high irregular tufted crown, bare/dead tree (no foliage). |
| `SPECIES_COUNT` | 7 | Number of species presets. |
| `LOD_NEAR` / `LOD_MID` / `LOD_FAR` | 0 / 1 / 2 | Detailed near mesh / simplified mid mesh / 36–50-tri far silhouette. |
| `SLOT_BARK_TRUNK` | 0 | Shaded trunk bark + trunk knots/burls. |
| `SLOT_BARK_BRANCH` | 1 | Limb / branch bark. |
| `SLOT_FOLIAGE_DARK` | 2 | Darkest foliage shade. |
| `SLOT_FOLIAGE_BASE` | 5 | Base foliage mid tone (`#4d6140`). |
| `SLOT_FOLIAGE_LIGHT` | 7 | Sunlit foliage top shade. |
| `SLOT_BARK_TRUNK_SUN` | 8 | Sunlit upper trunk bark (`#6a5b47`). |
| `SLOT_BARK_CREVICE` | 9 | Buried root skirt / buttress roots / crevice (`#3d362e`). |
| `SLOT_COUNT` | 10 | Total tint slots (≤ 10 draws per batch). |
| `ANCHOR_TOL_FRAC` | 0.45 | Stray-cluster tolerance as a fraction of `crown_r`. |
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

### Tint slots

`slot_tint(slot: u64) -> [f32; 3]` returns **linear-light** RGB multipliers
(sRGB hex converted with IEC 61966-2-1). Slots past 9 clamp to slot 9. Use as
a per-draw `MeshOpts.tint` on white/untextured geometry (one draw per
non-empty slot).

| Slot | Hex | Linear RGB (f32) | Role |
| --- | --- | --- | --- |
| 0 | `#4a4238` | 0.0685, 0.0545, 0.0395 | bark shaded trunk / knots |
| 1 | `#5d5241` | 0.1095, 0.0844, 0.0529 | bark branch |
| 2 | `#2e3c28` | 0.0273, 0.0452, 0.0212 | foliage darkest |
| 3 | `#38472f` | 0.0395, 0.0630, 0.0284 | foliage dark |
| 4 | `#425236` | 0.0545, 0.0844, 0.0369 | foliage mid-dark |
| 5 | `#4d6140` | 0.0742, 0.1195, 0.0513 | foliage base |
| 6 | `#5a6e46` | 0.1022, 0.1559, 0.0612 | foliage mid-light |
| 7 | `#6b804f` | 0.1470, 0.2159, 0.0782 | foliage sunlit top |
| 8 | `#6a5b47` | 0.1441, 0.1046, 0.0630 | bark sunlit upper trunk |
| 9 | `#3d362e` | 0.0467, 0.0369, 0.0273 | buried root skirt / crevices |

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

| Parameter | broadleaf (0) | conifer (1) | shrub (2) | columnar (3) | maple (4) | pine (5) | bare (6) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| height (m) | `8 + u^1.35*10` | `10 + u^1.2*8` | variant laws 0.62–2.2 | `7 + u^1.2*8` | `7 + u^1.3*8` | `12 + u^1.15*10` | `6 + u^1.25*8` |
| trunk_h | `h*(0.30+0.12u)` (×0.92 sap) | `0.97h` | 0 | `h*(0.24+0.09u)` | `h*(0.26+0.10u)` | `h*(0.52+0.20u)` | `h*(0.32+0.12u)` |
| trunk_r | `h*(0.020+0.008u)` | `h*(0.015+0.005u)` | 0 | `h*(0.016+0.005u)` | `h*(0.020+0.008u)` | `h*(0.015+0.005u)` | `h*(0.021+0.008u)` |
| crown_r | `h*(0.24+0.09u)` (×1.18 sap) | `h*(0.17+0.06u)` (×1.18) | `h*(0.62+0.30u)` | `h*(0.10+0.04u)` (×1.18) | `h*(0.30+0.10u)` (×1.18) | `h*(0.20+0.07u)` (×1.18) | `h*(0.22+0.09u)` |
| crown_h | `h - trunk_h` | `h*(0.76+0.10(1-u2))` | `h` | `h - trunk_h` | `h - trunk_h` | `h - trunk_h` | `h - trunk_h` |
| lean max | 6.0° (0.105) | 4.3° (0.075) | 1.6° (0.028) | 3.4° (0.060) | 5.2° (0.090) | 4.6° (0.080) | 6.0° (0.105) |
| trunk sides / flare / buttress roots | 9 / 1.88 (1.62 sap) / 5 (4 sap) | 9 / 1.55 (1.38 sap) / 4 | — | 8 / 1.80 (1.68 sap) / 4 | 8 / 1.72 (1.62 sap) / 5 (4 sap) | 9 / 1.46 (1.36 sap) / 4 | 8 / 1.85 / 5 |
| tier / limb / whorl counts | 5–6 primary limbs | 9–13 whorls | 5–6 stems | per sub-profile 6–9 tiers | 6–7 scaffolds | 5–7 high whorls | 4–6 limbs |
| lobes (secondary/stem/bough) | 2–3 (+1–2 sec in recipe) | 5–6 boughs/whorl | 5–6 | 2–3 | 3–4 | 2–3 | 2–3 |
| variant (sub-form) | 0 round / 1 spreading | 0 fir / 1 drooping | 0 twiggy / 1 mound / 2 upright | 0 pyramidal poplar / 1 slender cypress / 2 bushy column | 0 round dome / 1 spreading dome | 0 irregular tufted / 1 windswept flat-top | 0 standing snag / 1 broken crown |
| near tris (24-seed window) | 3660–6716 | 2708–4392 | 564–858 | 2677–4101 | 3400–5854 | 3008–4432 | 1010–1734 |
| near tris (128-seed dev sweep) | 3609–6820 | 2702–4540 | 560–926 | 2657–4313 | 3400–5796 | 3026–4608 | 880–1776 |
| near budget bounds (tests) | 3500–7000 | 2500–5000 | 500–1200 | 2500–4500 | 3000–6000 | 2500–5000 | 800–1800 |
| mid tris (24-seed) | 848–1212 | 868–1152 | 212–288 | 982–1140 | 846–1152 | 1126–1366 | 450–522 |
| mid budget bounds | 800–1500 | 800–1500 | 180–480 | 800–1500 | 800–1500 | 800–1500 | 280–720 |
| far tris (single silhouette) | 50 | 44 | 36 | 50 | 50 | 50 | 44 |

Shrub height ranges by variant: mound `0.62 + u^1.10 * 0.78` (0.62–1.40 m);
twiggy `0.85 + u^1.15 * 0.95` (0.85–1.80 m); upright `1.0 + u^1.15 * 1.20`
(1.00–2.20 m). Columnar `variant` is drawn from `u15` (`< 0.30` → 0,
`< 0.62` → 1, else 2); `tiers` is `6–7` for variants 0/2 and `8–9` for
variant 1. Maple `tiers` 6–7; pine `tiers` 5–7; bare `tiers` 4–6.

`pub struct TreeParams { pub species, seed, height, trunk_h, trunk_r, crown_r,
crown_h, lean_x, lean_z, yaw, shade, tiers, lobes, variant, crown_ox,
crown_oz, crown_skew, branch_spread, lobe_density: ... , pub sapling: bool,
pub health: f64, pub branch_density: f64, pub photo_drop: f64 }`
(u64 fields `species`, `seed`, `tiers`, `lobes`, `variant`; rest f64).
v0.3.0 appends `health`, `branch_density`, `photo_drop`.

`tree_params(species: u64, seed: u64) -> TreeParams` draws 19 splitmix64
units from `seed_mix(seed, species + 1)` and derives the v0.2.0 fields
unchanged (first 16 units) plus the v0.3.0 variation factors (units 17–19):
`health = 0.6 + 0.4 u16` (foliage density / missing-limb factor),
`branch_density = 0.55 + 0.45 u17`, `photo_drop = u18`. Asymmetry is
stronger: broadleaf/maple offset `crown_r*(0.12 + 0.40 u9)`, others
`crown_r*(0.12 + 0.26 u9)`; `sapling` applies to trees only (`u14 < 0.16` →
56 % height, 18 % wider crown, 0.92 fork fraction) and is false for shrub
and bare. `trunk_h` is the bole height for broadleaf/columnar/maple/pine/bare,
the near-apex trunk length for conifer (0.97 h), and 0 for shrubs; `crown_h`
is the crown vertical extent.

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
| `MeshBuf.root_skirt(cx, cz, r_up, sides, n_roots, phase, dip, rng)` | flared root-collar ring dipping `dip` below y = 0 with angular buttress ridges; `3 * sides` tris (30 at sides 10). |
| `MeshBuf.collar(at, dir, r, sides, rng)` | fork collar / crotch thickening prism `r*1.9 → r`; `2 * sides` tris (6/8 at 3/4 sides). |
| `MeshBuf.leaf(root, dir, len, width, fold, rng)` | folded opaque leaf blade: 2 tris sharing a creased midrib, side corners dropped by `fold*width` so the halves catch light differently. |
| `MeshBuf.needle_fan(root, dir, len, width, spread, n_needles, rng)` | `n_needles` narrow folded needle blades in a fan around `dir`; `2 * n_needles` tris. |
| `MeshBuf.blob(center, rx, ry, rz, yaw, sides, rng)` | irregular faceted foliage clump (jittered equator + apexes); `2 * sides` tris (8/10/12 for 4/5/6; 10 for 5-sided knots). |
| `MeshBuf.bough(hub, az, len, width, thick, drop, rng)` | legacy v0.1.0 conifer drooping branch wedge; 18 tris. |
| `MeshBuf.frond(root, dir, len, width, thick, droop, twist, rings, rng)` | non-planar drooping 4-sided diamond-section spray along `dir` with progressive roll `twist`, tip sag `droop`, per-ring zigzag and jitter; `rings` 2 → 10 tris, 3 → 18 tris. |
| `MeshBuf.bough_spray(hub, az, pitch, len, width, thick, drop, twist, n_sub, rng)` | conifer bough: 3-ring drooping spine frond starting at `pitch` plus `n_sub` splayed 2-ring sub-fronds; `18 + 10 * n_sub` tris. |
| `MeshBuf.lod_tree3(y0,r0, y1,r1, y2,r2, y_apex, sides, rot, lx,lz, height)` | lean-offset 3-ring far tree silhouette + apex fan + base cap; `6 * sides` tris (36 at 6, 42 at 7). |
| `MeshBuf.lod_mound2(y0,r0, y1,r1, y_apex, sides, rot)` | 2-ring far shrub mound + apex + base cap; `4 * sides` tris (36 at 9). |

### Near recipes (LOD_NEAR = 0)

All arborescent forms share the v0.3.0 architecture: a 9/8-sided 5-ring
`trunk_prism` base (upper trunk in slot 8 sunlit bark, base at y = −0.12),
a `root_skirt` and 4–5 `buttress_roots` dipping ~0.15 m below y = 0 in slot 9
(shaded/buried root crevice), optional trunk knots/burls on mature trunks
(5-sided flattened blobs, slot 0, 1–5 by species), primary limbs with `collar`
crotch thickenings, secondary branches, and tertiary twigs (slot 1). Foliage
mass lobes are multi-scale `blob`/`ellip` clusters (slots 2..7 by height +
instance `shade`); folded leaf blades (`leaf`, 2 tris each) or needle fans
(`needle_fan`) are layered over the mass lobes at twig tips and silhouette
rim. A deterministic budget floor (`enforce_near_floor`) adds anchored filler
clusters if a thin instance would fall below the species near minimum.

- **Broadleaf** (`SPECIES_BROADLEAF`): 5–6 curved 5-sided limbs from the
  lower bole through the crown with fork collars; 3–4 curved 4-sided
  secondaries per limb (with collars) each carrying 2–3 three-sided tertiary
  twigs; 5 core 6/5-sided lobes + 2 anchored filler lobes + rim lobes per
  limb, medium/small lobes at secondary tips/midpoints/twigs, leader with
  7–10 lateral spurs and apex tufts. ≈330–410 folded leaf blades (2 tris;
  lengths graded core→outer, interior blades darker slot, sunlit rim
  blades lighter) on twig tips, secondary tips, limb core/rim and spur tips.
  Health < 0.82 skips one limb into a broken stub; health and branch density
  thin clusters/fill lobes and grade blade counts.
- **Maple** (`SPECIES_MAPLE`): decurrent rounded dome — 6–7 steep ascending
  scaffold limbs from a trunk-top crotch, each with 2 anchored dome filler
  lobes, 4–5 core 5-sided lobes, 4–5 outer rim lobes, 4–5 secondaries with
  collars, 2–3 tertiary twigs per secondary; dense 5-sided dome of lobes +
  3-blade twig tips and rim clouds; rounded apex cap. Health < 0.80 turns one
  scaffold into a stub; ≈350–450 blades.
- **Conifer** (`SPECIES_CONIFER`): 9–13 irregular whorls (curved rise,
  jitter, 22 % paired whorls), 4–7 boughs per whorl (gap tier, sparse whorls,
  budget/health trims). Each bough = bare 3-sided inner wood limb + collar +
  drooping rolled `bough_spray` (1–2 sub-fronds); tips carry 5–6-needle fans
  and bough edges carry 2–3-needle fans (longer needles) gated by health
  for a jagged needle-fringe silhouette (~350–600 tris of needle fans).
  Apex: 2 splayed sprays + 3 upward leader fronds + needle fans + tuft.
- **Pine** (`SPECIES_PINE`): tall clear 9-sided trunk (52–72 % of height)
  with 2–4 burls + a broken stub; 5–7 high irregular whorls with 3–4
  ascending scaffold limbs (long, unequal), each with 2–3 secondaries
  (collars + tertiary twig), a big 6-sided end tuft + 2 secondary 5/4-sided
  tufts, a leaf-blade cluster, and 5–6-needle tip/mid fans plus 4–5-needle
  secondary fans; crown apex has 3–4 irregular tufts with needle fans.
  Sparser than the conifer.
- **Columnar** (`SPECIES_COLUMNAR`): strongly flared 8-sided trunk + 4
  buttress roots + knots; central leader through the crown; 3 sub-profiles
  (0 pyramidal poplar, 1 slender cypress spire, 2 bushy column) with 6–9
  tiers, each tier with core ellipsoid + in-between fill lobe + leaf blades,
  2–3 steep limbs with collars + core/medium/drooping lobes + secondaries
  with collars and a tertiary twig carrying leaf blades; gap tier shrinks
  the tier (softened for bushy column); 5-sided apex spire cluster.
- **Shrub** (`SPECIES_SHRUB`): variants 0 twiggy bush, 1 mound dome, 2 upright
  (mound/upright carry a small 8-sided root skirt). Visible 4-sided stems and
  3/4-sided twigs (slots 0/1), 4–6-sided mass lobes and folded leaf-blade
  clusters on twig tips, stem ends and mid-stems (health-graded 1–3 blades),
  all anchored to stem/twig points.
- **Bare / dead** (`SPECIES_BARE`): branch architecture only — 8-sided trunk
  with 5 buttress roots, 2–5 burls/knots, 2 broken stubs, 4–6 4-sided primary
  limbs with collars and snapped tip forks, 2–4 secondaries per limb with
  collars, 2–3 tertiary twigs per secondary each forking into 3 fine terminal
  twigs, and a forked bare crown leader. Zero foliage slots on near and mid.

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
  back to broadleaf; the far/mid LODs are not tracked. `SPECIES_BARE` has no
  foliage clusters (`clusters == 0`, `max_dist == 0`, `stray == 0`). Measured
  over 128-seed sweeps: `stray == 0` for all species and seeds; the largest
  cluster-to-anchor distance is ≤ 0.42 × `crown_r` (broadleaf ≤ 0.18, conifer
  ≤ 0.40, shrub ≤ 0.24, columnar ≤ 0.33, maple ≤ 0.33, pine ≤ 0.16).

### Mid LOD (LOD_MID = 1)

`build_mid` dispatches per species to a simplified recipe sharing the same
`TreeParams`: 6-sided trunk + root skirt + 3 buttress roots, simplified
3-sided limbs with collars, a few secondaries, and fewer, larger lobes
(4–6-sided blobs, radii ~1.3–2.3× near lobes) to preserve the near bbox
envelope without leaf blades, needle fans, twig detail or knots. Budgets:
800–1500 tris for tree forms (24-seed measured: broadleaf 848–1212, conifer
868–1152, columnar 982–1140, maple 846–1152, pine 1126–1366); shrub and bare
scale at ~25–55 % of their smaller near ranges (shrub 212–288, budget
180–480; bare 450–522, budget 280–720). A deterministic mid budget floor
(`enforce_mid_floor`) adds crown-axis lobes if an instance would dip below
its minimum. Mid vs near bbox over 24 seeds: height ratio 0.73–1.14, width
ratio 0.49–1.42 (shrub/bare at the wide end).

### Far LOD (LOD_FAR = 2)

Far silhouettes are 36–50 tris per instance: a 3-ring lean-offset crown
(`lod_tree3` sides 6/7) in one instance-shade foliage slot plus (for trees)
an 8-tri 4-sided bark trunk prism in `SLOT_BARK_TRUNK` so the silhouette
reads as a tree (brown trunk + green crown) with a full-height bbox.
Per species: broadleaf/maple/columnar/pine 50 tris (42 crown + 8 trunk),
conifer 44 tris (36 conical crown from crown base + 8 trunk), bare 44 tris
(36 branch-silhouette crown + 8 trunk, all in `SLOT_BARK_TRUNK`), shrub
36 tris (`lod_mound2` sides 9 in one foliage slot). Far vs near bbox over 24
seeds: height ratio 0.79–1.10, width ratio 0.47–1.49. The far crown is a
convex 3-ring / 2-ring silhouette by design (no branch gaps or leaf detail);
see Limits / KI.

### TreeParts

`pub struct TreeParts { pub slots: Vec<MeshBuf>, pub species: u64, pub seed:
u64, pub lod: u64, pub params: TreeParams }` — 10 slot buffers, always length
`SLOT_COUNT`.

- `build_tree(species: u64, seed: u64, lod: u64) -> TreeParts` — near mesh
  (`LOD_NEAR` or any value other than `LOD_MID` / `LOD_FAR`) spread across all
  10 slots, `LOD_MID` simplified mesh, `LOD_FAR` silhouette. Unknown species
  → broadleaf. Pure and total.
- `tree_parts_empty() -> TreeParts` — 10 empty slots and broadleaf seed-0
  params.
- `tree_parts_tris(tp) -> u64`, `tree_parts_verts(tp) -> u64`,
  `tree_parts_slot_tris(tp, slot) -> u64` (out of range → 0),
  `tree_parts_bounds(tp) -> Bounds` (hull of non-empty slots; all empty →
  zero bounds).

### TreeBatch

`pub struct TreeBatch { pub slots: Vec<MeshBuf>, pub count: u64, pub
near_count: u64, pub far_count: u64, pub near_tris: u64, pub far_tris: u64,
pub mid_count: u64, pub mid_tris: u64 }` — one merged mesh per tint slot
(single draw per non-empty slot, ≤ 10 draws).

- `tree_batch_new() -> TreeBatch`
- `tree_batch_add(mut b: TreeBatch, species, seed, lod, x, z, scale)` —
  builds the instance and merges all slots at `(x, 0, z)` with a seeded yaw
  `hash_unit(seed, 0x59A7, 1) * TAU` and uniform `scale`; accumulates counts
  and near/mid/far triangle totals (`LOD_FAR` → far, `LOD_MID` → mid, else
  near).
- `tree_batch_tris(b) -> u64`, `tree_batch_verts(b) -> u64`,
  `tree_batch_slot_tris(b, slot) -> u64`, `tree_batch_bounds(b) -> Bounds`.

Measured 120-tree mixed 3-LOD batch (20 near + 50 mid + 50 far cycling the
7 species, seeds as in `tests/fixtures/flora_measured.json`): **114,797 tris**
(near 67,999, mid 44,480, far 2,318), 344,391 vertices, 10 non-empty slots
(≤ 10 draws) — inside the ≤ 300,000-triangle / 10-slot budget. 120 near-only
mixed trees measured **375,980 tris** (1,127,940 verts); worst-case bound if
all 120 were broadleaf at the 7,000-tri ceiling is 840,000 tris — keep near
LOD culled by `lod_for_distance` for large mixed scenes.

### LOD helper

`lod_for_distance(dist: f64, near_dist: f64, mid_dist: f64, far_dist: f64)
-> Option<u64>`: `Some(LOD_NEAR)` when `dist <= near_dist`, else
`Some(LOD_MID)` when `dist <= mid_dist`, else `Some(LOD_FAR)` when
`dist <= far_dist`, else `None` (cull). NaN → `None`; negative distances are
near; threshold order is caller-defined (near wins first).

### Guarantees

- **Deterministic and pure.** No clocks, randomness, I/O or services; the same
  `(species, seed, lod)` produces identical position/normal/uv/index buffers
  (asserted bitwise in tests).
- **Valid topology.** Positions/normals/uvs finite; normals unit length; no
  degenerate triangles; all indices in range; triangle winding agrees with
  each flat normal; every triangle has its own 3 vertices (flat shading).
- **No NaN on normal inputs.** Unknown species, out-of-range LOD/slot ids and
  empty buffers have documented safe behaviour.
- **Budgets.** Near tris per species inside the documented budget ranges on
  the 24-seed test window and the 128-seed dev sweep; mid tris inside
  800–1500 (trees) / 180–480 (shrub) / 280–720 (bare); far 36–50 tris;
  mixed 120-tree 3-LOD batch ≤ 300k tris, ≤ 10 slots.
- **Anchored clusters.** Every near-mesh foliage cluster centre lies within
  `ANCHOR_TOL_FRAC * crown_r` of a recorded branch/stem anchor point
  (`tree_anchor_stats` asserts `stray == 0`; bare has zero clusters).
- **Bounds.** Base at y = 0; buttress roots / root skirt dip ~0.15 m below
  the ground plane (near min_y observed −0.147 to −0.186 m for trees, asserted
  ≤ −0.10 and ≥ −0.40; shrub ≥ −0.15); far silhouettes start at y ≥ −0.08.

## Non-goals

- No rendering, GPU, texture, alpha-card/leaf-image or shader code (use
  `gpu3d` or any other renderer with `MeshBuf` + `slot_tint`).
- No world placement/scatter, collision avoidance, wind/animation, growth
  simulation or species ecology.
- No per-vertex colours, UV atlases or billboards; leaf detail is opaque
  folded geometry, not textured cards.
- No guarantee that future recipe tweaks preserve v0.3.0 byte output; the
  fixtures pin this version only.

## Named second consumers

Any 3D terrain/landscape scene: map/trail/terrain apps that need roadside or
forest tree props, or Godot-like demo scenes that batch per tint slot and
draw with `slot_tint`. `flora` contains no sky/app vocabulary; the Skies Above
ground-pass integration is one instance of this generic consumer pattern.

## Example

```blood
// Build one tree and inspect it.
let tp = flora.build_tree(flora.SPECIES_MAPLE, 101u64, flora.LOD_NEAR)
let tris = flora.tree_parts_tris(tp)
let b = flora.tree_parts_bounds(tp)
let anc = flora.tree_anchor_stats(flora.SPECIES_MAPLE, 101u64)
// anc.stray == 0: every foliage cluster is anchored to a branch point.

// Batch 120 mixed trees across all LODs: one merged mesh per tint slot.
let batch = flora.tree_batch_new()
let i = 0u64
while i < 20u64 {
    let seed = 5000u64 + i * 131u64
    let x = -70.0 + i.to_f64() * 7.0
    flora.tree_batch_add(mut batch, i % 7u64, seed, flora.LOD_NEAR, x, 0.0, 1.0)
    i += 1u64
}
// Mid/far instances use the same batch; counts land in mid_count/far_count.
// Per slot: draw batch.slots[s] with tint flora.slot_tint(s) (skip empty slots).
// Pick LOD by distance:
let lod = flora.lod_for_distance(35.0, 20.0, 45.0, 90.0) // .Some(flora.LOD_MID)
```

## Testing

From the library directory:

```sh
blood check .
blood test .          # 23 tests: RNG/hash/tint(10 slots)/species(7)/params(21
                      # cases), 24-seed variation + health/branch/photo-drop
                      # spread, silhouette form ratios, pine clear trunk,
                      # determinism (3 LODs x 7 species), topology/normals/
                      # winding/ground dip, bark-slot usage, bare foliage-free,
                      # per-species/LOD budgets, LOD bbox family, anchor stats,
                      # columnar/maple/pine/bare variants, leaf/needle/root/
                      # collar primitives, far-slot model, unknown fallbacks,
                      # measured fixtures (14 geometry cases, 7 species,
                      # 120-tree 3-LOD batch + near-only 120), batch totals,
                      # 4-arg LOD helper, append_xf, bounds union
```

Fixtures: `tests/fixtures/flora_reference.json` (independent Python stdlib
reference), `tests/fixtures/flora_measured.json` (captured from actual
`build_tree` / `tree_batch_add` runs); see `tests/fixtures/NOTES.md` for
provenance, regeneration and vision notes. Verify from a fresh workspace copy
with caches excluded: `rsync` the workspace without `.git`/`.blood`, then
`cd ws/flora && blood check . && BLOOD_NO_VERDICT_CACHE=1 blood test .`
(all 23 executed).

## Limits

Opaque flat-shaded geometry only (no alpha cards or textures); per-slot
batching (10 draws max, no per-instance tint); low-poly faceted mass lobes
with folded leaf-blade / needle-fan detail that still reads stylized rather
than photoreal at hero closeup; far silhouettes are convex 3-ring/2-ring
crowns plus a bark trunk (no branch gaps or leaf breakup, LOD pop remains);
mid LOD is 15–43 % of near tris rather than a uniform 30–40 % (shrub/bare
mid budgets scale down with their near budgets); no clump/branch collision
checks. Vision review of the v0.3.0 scratch sheets rated broadleaf ~4/5,
pine ~3.5/5, conifer/columnar ~3/5, in-scene ~3–3.5/5, LOD coherence ~3/5.
See `docs/known-issues.md` for the full ledger.
