"""Reproduction of Detoni, Faccin, Silveira, Rorato & Machado (2025): the Open Buildings footprints inside the flood
extent of 6 May 2024 in the Rio Pardo and Taquari valleys, by municipality and valley, urban and rural (2010 census
tracts, as in the 2024 analysis), and the comparison with the numbers the paper publishes.

It reads the layers of the 2024 GIS project as they were, so the published numbers come out again.
"""
import geopandas as gpd
import pandas as pd
import shapely

CRS = 31982  # SIRGAS 2000 / UTM 22S

# GIS project of the 2024 analysis, under sources_dir (moved once during a reorganization)
PROJECT_DIRS = ("_projetos/rio_pardo_enchentes_2024/shp", "_archive/projetos/rio_pardo_enchentes_2024/shp")
FLOOD = "rhguaiba_inundacao_obs_06-05-24.shp"                       # Possantti et al. (2024), 6 May 2024
TRACTS = "rs_ibge_setor_censitario_2010.shp"                         # IBGE census tracts 2010 (urban / rural)
MUNICIPALITIES = "RS_Municipios_2022.shp"
RIVERS = "rs_hid_trecho_drenagem_l_ibge_rio_destaque.shp"
WATER = "rs_hid_trecho_massa_dagua_a_ibge.shp"
ROADS = "rs_daer_rodovias_2014_recortado_rgi_scs-lajeado.shp"
COREDES = "spgg_rs/coredes/t1/coredes_munic_geocod.xlsx"
BUILDINGS = "google/open_buildings/vales_rs_2024/t1/v_openbuildings_vales_2024.shp"  # Open Buildings v3, confidence >= 0.075
VALLEYS = ["Vale do Rio Pardo", "Vale do Taquari"]

# Published values: Quadros 1 and 2 (% of buildings flooded in rural, urban areas), totals by valley and city
PUBLISHED_PCT = {
    "Sinimbu": (2.79, 18.51), "Venâncio Aires": (10.66, 16.89), "Rio Pardo": (6.87, 9.2),
    "Candelária": (5.86, 8.71), "Santa Cruz do Sul": (1.49, 5.36), "Vera Cruz": (7.7, 3.25),
    "Vale do Sol": (1.12, 0), "Passo do Sobrado": (4.09, 0),
    "Marques de Souza": (12.92, 53.63), "Muçum": (16.76, 50.66), "Roca Sales": (8.96, 43.91),
    "Cruzeiro do Sul": (29.11, 43.44), "Estrela": (11.03, 40.24), "Travesseiro": (10.32, 29.66),
    "Encantado": (12.33, 25.81), "Colinas": (12.18, 23.78), "Arroio do Meio": (7.32, 20.07),
    "Forquetinha": (16.3, 14.07), "Lajeado": (0, 8.25), "Relvado": (1.27, 0), "Imigrante": (0.88, 0),
    "Doutor Ricardo": (1.44, 0), "Canudos do Vale": (2.58, 0),
}
PUBLISHED_VALLEY = {"Vale do Rio Pardo": 16967, "Vale do Taquari": 26624}
PUBLISHED_CITY = {"Arroio do Meio": 2635, "Cruzeiro do Sul": 3942, "Estrela": 6500, "Lajeado": 3122}

FIGURES = ["map_region", "flooded_by_municipality", "share_flooded", "map_lajeado_estrela", "map_encantado_mucum",
           "map_santa_cruz", "map_rio_pardo", "map_candelaria", "map_marques_de_souza", "map_sinimbu"]


# --- inputs ------------------------------------------------------------------------------------------------

def project_dir(sources_dir):
    for rel in PROJECT_DIRS:
        p = sources_dir / rel
        if (p / FLOOD).exists():
            return p
    raise SystemExit("flood project folder not found under sources_dir (" + " or ".join(PROJECT_DIRS) + ")")


def valley_codes(sources_dir):
    """IBGE codes of the municipalities of the two valleys (COREDE regions) -> valley name."""
    c = pd.read_excel(sources_dir / COREDES, dtype={"geocod": str})
    c = c[c["corede"].isin(VALLEYS)]
    return dict(zip(c["geocod"], c["corede"]))


