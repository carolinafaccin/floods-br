"""What the water reached: addresses by kind, people, households and buildings inside a flood extent, by 2022 census
tract, municipality and neighborhood.

- An address (CNEFE 2022) or a population point counts as reached when it falls inside the extent.
- A building counts as reached when its footprint touches the extent, as in Detoni et al. (2025); it belongs to the
  tract that contains its centroid.
- People and households are the census counts of each tract placed on its addresses (the population points), so the
  people reached are the residents of the addresses reached, in proportion to the tract's dwellings.
"""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

# CNEFE 2022 address kinds (cod_especie)
KINDS = {1: "private_dwelling", 2: "collective_dwelling", 3: "farm", 4: "school", 5: "health", 6: "other",
         7: "under_construction", 8: "religious"}
KIND_LABEL = {"private_dwelling": "Private dwellings", "collective_dwelling": "Collective dwellings",
              "farm": "Farms", "school": "Schools", "health": "Health facilities",
              "other": "Other (shops, offices...)", "under_construction": "Under construction",
              "religious": "Religious buildings"}
ID = ["cd_setor", "cd_mun", "municipality", "neighborhood", "group", "urban"]


def inside(geom, x, y):
    """Boolean array: points (x, y) inside geom."""
    shapely.prepare(geom)
    return shapely.contains_xy(geom, np.asarray(x), np.asarray(y))


def flag_buildings(b, geom):
    """`reached` (footprint touches the extent) and `reached_centroid` (centroid inside it)."""
    shapely.prepare(geom)
    b = b.copy()
    b["reached"] = shapely.intersects(geom, b.geometry.values)
    b["reached_centroid"] = shapely.contains_xy(geom, b["x"].values, b["y"].values)
    return b


def assign_tract(b, tracts):
    """The 2022 tract that contains each building's centroid (NaN outside the tracts)."""
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(b["x"], b["y"]), crs=tracts.crs, index=b.index)
    j = gpd.sjoin(pts, tracts[["cd_setor", "geometry"]], how="left", predicate="within")
    return j[~j.index.duplicated()]["cd_setor"]


def flooded_area(tracts, geom):
    """km² of each tract inside the extent."""
    hit = tracts.intersects(geom)
    area = pd.Series(0.0, index=tracts.index)
    if hit.any():
        area[hit] = shapely.area(shapely.intersection(tracts.geometry[hit].values, geom)) / 1e6
    return area


def by_tract(tracts, geom, cnefe=None, points=None, buildings=None):
    """One row per 2022 tract: area, flooded area and, for each input, the total and what the water reached.

    cnefe      DataFrame with cd_setor, cod_especie, reached
    points     DataFrame with cd_setor, people, households, reached (or None)
    buildings  DataFrame with cd_setor, area_m2, reached, reached_centroid (or None)
    """
    t = tracts[ID].copy()
    t["area_km2"] = tracts.geometry.area / 1e6
    t["flooded_km2"] = flooded_area(tracts, geom)
    t = t.set_index("cd_setor")
    if points is not None:
        g = points.assign(people_reached=points["people"].where(points["reached"], 0),
                          households_reached=points["households"].where(points["reached"], 0))
        g = g.groupby("cd_setor")[["people", "people_reached", "households", "households_reached"]].sum()
        t = t.join(g)
    if cnefe is not None:
        c = cnefe.assign(kind=cnefe["cod_especie"].map(KINDS))
        total = c.groupby(["cd_setor", "kind"]).size().unstack(fill_value=0)
        hit = c[c["reached"]].groupby(["cd_setor", "kind"]).size().unstack(fill_value=0)
        for k in KINDS.values():
            t[f"{k}"] = total.get(k, pd.Series(dtype=float))
            t[f"{k}_reached"] = hit.get(k, pd.Series(dtype=float))
        t["addresses"] = total.sum(axis=1)
        t["addresses_reached"] = hit.sum(axis=1)
    if buildings is not None:
        g = buildings.groupby("cd_setor").agg(buildings=("reached", "size"), buildings_reached=("reached", "sum"),
                                               buildings_reached_centroid=("reached_centroid", "sum"))
        t = t.join(g)
    num = t.columns.difference(["cd_mun", "municipality", "neighborhood", "group", "urban", "area_km2", "flooded_km2"])
    t[num] = t[num].fillna(0)
    return t.reset_index()


def counts(t):
    """The count columns of a tract table (everything but the identifiers and areas)."""
    return [c for c in t.columns if c not in ID and c not in ("area_km2", "flooded_km2")]


def _shares(g):
    for c in [c for c in g.columns if c.endswith("_reached") and c[:-8] in g.columns]:
        base = c[:-8]
        g[f"pct_{base}"] = (100 * g[c] / g[base]).where(g[base] > 0, 0).round(2)
    return g


def aggregate(t, by):
    """Sum a tract table by `by` (e.g. ["cd_mun", "municipality"] or ["neighborhood"]), with the shares reached."""
    g = t.groupby(by, dropna=False)[counts(t) + ["area_km2", "flooded_km2"]].sum().reset_index()
    return _shares(g)


def summary(t, case):
    """One row per item: total in the study area, reached and share."""
    s = t[counts(t)].sum()
    rows = []
    for c in [c for c in s.index if c.endswith("_reached") and c[:-8] in s.index]:
        base = c[:-8]
        rows.append({"item": base, "total": s[base], "reached": s[c],
                     "pct": round(100 * s[c] / s[base], 2) if s[base] else 0})
    out = pd.DataFrame(rows)
    out.insert(0, "case", case.slug)
    return out
