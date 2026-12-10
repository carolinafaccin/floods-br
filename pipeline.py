"""Who and what a flood reached: a flood extent + census addresses (CNEFE 2022), population points and building
footprints -> tables by census tract, neighborhood and municipality, and figures.

    python pipeline.py                                   # the registered cases and the paper, everything
    python pipeline.py --case porto_alegre               # one registered case (see src/floods/cases.py)
    python pipeline.py --flood extent.gpkg --name my_flood                  # any flood extent in Brazil
    python pipeline.py --flood extent.gpkg --name my_flood --municipalities 4314902 4304606
    python pipeline.py --only reach                      # tables only
    python pipeline.py --only figures docs               # redraw figures and copy the README ones
    python pipeline.py --only detoni2025                 # reproduce Detoni et al. (2025) and check its numbers

Inputs come from sources_dir and population_dir, outputs go to outputs_dir/<case> (and outputs_dir/detoni2025),
all set in config/config.local.json. The first run of a case caches its extracts in outputs_dir/cache.
"""
import argparse
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent / "src"))

from floods import cases, config, data, detoni2025, figures, reach, style  # noqa: E402

DOCS = Path(__file__).parent / "docs" / "img"
CASE_FIGURES = ["map", "reached"]
README_CASES = ["guaiba_region", "guaiba_ada", "porto_alegre", "porto_alegre_peak", "valleys", "cai_valley",
                "central_region", "sinos_gravatai", "guaiba_simulated"]
PAPER_BUILDINGS = sum(detoni2025.PUBLISHED_VALLEY.values())   # buildings reached in the two valleys (paper)


def build(paths, case):
    """Flag every address, population point and building inside the extent and sum them by tract."""
    geom, crs = data.load_flood(case)
    tracts = data.load_tracts(paths, case, geom, crs)
    area = tracts.union_all()
    flood = geom.intersection(area)
    codes = sorted(tracts["cd_mun"].unique())
    ufs = sorted({c[:2] for c in codes})
    cnefe = pd.concat([data.load_cnefe(paths, uf, codes) for uf in ufs], ignore_index=True)
    cnefe["x"], cnefe["y"] = data.to_xy(cnefe["lon"], cnefe["lat"], crs)
    cnefe["reached"] = reach.inside(flood, cnefe["x"], cnefe["y"])
    bbox = tuple(tracts.to_crs(4674).total_bounds)
    points = None
    if paths.population is not None:
        points = pd.concat([data.load_points(paths, uf, codes, bbox) for uf in ufs], ignore_index=True)
        points["reached"] = reach.inside(flood, *data.to_xy(points["lon"], points["lat"], crs))
    b = data.load_buildings(case, crs, paths.cache / f"{case.slug}_buildings.parquet")
    if b is not None:
        b = reach.flag_buildings(b, geom)
        b["cd_setor"] = reach.assign_tract(b, tracts)
        b = b[b["cd_setor"].notna()]
    t = reach.by_tract(tracts, flood, cnefe, points, b)
    mun = tracts.dissolve(["cd_mun", "municipality", "group"]).reset_index()
    return dict(case=case, tracts=tracts, mun=mun, flood=flood, cnefe=cnefe, t=t, b=b)