def load_flood(pdir):
    """Flood extent observed on 6 May 2024 (one polygon for the Guaíba hydrographic region)."""
    f = gpd.read_file(pdir / FLOOD).to_crs(CRS)
    f["geometry"] = f.geometry.force_2d().make_valid()
    return f[["geometry"]]


def load_municipalities(pdir, sources_dir):
    """Municipalities of the Rio Pardo and Taquari valleys (COREDE regions), with their valley."""
    m = gpd.read_file(pdir / MUNICIPALITIES).to_crs(CRS)
    m = m.rename(columns={"CD_MUN": "cd_mun", "NM_MUN": "municipality"})
    m["valley"] = m["cd_mun"].map(valley_codes(sources_dir))
    m = m[m["valley"].notna()]
    return m[["cd_mun", "municipality", "valley", "geometry"]].reset_index(drop=True)


def load_buildings(sources_dir, pdir, flood, cache):
    """Open Buildings footprints with municipality, census tract (2010), urban/rural and a `flooded` flag.

    A building counts as flooded when its footprint touches the flood extent, as in the 2024 analysis
    (`flooded_centroid` keeps the stricter test: centroid inside the extent). It takes the
    urban/rural situation of the 2010 census tract that contains its centroid. The source shapefile
    is large, so the result is cached as GeoParquet in outputs_dir/cache.
    """
    if cache.exists():
        return gpd.read_parquet(cache)
    b = gpd.read_file(sources_dir / BUILDINGS, columns=["area_in_me", "confidence"]).to_crs(CRS)
    b = b.rename(columns={"area_in_me": "area_m2"})
    c = b.geometry.centroid
    b["x"], b["y"] = c.x, c.y
    area = flood.union_all()
    shapely.prepare(area)
    b["flooded"] = shapely.intersects(area, b.geometry.values)
    b["flooded_centroid"] = shapely.contains_xy(area, b["x"].values, b["y"].values)
    tracts = gpd.read_file(pdir / TRACTS, columns=["CD_GEOCODI", "TIPO", "CD_GEOCODM"]).to_crs(CRS)
    pts = gpd.GeoDataFrame(geometry=gpd.points_from_xy(b["x"], b["y"]), crs=CRS, index=b.index)
    j = gpd.sjoin(pts, tracts, how="left", predicate="within")
    j = j[~j.index.duplicated()]
    b["tract_2010"] = j["CD_GEOCODI"]
    b["cd_mun"] = j["CD_GEOCODM"]
    b["urban"] = j["TIPO"].eq("URBANO")
    b.to_parquet(cache)
    return b


def load_rivers(pdir):
    r = gpd.read_file(pdir / RIVERS).to_crs(CRS)
    return r[["nome", "geometry"]]


def load_water(pdir, bounds):
    """IBGE water bodies (rivers wider than a line) inside bounds; the file is already in SIRGAS 2000 / UTM 22S."""
    return gpd.read_file(pdir / WATER, bbox=tuple(bounds)).to_crs(CRS)[["geometry"]]


def load_roads(pdir):
    r = gpd.read_file(pdir / ROADS).to_crs(CRS)
    return r[["RODOVIA", "geometry"]]


# --- tables ------------------------------------------------------------------------------------------------

def by_municipality(b, mun):
    g = b.groupby(["cd_mun", "urban"]).agg(buildings=("flooded", "size"), flooded=("flooded", "sum")).unstack(fill_value=0)
    t = pd.DataFrame({
        "buildings": g["buildings"].sum(axis=1), "flooded": g["flooded"].sum(axis=1),
        "buildings_urban": g["buildings"].get(True, 0), "flooded_urban": g["flooded"].get(True, 0),
        "buildings_rural": g["buildings"].get(False, 0), "flooded_rural": g["flooded"].get(False, 0),
    })
    t["flooded_centroid"] = b.groupby("cd_mun")["flooded_centroid"].sum()
    t = mun.drop(columns="geometry").merge(t, left_on="cd_mun", right_index=True, how="inner")
    for k in ("", "_urban", "_rural"):
        t[f"pct{k}"] = (100 * t[f"flooded{k}"] / t[f"buildings{k}"]).where(t[f"buildings{k}"] > 0, 0)
    return t.sort_values("flooded", ascending=False).reset_index(drop=True)


