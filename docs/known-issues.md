# Known issues

## Burn-down status (2026-12-26)

8 KI rows (KI-1..KI-8) — 0 fixed, 8 accepted/documented, 0 open.
Version v0.3.0 (Blood 0.0.19); evidence: fresh workspace copy
`blood check .` + `BLOOD_NO_VERDICT_CACHE=1 blood test .` 23/23 passed,
128-seed dev sweeps, and the v0.3.0 scratch gpu3d renders
(`~/.hermes/cache/scratch/wave8-spike/out/flora_v3_*.png`) reviewed over
three vision rounds.

### Open (0)

### Fixed (0)

### Verified / resolved by investigation (0)

### Accepted / documented (8)

- **KI-1 — Opaque geometry only; no alpha cards, leaf textures or UV maps.**
  All foliage is closed faceted solids with UV `[0, 0]`. v0.3.0 adds real
  opaque leaf-scale detail over the mass lobes: folded 2-tri leaf blades
  (`MeshBuf.leaf`, dihedral crease so the two halves catch light differently;
  ≈330–410 blades per broadleaf, ≈350–450 per maple, kept on shrub/columnar/
  pine twigs, darker interior vs sunlit rim, graded core→outer) and conifer
  needle fans (`MeshBuf.needle_fan`, 2 tris per needle, 4–6-needle tips + 2–3
  needle edge fringes ≈ 350–600 tris). No alpha-test/masked material exists in
  gpu3d v0.9, so needle/leaf silhouettes remain folded blade geometry rather
  than textures/cards.
- **KI-2 — Stylized low-poly look at hero closeup.** v0.3.0 goes one level
  deeper: 3 LODs; trunk→limb→secondary→twig architecture with fork collars;
  4–5 buttress roots + root skirt dipping ~0.15 m below y=0; trunk knots/burls
  (slot 0, 5-sided flattened bumps); sunlit trunk (slot 8) vs shaded/buried
  root crevice (slot 9); leaf blades and needle fringes; 7 species forms
  (added maple-like rounded dome, tall clear-trunk pine, bare/dead snag);
  per-instance `health`/`branch_density`/`photo_drop`. Final vision review of
  the v0.3.0 sheets/closeups: broadleaf closeup 4/5 ("grounded root skirt,
  readable asymmetric branching, subdued knots, expressive ragged faceted
  foliage"; residual narrow tiered habit, simple knot collars, angular leaf
  shards); pine closeup 3.5/5 ("excellent tall clear trunk… sparse tufted
  crown and needle rosettes"; residual clumpy blocks, small needle fans,
  narrow root flare); conifer closeup 3/5 ("grounded brown root flare, visible
  limbs, drooping tiers, recognizable tapered crown"; residual planar fans,
  sparse needle fringes, blunt apex); columnar closeup ~3/5 (4/5 flared base
  and 3/5–3.5/5 tiered column shoulder; residual coarse polyhedral clumps,
  pinched apex, hidden leaf blades closeup); shrub closeup 3/5 (residual
  hidden stems, clumpy foliage); bare closeup 2.5/5 (residual long leader +
  neat top fork, sparse upper crown; later knot/root slot tweaks rendered but
  not re-reviewed). Broadleaf row 4-tree re-check: isolated, no overlaps;
  overall stylization stands as the accepted direction.
- **KI-3 — Triangle/vertex budgets and flat-shading cost.** Near budget
  ranges (24-seed test window / 128-seed dev sweep): broadleaf 3660–6716 /
  3609–6820 (budget 3500–7000), conifer 2708–4392 / 2702–4540 (2500–5000),
  shrub 564–858 / 560–926 (500–1200), columnar 2677–4101 / 2657–4313
  (2500–4500), maple 3400–5854 / 3400–5796 (3000–6000), pine 3008–4432 /
  3026–4608 (2500–5000), bare 1010–1734 / 880–1776 (800–1800). Mid 24-seed:
  broadleaf 848–1212, conifer 868–1152, columnar 982–1140, maple 846–1152,
  pine 1126–1366 (800–1500); shrub 212–288 (180–480); bare 450–522 (280–720).
  Far 36–50 tris (shrub 36, conifer/bare 44, trees 50). 120-tree mixed 3-LOD
  batch (20 near + 50 mid + 50 far cycling 7 species) measured **114,797 tris**
  (near 67,999 / mid 44,480 / far 2,318), 344,391 verts, 10 slots (≤ 300k, ≤ 10
  draws). 120 near-only mixed trees measured **375,980 tris** (1,127,940
  verts); worst-case bound 120 × 7,000 = 840,000 if every instance were a
  maxed broadleaf — keep near LOD culled by `lod_for_distance`. Deterministic
  budget-floor helpers top up thin instances to the species minimum; flat
  shading duplicates vertices (verts = 3 × tris).
- **KI-4 — Shade and tint happen before gpu3d tint slots.** 10 tint slots:
  0 shaded trunk + knots (`#4a4238`), 1 branch bark (`#5d5241`), 2..7 foliage
  six-band ramp (`#2e3c28`..`#6b804f`), 8 sunlit upper trunk (`#6a5b47`),
  9 buried root skirt / roots / crevice (`#3d362e`). Foliage still uses 6
  quantized shade bands (`shade_slot`) plus bark slots, so batching yields
  ≤ 10 draws and no per-instance tint; renderers must apply `slot_tint(s)` as a
  linear `MeshOpts.tint` on white/untextured albedo. Adjacent blobs can pop
  between bands when an instance's `shade` bias changes.
