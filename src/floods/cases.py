"""Cases: a flood extent and the municipalities to look at. Any flood extent works from the command line
(`--flood`); a case in REGISTRY adds a name, the study area and, where there are footprints, the buildings.

    cases.resolve("porto_alegre", paths)               # a registered case
    cases.custom("my_flood.gpkg", paths, name="x")     # any flood extent, the municipalities it touches
"""
from dataclasses import dataclass, field
from pathlib import Path

from . import detoni2025

GUAIBA_2024 = "Possantti et al. (2024), observed on 6 May 2024"
MAY_2024, OBSERVED = "the May 2024 flood", " observed on 6 May 2024"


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


def registry(paths):
    src = paths.sources
    pdir = detoni2025.project_dir(src)
    guaiba = pdir / detoni2025.FLOOD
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
    }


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
