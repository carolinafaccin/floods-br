"""Inputs of the general pipeline: the flood extent, the 2022 census tracts, the CNEFE 2022 addresses, the population
points and, where a case has them, building footprints. Everything is read once per case and cached in
outputs_dir/cache (the CNEFE once per state)."""
import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyogrio
import shapely
from pyproj import Transformer

from .config import CNEFE_2022, POINTS, TRACTS_2022, UF, utm_crs

TRACTS_CRS = 5880  # the national tract file is in SIRGAS 2000 / Brazil Polyconic


def load_flood(case):
    """The flood extent as one valid polygon, in the SIRGAS 2000 / UTM zone of its centre. Returns (geometry, crs)."""
    f = gpd.read_file(case.flood, layer=case.layer)
    if f.crs is None:
        raise SystemExit(f"{case.flood} has no coordinate reference system")
    lon, lat = f.to_crs(4674).union_all().centroid.coords[0]
    crs = utm_crs(lon, lat)
    geom = shapely.force_2d(f.to_crs(crs).geometry.make_valid()).union_all()
    return geom, crs


def load_basin(case, crs, tolerance=100):
    """The outline drawn around the study area (case.basin), as one polygon in the case's CRS, simplified to
    `tolerance` metres for the map; None when the case has none."""
    if case.basin is None:
        return None
    b = gpd.read_file(case.basin)
    if case.basin_name is not None:
        b = b[b["regiao"] == case.basin_name]
        if b.empty:
            raise SystemExit(f"{case.basin} has no feature named {case.basin_name!r}")
    return b.to_crs(crs).geometry.make_valid().union_all().simplify(tolerance)


def load_tracts(paths, case, flood, crs):
    """2022 census tracts of the case's municipalities (or of every municipality the flood touches), with
    municipality, neighborhood and situation (urban / rural)."""
    cache = paths.cache / f"{case.slug}_tracts.parquet"
    if cache.exists():
        return gpd.read_parquet(cache)
    src = paths.sources / TRACTS_2022
    cols = ["cd_setor", "situacao", "cd_mun", "nm_mun", "nm_bairro"]
    if case.municipalities:
        codes = list(case.municipalities)
    else:
        bbox = tuple(gpd.GeoSeries([flood], crs=crs).to_crs(TRACTS_CRS).total_bounds)
        near = pyogrio.read_dataframe(src, columns=["cd_mun"], bbox=bbox).to_crs(crs)
        codes = sorted(near.loc[near.intersects(flood), "cd_mun"].dropna().unique())
    where = "cd_mun IN (" + ", ".join(f"'{c}'" for c in codes) + ")"
    t = pyogrio.read_dataframe(src, columns=cols, where=where).to_crs(crs)
    t = t.rename(columns={"nm_mun": "municipality", "nm_bairro": "neighborhood"})
    t["urban"] = t["situacao"].eq("Urbana")
    t["group"] = t["cd_mun"].map(case.municipalities) if case.municipalities else t["municipality"]
    t = t.drop(columns="situacao")
    t["geometry"] = t.geometry.make_valid()
    t.to_parquet(cache)
    return t


def _num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", ".", regex=False), errors="coerce")


def load_cnefe(paths, uf, codes):
    """CNEFE 2022 addresses of the municipalities `codes` in state `uf`: tract, kind (cod_especie) and lon/lat.
    The state's CSV is read once and cached with only these columns."""
    cache = paths.cache / f"cnefe_{uf}.parquet"
    if not cache.exists():
        cols = ["cod_municipio", "cod_setor", "cod_especie", "latitude", "longitude"]
        path = paths.sources / CNEFE_2022.format(uf=uf, sigla=UF[uf].lower())
        parts = []
        for chunk in pd.read_csv(path, sep=";", dtype=str, usecols=cols, chunksize=500_000, encoding="utf-8"):
            chunk["lat"], chunk["lon"] = _num(chunk.pop("latitude")), _num(chunk.pop("longitude"))
            chunk["cod_setor"] = chunk["cod_setor"].str[:15]   # CNEFE codes end with a letter (P: final tract code)
            chunk["cod_especie"] = chunk["cod_especie"].astype("int8")
            parts.append(chunk)
        pd.concat(parts, ignore_index=True).to_parquet(cache)
    c = pd.read_parquet(cache, filters=[("cod_municipio", "in", list(codes))])
    return c.drop(columns="cod_municipio").rename(columns={"cod_setor": "cd_setor"})


def load_points(paths, uf, codes, bbox):
    """Population points (census population of each tract placed on its addresses) of the municipalities `codes`
    inside bbox (lon/lat): lon, lat, people (w_people), households (w_households), tract (zone). None without population_dir."""
    if paths.population is None:
        return None
    xmin, ymin, xmax, ymax = bbox
    f = ds.field
    t = ds.dataset(paths.population / POINTS.format(uf=uf)).to_table(
        columns=["lon", "lat", "w_people", "w_households", "zone"],
        filter=(f("lon") >= xmin) & (f("lon") <= xmax) & (f("lat") >= ymin) & (f("lat") <= ymax))
    p = t.to_pandas()
    p = p[p["zone"].str[:7].isin(set(codes))]
    return p.rename(columns={"w_people": "people", "w_households": "households", "zone": "cd_setor"}).reset_index(drop=True)


def load_buildings(case, crs, cache):
    """Building footprints of the case: area, centroid (x, y) and geometry, in the case's CRS."""
    if case.buildings is None:
        return None
    if cache.exists():
        return gpd.read_parquet(cache)
    info = pyogrio.read_info(case.buildings)
    cols = [c for c in ("area_in_me", "area_in_meters", "confidence") if c in list(info["fields"])]
    b = gpd.read_file(case.buildings, columns=cols).to_crs(crs)
    b = b.rename(columns={"area_in_me": "area_m2", "area_in_meters": "area_m2"})
    c = b.geometry.centroid
    b["x"], b["y"] = c.x, c.y
    b.to_parquet(cache)
    return b


def to_xy(lon, lat, crs):
    """lon/lat (SIRGAS 2000) to the case's projected CRS."""
    tr = Transformer.from_crs(4674, crs, always_xy=True)
    x, y = tr.transform(np.asarray(lon), np.asarray(lat))
    return x, y
