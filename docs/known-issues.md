# Known issues

## Burn-down status (2026-12-26)

6 KI rows (KI-1..KI-6) — 0 fixed, 6 accepted/documented, 0 open.
Version v0.2.0 (Blood 0.0.19); evidence: fresh workspace copy
`blood check .` + `BLOOD_NO_VERDICT_CACHE=1 blood test .` 19/19 passed, plus
the v0.2.0 scratch gpu3d sheets (per-species rows + closeups) reviewed over
four vision rounds.

### Open (0)

### Fixed (0)

### Verified / resolved by investigation (0)

### Accepted / documented (6)

- **KI-1 — Opaque geometry only; no alpha cards, leaf textures or UV maps.**
  All foliage is closed faceted solids with UV `[0, 0]`; gpu3d v0.9 has no
  alpha-test/masked material. Needle/leaf detail is approximated by 4–6-sided
  blobs (8/10/12 tris), 4-sided diamond-section fronds (10/18 tris) and
  bough sprays (18 + 10/sub-frond tris).
- **KI-2 — Stylized low-poly look at hero closeup.** The v0.2.0 redesign pass
  replaced the v0.1.0 flat conifer plates / beaded columnar poles / stray
  broadleaf clumps: conifer boughs are now drooping, rolled, twisted sprays
  with side sub-fronds and bare inner wood limbs below t = 0.78; columnar has
  3 sub-profiles (pyramidal poplar / slender cypress spire / bushy column)
  with tiered shoulders, core + outer clumps, a gap tier exposing the leader
  and flared trunk with buttress roots; broadleaf has root-collar buttresses,
  multi-scale 6/5/4-sided lobes anchored to thicker secondary/twig wood, and
  wider structural seed variation; shrubs have readable twiggy/mound/upright
  skeletons with visible stems and mid-twig clusters. Vision review of the
  v0.2.0 sheets (`out/flora_v2_*_sheet.png`, `out/flora_v2_closeup_*.png` in
  `~/.hermes/cache/scratch/wave8-spike/`) rated: broadleaf row/closeup 3–3.5/5
  (mature crowns fuller with visible branches and clear root flare, but still
  open/tiered rather than dense rounded domes; occasional perimeter clump
  reads attachment-ambiguous from a frozen angle), conifer row/closeup 3–3.5/5
  (visible limbs, droop and irregular apex confirmed; upper leader still shows
  a bare neck between apex tuft and the next whorl on some seeds, large lower
  boughs read as broad angular slabs), columnar row/closeup ~3.5/5 (flared
  base and tiered shoulders confirmed, 3 sub-profiles distinguishable mainly
  through tier count/scale; long straight trunk and rock-like clumps remain),
  shrubs ~3.5–4/5 (three forms distinct, stems visible, no floating clumps).
  Opaque low-poly clumps are the chosen direction; photoreal foliage/leaf
  cards are out of scope.
- **KI-3 — Triangle/vertex budgets and flat-shading cost.** Near tri ranges
  (128-seed dev sweep): broadleaf 1912–3462, conifer 1770–2778, shrub
  372–740, columnar 1530–2680; 24-seed test window: broadleaf 1912–3406,
  conifer 1892–2778, shrub 386–696, columnar 1530–2680. Far LOD is 36 tris
  (trees) / 24 tris (shrub) in one slot. 120-tree mixed batch (18 each species
  near + 48 far cycling 4 species) measured 142,138 tris (near 140,554, far
  1,584), 426,414 verts, 8 slots (≤ 200k gate, ≤ 8 draws). Flat shading
  duplicates each triangle's vertices (verts = 3 × tris). Budget-aware caps
  trim broadleaf secondaries/leader clusters and conifer/columnar boughs or
  limbs when the running count crosses thresholds; total tris therefore
  depend on the cap thresholds documented in the README.
