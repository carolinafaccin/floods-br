"""Cases: a flood extent and the municipalities to look at. Any flood extent works from the command line
(`--flood`); a case in REGISTRY adds a name, the study area and, where there are footprints, the buildings.

    cases.resolve("porto_alegre", paths)               # a registered case
    cases.custom("my_flood.gpkg", paths, name="x")     # any flood extent, the municipalities it touches
"""
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from . import detoni2025

GUAIBA_2024 = "Possantti et al. (2024), observed on 6 May 2024"
MAY_2024, OBSERVED = "the May 2024 flood", " observed on 6 May 2024"
# The latest version (v1.4, January 2025) of the Possantti et al. (2024) database: every extent of May 2024
DB_2024 = "possantti/cheias_rhguaiba_2024/v1.4/t0/cheias_rhguaiba_2024_db_v14.gpkg"
SENTINEL_6MAY = "rhguaiba_sentinel2_agua_obs_06052024_validada"      # water, Sentinel-2, validated by eye
PLANET_6MAY = "rhguaiba_planet-skysat_inundacao_obs_20240506"         # Planet and SkySat, DEM and field points
ADA = "analise_ada_inundacao_20240506"                                # area directly affected, 6 and 8 May
SINOS_8MAY = "rhguaiba-sinosgravatai_sentinel2_agua_obs_08052024_validada"
POA_530CM = "poa_inundacao_2024_530cm"                                # Porto Alegre at the peak level
HECRAS_550CM = "rhguaiba_hecras_inundacao_simulada_550cm"             # hydrodynamic simulation
# Hydrographic regions of Rio Grande do Sul (SEMA-RS, IEDE-RS), as downloaded; the Guaíba region is drawn on its maps
REGIONS_RS = "sema_rs/regioes_hidrograficas/t0/limite_regioes_hidrograficas.geojson"
CAI = ["Vale do Caí"]
CENTRAL = ["Central", "Jacui Centro"]   # COREDE regions around Santa Maria and Cachoeira do Sul


@dataclass
class Case:
    slug: str                      # folder name in outputs_dir and prefix of the README figures
    title: str                     # how the figures name the area
    flood: Path                    # flood extent file (any format GDAL reads)
    flood_label: str = "flood extent"
    layer: str = None              # layer of the flood file, when it has several
    municipalities: dict = None    # IBGE code -> group (e.g. the valley); None: every municipality the flood touches
    buildings: Path = None         # building footprints (Open Buildings), optional
    buildings_label: str = "Google Open Buildings v3"
    group_label: str = None        # what `municipalities` groups are ("Valley"); None: no groups
    labels: list = field(default_factory=list)   # names written on the map
    the: str = ""                  # "the " before the title in a sentence ("in the Rio Pardo and Taquari valleys")
    event: str = "the flood"       # how the figures name the flood
    observed: str = ""             # when the extent was observed, for the figures (" observed on 6 May 2024")
    basin: Path = None             # polygons of a wider area outlined on the map (e.g. the hydrographic region)
    basin_name: str = None         # its feature to draw (value of the `regiao` column); None: all of them
    basin_label: str = None        # legend entry of the outline