def run_reach(d, out):
    case, t = d["case"], d["t"]
    tb = out / "tables"
    t.round(4).to_csv(tb / "tracts.csv", index=False, encoding="utf-8")
    m = reach.aggregate(t, ["cd_mun", "municipality", "group"])
    m = m.sort_values("people_reached" if "people_reached" in m else "addresses_reached", ascending=False)
    m.round(4).to_csv(tb / "municipalities.csv", index=False, encoding="utf-8")
    reach.aggregate(t, ["cd_mun", "municipality", "neighborhood"]).round(4).to_csv(
        tb / "neighborhoods.csv", index=False, encoding="utf-8")
    s = reach.summary(t, case)
    s.to_csv(tb / "summary.csv", index=False, encoding="utf-8")
    print(f"  {case.title}: {t['cd_mun'].nunique()} municipalities, {len(t):,} tracts, "
          f"{t['flooded_km2'].sum():,.1f} km² flooded")
    for _, r in s.iterrows():
        print(f"    {r['item']:>22}: {r['reached']:>12,.0f} of {r['total']:>12,.0f} ({r['pct']:.1f}%)")
    if case.slug == "valleys" and d["b"] is not None:
        n = int(d["b"]["reached"].sum())
        print(f"    buildings reached vs Detoni et al. (2025): {n:,} computed, {PAPER_BUILDINGS:,} published "
              f"({100 * (n - PAPER_BUILDINGS) / PAPER_BUILDINGS:+.2f}%)")


def run_figures(d, out):
    style.setup()
    case, t = d["case"], d["t"]
    f = out / "figures"
    s = reach.summary(t, case)
    single = t["cd_mun"].nunique() == 1
    if single:
        places = d["tracts"].dissolve("neighborhood")
        table = reach.aggregate(t, ["cd_mun", "neighborhood"])
    else:
        places = d["mun"].set_index("municipality")
        table = reach.aggregate(t, ["cd_mun", "municipality"])
    basin = data.load_basin(case, d["mun"].crs)
    figures.map_case(case, d["mun"], places, d["flood"], d["cnefe"], s, f / "map.png", basin=basin)
    figures.chart_case(case, table, s, f / "reached.png")
    print(f"  figures written to {f}")


def copy_docs(paths):
    DOCS.mkdir(parents=True, exist_ok=True)
    names = []
    for slug in README_CASES:
        for n in CASE_FIGURES:
            names.append((paths.outputs / slug / "figures" / f"{n}.png", f"{slug}_{n}.png"))
    for n in detoni2025.FIGURES:
        names.append((paths.outputs / "detoni2025" / "figures" / f"{n}.png", f"detoni2025_{n}.png"))
    for src, name in names:
        if src.exists():
            shutil.copy(src, DOCS / name)
    print(f"  copied {sum(s.exists() for s, _ in names)} figures to {DOCS}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--case", nargs="+", help="registered cases (default: all)")
    p.add_argument("--flood", help="any flood extent file (GeoPackage, shapefile, GeoJSON...)")
    p.add_argument("--layer", help="layer of the flood file")
    p.add_argument("--name", help="name of the --flood case (folder in outputs_dir)")
    p.add_argument("--municipalities", nargs="+", help="IBGE codes (default: every municipality the flood touches)")
    p.add_argument("--buildings", help="building footprints for the --flood case (optional)")
    p.add_argument("--only", nargs="+", choices=["reach", "figures", "detoni2025", "docs"])
    args = p.parse_args()
    paths = config.load()

    if args.flood:
        todo = [cases.custom(args.flood, paths, args.name, args.layer, args.municipalities, args.buildings)]
        steps = args.only or ["reach", "figures"]
    else:
        todo = [cases.resolve(c, paths) for c in (args.case or cases.registry(paths))]
        steps = args.only or (["reach", "figures", "detoni2025", "docs"] if not args.case else ["reach", "figures"])

    ok = True
    if "reach" in steps or "figures" in steps:
        for case in todo:
            print(f"{case.slug}")
            d = build(paths, case)
            out = paths.out(case.slug)
            if "reach" in steps:
                run_reach(d, out)
            if "figures" in steps:
                run_figures(d, out)
    if "detoni2025" in steps:
        print("detoni2025")
        d = detoni2025.build(paths)
        out = paths.out("detoni2025")
        ok = detoni2025.run_tables(d, out)
        style.setup()
        detoni2025.run_figures(d, out)
    if "docs" in steps:
        copy_docs(paths)
    if not ok:
        sys.exit("validation failed: computed values differ from the published ones "
                 "(see detoni2025/tables/comparison_with_paper.csv)")


if __name__ == "__main__":
    main()
