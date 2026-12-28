#!/usr/bin/env python3
"""Generate tests/fixtures/flora_v8_soft_sites.json from the app's real
per-site vegetation-density grids (read-only).

Usage:
    python3 scripts/gen_soft_sites_fixture.py [LOC_FIXTURES_DIR]
    (default: ~/Projects/skiesabove-blood/tests/fixtures/loc)

The fixture stores, per site, all 400 cells as compact rows
`[dominant_class, tree_frac, shrub_frac, built_frac, trees_per_ha,
landuse_prior, expected_soft_tph, expected_literal_tph]` plus the raw
per-cell tree-unit totals and the 0V spike's app-scatter observed counts.
`flora`'s test recomputes every cell with `soft_trees_per_ha_gated` /
`soft_trees_per_ha_literal` / `trees_for_cell_gated` and asserts the
recorded totals and built-cell landuse classes (the 0V probe's inputs).
"""
import json
import math
import os
import sys

DEFAULT_LOC = os.path.expanduser("~/Projects/skiesabove-blood/tests/fixtures/loc")
LANDUSE = {"none": 0, "residential": 1, "mixed": 2, "industrial": 3, "core": 4}
APP_MEASURED = {
    # 0V spike `out/probe_app.txt` (real app scatter with terrain/road/building
    # filters): today => soft_gated counts, kept_veg / built_added.
    "chicago": {"today": 0, "soft_gated": 53, "kept_veg": 0, "built_added": 53, "near": 0, "mid": 20, "far": 33},
    "chicago_res": {"today": 234, "soft_gated": 372, "kept_veg": 234, "built_added": 138, "near": 4, "mid": 111, "far": 257},
    "chicago_ind": {"today": 93, "soft_gated": 93, "kept_veg": 93, "built_added": 0, "near": 0, "mid": 0, "far": 93},
    "golden": {"today": 269, "soft_gated": 410, "kept_veg": 267, "built_added": 143, "near": 0, "mid": 113, "far": 297},
}


def landuse_class_of(name):
    if name in ("residential", "apartments", "house", "dormitory"):
        return 1
    if name in ("industrial", "railway", "warehouse", "transportation", "construction"):
        return 3
    if name in ("commercial", "retail", "office", "civic", "university", "school",
                "religious", "shelter", "hospital"):
        return 2
    return 0


def street_tree_prior(lu, bf):
    bf = max(0.0, min(1.0, bf if bf == bf else 0.0))
    gate = max(0.0, min(1.0, (bf - 0.20) / 0.20))
    if gate <= 0.0:
        return 0.0
    if lu == 4:
        return 0.0
    if lu == 1:
        k = max(0.0, min(1.0, (bf - 0.35) / 0.50))
        return (10.0 - 4.0 * k) * gate
    if lu == 2:
        return 3.0 * gate
    if lu == 3:
        return 1.0 * gate
    return 0.0


def ring_area_centroid(ring):
    n = len(ring)
    if n < 3:
        return (0.0, 0.0, 0.0)
    a2 = cx = cz = 0.0
    for i in range(n):
        x0, z0 = ring[i]
        x1, z1 = ring[(i + 1) % n]
        cr = x0 * z1 - x1 * z0
        a2 += cr
        cx += (x0 + x1) * cr
        cz += (z0 + z1) * cr
    area = abs(a2) * 0.5
    if abs(a2) < 1e-9:
        return (0.0, ring[0][0], ring[0][1])
    return (area, cx / (3.0 * a2), cz / (3.0 * a2))


def trees_for_cell(tph, area, cap):
    if cap == 0 or not (tph > 0) or not (area > 0) or tph != tph:
        return 0
    raw = tph * area / 10000.0
    if raw >= cap:
        return cap
    return max(0, int(math.floor(raw + 0.5)))