def by_valley(t):
    v = t.groupby("valley")[["buildings", "flooded", "buildings_urban", "flooded_urban", "buildings_rural",
                             "flooded_rural", "flooded_centroid"]].sum()
    v.loc["Both valleys"] = v.sum()
    v["pct"] = 100 * v["flooded"] / v["buildings"]
    v["pct_urban"] = 100 * v["flooded_urban"] / v["buildings_urban"]
    return v.reset_index()


def compare(t, v):
    """Computed vs published values: counts within 1%, shares within 0.5 percentage points."""
    rows = []
    vt = v.set_index("valley")
    for valley, n in PUBLISHED_VALLEY.items():
        rows.append({"item": f"{valley}: flooded buildings", "published": n, "computed": int(vt.loc[valley, "flooded"])})
    tt = t.set_index("municipality")
    for city, n in PUBLISHED_CITY.items():
        rows.append({"item": f"{city}: flooded buildings", "published": n, "computed": int(tt.loc[city, "flooded"])})
    for city, (rural, urban) in PUBLISHED_PCT.items():
        if city in tt.index:
            rows.append({"item": f"{city}: % urban buildings flooded", "published": urban,
                         "computed": round(float(tt.loc[city, "pct_urban"]), 2)})
            rows.append({"item": f"{city}: % rural buildings flooded", "published": rural,
                         "computed": round(float(tt.loc[city, "pct_rural"]), 2)})
    out = pd.DataFrame(rows)
    out["difference"] = (out["computed"] - out["published"]).round(2)
    is_pct = out["item"].str.contains("%")
    out["ok"] = (is_pct & (out["difference"].abs() <= 0.5)) | (~is_pct & (out["difference"].abs() <= 0.01 * out["published"]))
    return out


# --- run ---------------------------------------------------------------------------------------------------

def build(paths):
    """Everything the paper's tables and figures need."""
    pdir = project_dir(paths.sources)
    flood = load_flood(pdir)
    mun = load_municipalities(pdir, paths.sources)
    b = load_buildings(paths.sources, pdir, flood, paths.cache / "detoni2025_buildings.parquet")
    return dict(pdir=pdir, flood=flood, mun=mun, b=b, t=by_municipality(b, mun))


def run_tables(d, out):
    """Tables of the paper and the check against the published values; True when every check passes."""
    t = d["t"]
    t.round(2).to_csv(out / "tables" / "flooded_by_municipality.csv", index=False, encoding="utf-8")
    v = by_valley(t)
    v.round(2).to_csv(out / "tables" / "flooded_by_valley.csv", index=False, encoding="utf-8")
    cmp = compare(t, v)
    cmp.to_csv(out / "tables" / "comparison_with_paper.csv", index=False, encoding="utf-8")
    for _, r in v.iterrows():
        print(f"  {r['valley']}: {int(r['flooded']):,} of {int(r['buildings']):,} buildings flooded "
              f"({r['pct']:.1f}%; {r['pct_urban']:.1f}% of urban buildings)")
    for _, r in cmp.head(6).iterrows():
        print(f"  {'ok ' if r['ok'] else 'FAIL'} {r['item']}: published {r['published']:,.0f}, computed {r['computed']:,.0f}")
    print(f"  shares by municipality: {int(cmp['ok'].sum()) - 6} of {len(cmp) - 6} within 0.5 points of the paper")
    return bool(cmp["ok"].all())


def run_figures(d, out):
    from . import figures_detoni2025 as F

    f = out / "figures"
    pdir, b, t, mun, flood = d["pdir"], d["b"], d["t"], d["mun"], d["flood"]
    rivers, roads = load_rivers(pdir), load_roads(pdir)
    vb = b[b["cd_mun"].isin(mun["cd_mun"])]
    F.map_region(vb, mun, flood, rivers, f / "map_region.png")
    F.flooded_by_municipality(t, f / "flooded_by_municipality.png")
    F.share_flooded(t, f / "share_flooded.png")
    for spec in F.TOWNS:
        x0, y0, x1, y1 = F._box(*spec[2:6])
        water = load_water(pdir, (x0, y0, x1, y1))
        F.map_town(spec, b, t, flood, water, rivers, roads, mun, f / f"map_{spec[0]}.png")
    print(f"  figures written to {f}")
