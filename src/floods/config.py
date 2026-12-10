"""Paths, read from config/config.local.json (gitignored), like the other repositories.

- sources_dir      shared raw-data catalog (read only): census tracts and CNEFE 2022, flood extents, footprints
- outputs_dir      this project's outputs: one folder per case and per paper (tables/, figures/), and cache/
- population_dir   population points, one folder per census year (<year>/points_uf=<IBGE state code>.parquet,
                   columns lon, lat, w_people, w_households, zone; SIRGAS 2000): the census population of each tract placed
                   on its addresses. Optional: without it, the people columns are left out.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# IBGE census 2022, national files under sources_dir
TRACTS_2022 = "ibge/censo/2022/setores_censitarios/t1/br_setores.gpkg"       # tracts, situation, neighborhood
CNEFE_2022 = "ibge/censo/2022/cnefe/t0/{uf}_{sigla}.csv"                     # addresses, one CSV per state
POINTS = "2022/points_uf={uf}.parquet"                                       # under population_dir

UF = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
      "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES",
      "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}


def utm_crs(lon, lat):
    """SIRGAS 2000 / UTM zone EPSG code for a point (zones 18 to 25 cover Brazil)."""
    zone = int((lon + 180) // 6) + 1
    return (31960 if lat < 0 else 31954) + zone


def _utf8_console():
    for s in (sys.stdout, sys.stderr):
        if s.encoding and s.encoding.lower() not in ("utf-8", "utf8"):
            s.reconfigure(encoding="utf-8")


class Paths:
    def __init__(self, sources_dir, outputs_dir, population_dir=None):
        self.sources = Path(sources_dir)
        self.outputs = Path(outputs_dir)
        self.population = Path(population_dir) if population_dir else None
        self.cache = self.outputs / "cache"
        self.cache.mkdir(parents=True, exist_ok=True)

    def out(self, slug):
        """Output folder of a case or paper: outputs_dir/<slug>/tables and figures."""
        out = self.outputs / slug
        for sub in ("tables", "figures"):
            (out / sub).mkdir(parents=True, exist_ok=True)
        return out


def load():
    """Read config/config.local.json and return Paths."""
    _utf8_console()
    cfg_path = ROOT / "config" / "config.local.json"
    if not cfg_path.exists():
        raise SystemExit(f"Missing {cfg_path.name}: copy config/config.local.json.example and set the folders.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    p = Paths(cfg["sources_dir"], cfg["outputs_dir"], cfg.get("population_dir"))
    if not p.sources.exists():
        raise SystemExit(f"sources_dir not found: {p.sources}")
    if p.population is not None and not p.population.exists():
        raise SystemExit(f"population_dir not found: {p.population}")
    return p