def process_site(loc_root, site):
    d = os.path.join(loc_root, site)
    veg = json.load(open(os.path.join(d, "veg_density.json")))
    bld = json.load(open(os.path.join(d, "buildings.json")))
    sitej = json.load(open(os.path.join(d, "site.json")))
    vx = sitej.get("view_x", 0.0) if sitej.get("has_view") else 0.0
    vz = sitej.get("view_z", 0.0) if sitej.get("has_view") else 0.0
    cell = veg["cell_m"]
    nx, nz = veg["nx"], veg["nz"]
    ox, oz = veg["origin_x"], veg["origin_z"]
    n = len(veg["cells"])
    a_res = [0.0] * n
    a_ind = [0.0] * n
    a_com = [0.0] * n
    a_h = [0.0] * n
    a_tot = [0.0] * n
    for b in bld:
        rings = b.get("rings") or []
        if not rings:
            continue
        area, cx, cz = ring_area_centroid(rings[0])
        if area <= 0:
            continue
        bx = cx + vx
        bz = cz + vz
        ixf = math.floor((bx - ox) / cell)
        izf = math.floor((bz - oz) / cell)
        if ixf < 0 or izf < 0:
            continue
        ix, iz = int(ixf), int(izf)
        if ix >= nx or iz >= nz:
            continue
        cidx = iz * nx + ix
        if cidx >= n:
            continue
        lu = landuse_class_of(b.get("landuse") or "")
        h = b.get("height_m") or 0.0
        a_tot[cidx] += area
        a_h[cidx] += h * area
        if lu == 1:
            a_res[cidx] += area
        elif lu == 3:
            a_ind[cidx] += area
        elif lu == 2:
            a_com[cidx] += area
    cls_of = {"none": 0, "grass": 1, "scrub": 2, "tree": 3, "built": 4, "water": 5, "bare": 0}
    area_cell = cell * cell
    rows = []
    built_landuse = {"none": 0, "res": 0, "mixed": 0, "ind": 0, "core": 0}
    today_units = 0
    gated_units = 0
    veg_units = 0
    built_added_units = 0
    for i, c in enumerate(veg["cells"]):
        tot = a_tot[i]
        cov = tot / area_cell if tot > 0 else 0.0
        mean_h = a_h[i] / tot if tot > 0 else 0.0
        res_sh = a_res[i] / tot if tot > 1e-9 else 0.0
        ind_sh = a_ind[i] / tot if tot > 1e-9 else 0.0
        com_sh = a_com[i] / tot if tot > 1e-9 else 0.0
        lu = 0
        if tot > 0:
            if ind_sh >= 0.5:
                lu = 3
            elif res_sh >= 0.5:
                lu = 1
            elif com_sh >= 0.5:
                lu = 4 if (cov >= 0.42 or mean_h >= 14.0) else 2
            else:
                lu = 2
        dc = cls_of.get(c.get("dominant_class"), 0)
        if dc == 4:
            built_landuse[{0: "none", 1: "res", 2: "mixed", 3: "ind", 4: "core"}[lu]] += 1
        cf = c["class_fracs"]
        tree = float(cf.get("tree", 0.0))
        shrub = float(cf.get("shrub", 0.0))
        built = float(cf.get("built", 0.0))
        tph = float(c["trees_per_ha"])
        gate = max(0.0, min(1.0, tree + 0.6 * shrub))
        prior = street_tree_prior(lu, built)
        lit = tph * gate + prior
        if dc in (2, 3):
            gated = max(0.0, tph) + prior
        else:
            gated = lit
        rows.append([dc, round(tree, 5), round(shrub, 5), round(built, 5),
                     round(tph, 4), lu, round(gated, 4), round(lit, 4)])
        if dc in (2, 3):
            if tph >= 1.0:
                u = trees_for_cell(tph, area_cell, 24 if dc == 2 else 36)
                today_units += u
                veg_units += trees_for_cell(gated, area_cell, 24 if dc == 2 else 36)
        elif dc == 4 and gated >= 2.0:
            u = trees_for_cell(gated, area_cell, 36)
            built_added_units += u
        gated_units = veg_units + built_added_units
    app = APP_MEASURED[site]
    return {
        "cell_m": cell,
        "n": n,
        "rows": rows,
        "built_landuse": built_landuse,
        "raw_units": {"today": today_units, "veg_gated": veg_units,
                      "built_added": built_added_units, "gated_total": gated_units},
        "app_measured_0v": app,
    }


def main():
    loc_root = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_LOC
    sites = {}
    for site in ["chicago", "chicago_res", "chicago_ind", "golden"]:
        sites[site] = process_site(loc_root, site)
    out = {
        "provenance": "generated by scripts/gen_soft_sites_fixture.py from the "
                      "read-only app fixtures tests/fixtures/loc/<site>/{veg_density,buildings,site}.json "
                      "(skiesabove-blood) following Wave 12 spike 0V soft_veg_cells; "
                      "app_measured_0v are the spike's spatial-scatter counts (out/probe_app.txt). "
                      "Rows: [dominant_class, tree_frac, shrub_frac, built_frac, trees_per_ha, "
                      "landuse_prior, expected_soft_tph, expected_literal_tph].",
        "sites": sites,
    }
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tests", "fixtures", "flora_v8_soft_sites.json")
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    for site, s in sites.items():
        print(site, "cells", s["n"], "built_landuse", s["built_landuse"],
              "raw_units", s["raw_units"], "app", s["app_measured_0v"])
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