def registry(paths):
    src = paths.sources
    pdir = detoni2025.project_dir(src)
    guaiba = pdir / detoni2025.FLOOD
    db = src / DB_2024
    basin = src / REGIONS_RS
    return {
        "valleys": Case(
            slug="valleys", title="Rio Pardo and Taquari valleys", the="the ",
            flood=guaiba, flood_label=GUAIBA_2024, event=MAY_2024, observed=OBSERVED,
            municipalities=detoni2025.valley_codes(src), buildings=src / detoni2025.BUILDINGS, group_label="Valley",
            labels=["Lajeado", "Estrela", "Santa Cruz do Sul", "Venâncio Aires", "Encantado", "Rio Pardo", "Candelária",
                    "Muçum"]),
        "porto_alegre": Case(
            slug="porto_alegre", title="Porto Alegre",
            flood=guaiba, flood_label=GUAIBA_2024, event=MAY_2024, observed=OBSERVED,
            municipalities={"4314902": "Porto Alegre"},
            labels=["Sarandi", "Humaitá", "Centro Histórico", "Menino-Deus", "Arquipélago", "Cristal", "Lami"]),
        "guaiba_region": region("guaiba_region", guaiba, None, GUAIBA_2024, OBSERVED, basin),
        "guaiba_ada": region("guaiba_ada", db, ADA, "Possantti et al. (2024), directly affected on 6 and 8 May 2024",
                             " mapped as directly affected on 6 and 8 May 2024", basin),
        "guaiba_planet": region("guaiba_planet", db, PLANET_6MAY, "Possantti et al. (2024), Planet and SkySat",
                                " mapped from Planet and SkySat images of 6 May 2024", basin),
        "guaiba_sentinel": region("guaiba_sentinel", db, SENTINEL_6MAY, "Possantti et al. (2024), Sentinel-2",
                                  " seen by Sentinel-2 on 6 May 2024", basin),
        "guaiba_simulated": Case(
            slug="guaiba_simulated", title="Guaíba hydrographic region", the="the ",
            flood=db, layer=HECRAS_550CM, flood_label="Possantti et al. (2024), HEC-RAS simulation for 5.50 m",
            event="the simulated flood", observed=" simulated with HEC-RAS for 5.50 m at the Mauá pier",
            labels=GUAIBA_LABELS, **guaiba_basin(basin)),
        "sinos_gravatai": Case(
            slug="sinos_gravatai", title="Sinos and Gravataí valleys", the="the ",
            flood=db, layer=SINOS_8MAY, flood_label="Possantti et al. (2024), observed on 8 May 2024",
            event=MAY_2024, observed=" observed on 8 May 2024",
            labels=["Gravataí", "Viamão", "Taquara", "Novo Hamburgo", "Sapiranga", "Santo Antônio da Patrulha",
                    "Parobé"]),
        "porto_alegre_peak": Case(
            slug="porto_alegre_peak", title="Porto Alegre",
            flood=db, layer=POA_530CM, flood_label="Possantti et al. (2024), water level of 5.30 m",
            event="the flood at its peak", observed=" at the peak level (5.30 m at the Mauá pier)",
            municipalities={"4314902": "Porto Alegre"},
            labels=["Sarandi", "Humaitá", "Centro Histórico", "Menino-Deus", "Arquipélago", "Cristal", "Lami"]),
        "cai_valley": Case(
            slug="cai_valley", title="Caí valley", the="the ",
            flood=guaiba, flood_label=GUAIBA_2024, event=MAY_2024, observed=OBSERVED,
            municipalities=corede_codes(src, CAI),
            labels=["São Sebastião do Caí", "Montenegro", "Bom Princípio", "Feliz", "Pareci Novo"]),
        "central_region": Case(
            slug="central_region", title="Central Rio Grande do Sul",   # only the v1.4 maps these valleys from Planet
            flood=db, layer=ADA, flood_label="Possantti et al. (2024), directly affected on 6 and 8 May 2024",
            event=MAY_2024, observed=" mapped as directly affected on 6 and 8 May 2024",
            municipalities=corede_codes(src, CENTRAL), group_label="COREDE region",
            labels=["Santa Maria", "Cachoeira do Sul", "Agudo", ("Restinga Sêca", 4, 0), "São Sepé", "Formigueiro"]),
    }


GUAIBA_LABELS = [("Porto Alegre", 10, -12), "Canoas", "São Leopoldo", ("Eldorado do Sul", -24, -3), "Lajeado",
                 "Santa Cruz do Sul", "Cachoeira do Sul", "Santa Maria", ("Montenegro", -5, 8), "Rio Pardo"]


def guaiba_basin(regions):
    """Case fields that outline the whole Guaíba hydrographic region on the map."""
    return dict(basin=regions, basin_name="Guaíba", basin_label="Guaíba hydrographic region")


def region(slug, flood, layer, label, observed, regions):
    """One of Possantti et al.'s extents over every municipality of the Guaíba hydrographic region it touches, with
    the outline of the whole region."""
    return Case(slug=slug, title="Guaíba hydrographic region", the="the ", flood=flood, layer=layer,
                flood_label=label, event=MAY_2024, observed=observed, labels=GUAIBA_LABELS, **guaiba_basin(regions))


def corede_codes(sources_dir, coredes):
    """IBGE codes of the municipalities of some COREDE regions -> region name."""
    c = pd.read_excel(sources_dir / detoni2025.COREDES, dtype={"geocod": str})
    c = c[c["corede"].isin(coredes)]
    return dict(zip(c["geocod"], c["corede"].replace({"Jacui Centro": "Jacuí Centro"})))


def resolve(name, paths):
    reg = registry(paths)
    if name not in reg:
        raise SystemExit(f"unknown case {name!r}; registered: {', '.join(reg)} (or pass --flood <file>)")
    return reg[name]


def custom(flood, paths, name=None, layer=None, municipalities=None, buildings=None):
    """A case from the command line: any flood extent, optionally limited to some municipalities."""
    flood = Path(flood)
    slug = name or flood.stem.lower().replace(" ", "_")
    return Case(slug=slug, title=slug.replace("_", " ").title(), flood=flood, flood_label=flood.name, layer=layer,
                municipalities={m: m for m in municipalities} if municipalities else None,
                buildings=Path(buildings) if buildings else None)