- **KI-4 — Shade and tint happen before gpu3d tint slots.** Foliage uses 6
  quantized shade bands (`shade_slot`, slots 2..7) plus bark slots 0/1, so
  batching yields ≤ 8 draws and no per-instance tint. Adjacent blobs can pop
  between bands when an instance's `shade` bias changes; renderers must apply
  `slot_tint(s)` as a linear `MeshOpts.tint` on white/untextured albedo.
- **KI-5 — Procedural support/ground contact and simplified far LOD.**
  Clusters are anchored by construction at branch endpoints/spurs/twigs (or
  along bough spines) and the anchor invariant is now measured:
  `tree_anchor_stats` reports `stray == 0` on 128-seed sweeps for all species
  (largest cluster-to-anchor distance ≤ 0.40 × `crown_r`; tolerance is
  `ANCHOR_TOL_FRAC = 0.45`). Clumps are still not collision-checked against
  branch prisms and can interpenetrate them. Root buttress prisms, root ridges
  and shrub mound/skirt clumps can dip slightly below y = 0 (observed minimum
  ≈ −0.42 m; bounds assert min_y > −0.8). Far LOD is a single-slot 24–36-tri
  lean-offset silhouette with no trunk/slot-per-branch detail, so near/far
  silhouettes differ and LOD switching is left to the caller via
  `lod_for_distance`.
- **KI-6 — Procedural grammar limits at hero closeup (v0.2.0 review).**
  Remaining structural limits the low-poly grammar does not yet overcome:
  broadleaf mature crowns still read as open/tiered with large negative gaps
  rather than full rounded canopies, and the largest upper-crown clump can
  read as a coarse plate; conifer upper-whorl spacing can leave a visible bare
  leader segment under the apex tuft on some seeds, and the largest lower
  boughs are broad angular slabs; columnar trunks are long straight poles
  with modest conical/buttressed flares. The vision review also flagged that
  shrub heights span 0.62–2.2 m (variant height laws), so a row can read as a
  mix of maturity classes. All geometry is verified by topology/anchor/budget
  tests and vision review of scratch renders, not by an in-repo render gate.

## Table

| ID | Found | Severity | What breaks | Where | How found |
| --- | --- | --- | --- | --- | --- |
| KI-1 | 2026-12-26 | Low | No leaf cards/textures; foliage is opaque flat-shaded clumps | `src/flora.blood` `blob`/`frond`/`bough_spray`, README Limits | Phase 0 spike + library design (gpu3d v0.9 opaque-only) |
| KI-2 | 2026-12-26 | Low | Hero-closeup stylized limits: open broadleaf crowns, conifer bare upper leader/slab boughs, columnar straight pole trunks; rock-like faceted clumps | `build_broadleaf`/`build_conifer`/`build_columnar`/`build_shrub_*` | Vision review of v0.2.0 scratch sheets `flora_v2_*_sheet.png` / `flora_v2_closeup_*.png` (4 rounds) |
| KI-3 | 2026-12-26 | Low | Budgets pin the current recipes; vertex count 3× triangle count; budget-aware caps shape counts | README species table; `tests/fixtures/flora_measured.json` | 128-seed dev sweep + 19-test suite |
| KI-4 | 2026-12-26 | Low | Quantized foliage shade bands and ≤ 8 draws; no per-instance tint | `slot_tint`, `shade_slot`, `build_tree` slot assignment | Contract design + tests |
| KI-5 | 2026-12-26 | Low | No clump/branch collision check; slight ground dip from buttress roots/shrub clumps; simplified far silhouette | `trunk_prism` buttresses, `build_shrub_*`, `lod_tree3`/`lod_mound2`, `tree_anchor_stats` | Bounds topology + anchor stats tests + measured fixture |
| KI-6 | 2026-12-26 | Low | Residual closeup grammar limits: broadleaf crown gaps and oversized upper clump, conifer apex leader gap, columnar pole trunk, shrub scale spread | Recipes above | v0.2.0 vision rounds (scratch renders) |