- **KI-5 — Grounding, anchors and far-silhouette simplification.** Clusters
  are anchored by construction at branch/twig/bough points and the invariant
  is measured: `tree_anchor_stats` reports `stray == 0` on 128-seed sweeps for
  all species (broadleaf ≤ 0.18, conifer ≤ 0.40, shrub ≤ 0.24, columnar ≤ 0.33,
  maple ≤ 0.33, pine ≤ 0.16 × `crown_r`; tolerance 0.45). Root skirt and
  buttress roots deliberately dip below y = 0 to seat trunks in terrain
  (near tree min_y ≈ −0.15 to −0.19 m; asserted ≤ −0.10 and ≥ −0.40; shrub
  ≥ −0.15). Clumps are still not collision-checked against branch prisms.
  Far LOD now uses a brown 8-tri bark trunk plus one-shade 3-ring crown
  (full-height bbox) but remains a convex silhouette with no branch gaps,
  leaf breakup or knots; far min_y ≥ −0.08 (leaning trunk base tilt).
- **KI-6 — Mid LOD ratio and far silhouette pop.** Mid is 15–43 % of near
  tris rather than a uniform 30–40 %: cheap floors dominate low near seeds
  (broadleaf/maple ~15–16 % at minimum) while high near seeds sit ~18–30 %;
  shrub and bare mid budgets scale with their smaller near ranges (212–288
  and 450–522) instead of the 800–1500 tree window, because their near
  budgets are 500–1200 / 800–1800. Mid/far bbox family over 24 seeds: mid
  height ratio 0.73–1.14, mid width 0.49–1.42, far height 0.79–1.10, far
  width 0.47–1.49. LOD switching still pops: foliage gaps fill, asymmetry
  flattens and shadows simplify at far distance (vision LOD-coherence 3/5:
  near/mid 4.5/5, pine trio 3.5/5, oak trio 2.5/5).
- **KI-7 — Procedural grammar limits at hero closeup (v0.3.0 review).**
  Residual limits the low-poly grammar does not overcome: broadleaf/maple
  crowns still read tiered/open with sky gaps rather than a full rounded oak
  dome, and the largest mass lobes read as coarse crystals next to the leaf
  blades; conifer boughs remain broad planar fans with short, sparse needle
  fringes and a blunt apex; pine tufts read as faceted blocks rather than
  needle fascicles and its root flare is narrow; columnar closeup hides leaf
  blades and pins into a lopsided apex with a bare lower stem; shrub stems and
  twigs are mostly occluded by lobes; bare's leader is long/straight with a
  neat top fork and sparse upper branching. Knots are now low-contrast bumps
  on the shaded trunk, but remain simple geometric collars.
- **KI-8 — Scratch render framing/environment presentation.** Vision review
  of the diagnostic sheets (round 3, `flora_v3_inscene.png`): all 20 trees are
  now inside the 1280×880 frame; composition 3.5/5, variety 4/5, ground
  contact 3.5/5, shadows 3/5. Residual: localized overlaps in mid-left and
  center-right clusters, tiny saplings/tufts can read as ungrounded specks,
  the untextured white ground gives weak contact AO/depth, and shadow maps are
  low-res/blocky. The diagnostic rig is scratch-only (not in flora); flora has
  no GPU dependency.

## Table

| ID | Found | Severity | What breaks | Where | How found |
| --- | --- | --- | --- | --- | --- |
| KI-1 | 2026-12-26 | Low | No alpha cards/textures; opaque flat-shaded masses with folded leaf/needle blades only | `leaf`, `needle_fan`, near recipes, README Limits | Phase 0 spike + v0.3.0 render review (opaque-only gpu3d) |
| KI-2 | 2026-12-26 | Low | Hero-closeup stylized limits: tiered/open broadleaf crown, planar conifer fans, columnar coarse lumps/pinched apex, hidden shrub stems, bare leader/fork | `build_broadleaf`/`build_maple`/`build_conifer`/`build_pine`/`build_columnar`/`build_shrub_*`/`build_bare` | Vision review of `flora_v3_*_sheet.png`, `flora_v3_closeup_*.png`, `flora_v3_lod_compare.png`, `flora_v3_inscene.png` (3 rounds) |
| KI-3 | 2026-12-26 | Low | Budgets pin current recipes; verts = 3 × tris; floor/top-up helpers shape counts | README species/budget tables; `tests/fixtures/flora_measured.json` | 24-seed tests + 128-seed dev sweep + measured dump |
| KI-4 | 2026-12-26 | Low | 10 tint slots / 6 foliage bands; no per-instance tint; knots/roots/trunk split across bark slots | `slot_tint`, `shade_slot`, `trunk_base_flare`, `trunk_knots` | Contract design + tint/slot tests |
| KI-5 | 2026-12-26 | Low | No clump/branch collision checks; intentional below-ground root dip; convex far silhouette without branch gaps | `trunk_base_flare`, `root_skirt`, `buttress_roots`, `build_far`, `tree_anchor_stats` | Bounds/topology/anchor tests + measured fixture |
| KI-6 | 2026-12-26 | Low | Mid ratio 15–43 % (shrub/bare scaled budgets); far silhouette pop at LOD switch | `build_mid*`, `build_far`, `lod_for_distance` | 24-seed bbox ratio test + LOD-compare vision review |
| KI-7 | 2026-12-26 | Low | Residual hero-closeup grammar limits (crown gaps, planar boughs, blocky tufts, angular leaf shards, simple knots) | Recipes above | v0.3.0 vision rounds (broadleaf 4/5, pine 3.5/5, conifer/columnar/shrub 3/5, bare 2.5/5) |
| KI-8 | 2026-12-26 | Low | In-scene diagnostic composition: localized overlaps, tiny ungrounded specks, blank ground, weak/blocky shadows | Scratch `floratest` harness renders (not flora) | Vision review of `flora_v3_inscene.png` (3.5/5 composition) |
