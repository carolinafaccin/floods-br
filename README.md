# FLOODS-RS-2024

**Who and what a flood reached.** A pipeline that takes any flood extent in Brazil and returns, by municipality, neighborhood and census tract, what the water reached: the census addresses by kind (homes, schools, health facilities, shops...), the people and households that live there and, where there are footprints, the buildings. It started as the reproduction of a paper on the May 2024 floods in the small cities of Rio Grande do Sul, and the paper is still reproduced, number by number, as one step.

## Key results

The flood extent observed on 6 May 2024 over the Guaíba hydrographic region (Possantti et al., 2024), in two places:

- **Porto Alegre: 139,349 people** lived at addresses the water reached, 10.4% of the city, in 60,738 households. It also reached 244 health facilities and 194 schools.
- **Whole neighborhoods went under in Porto Alegre's north.** All the residents of Farrapos, Humaitá and Navegantes, and nearly all of the islands (Arquipélago), lived inside the extent; so did half of Sarandi (26,991 people), the most in any neighborhood. A quarter of the city's shop, office and service addresses (24.4%) were reached, against 11.3% of its homes.
- **Rio Pardo and Taquari valleys: 63,656 people** (8.1% of the 59 municipalities) and **43,600 buildings**, 8.7% of all, the number the paper published (43,591).
- **In the small Taquari towns, up to four in ten residents:** Muçum (42%), Cruzeiro do Sul (41%), Estrela (35%; 11,156 people, the most of any municipality) and Roca Sales (33%).

## Figures

![Map of Porto Alegre with the flood extent of 6 May 2024 along the Guaíba lake and the Jacuí delta, covering the islands and the north of the city, and the census addresses reached in orange, densest in Humaitá, Farrapos, Sarandi and Menino-Deus; on the right, 139,349 people, 60,738 households, 75,523 private dwellings, 244 health facilities and 194 schools reached](docs/img/porto_alegre_map.png)

![Two bar charts for Porto Alegre: people reached by neighborhood, led by Sarandi, Menino-Deus, Farrapos and Humaitá, the last two entirely; and the share of each kind of address reached, highest for shops, offices and services (24%), collective dwellings, schools and health facilities, and 11% for private dwellings](docs/img/porto_alegre_reached.png)

![Map of the 59 municipalities of the Rio Pardo and Taquari valleys with the flood extent along the Taquari, Pardo, Pardinho and Jacuí rivers and the addresses reached in orange, densest around Lajeado and Estrela; on the right, 63,656 people, 25,539 households, 114 health facilities, 98 schools and 43,600 buildings reached](docs/img/valleys_map.png)

![Two bar charts for the Rio Pardo and Taquari valleys: people reached by municipality, led by Estrela, Venâncio Aires and Lajeado, with the highest shares in Muçum and Cruzeiro do Sul (over 40%); and the share of each kind of address reached, between 6% and 10% except farms (3%)](docs/img/valleys_reached.png)

## How it works

```mermaid
flowchart LR
    A["Flood extent<br/>any polygon file"] --> D
    B["IBGE 2022<br/>census tracts and<br/>addresses (CNEFE)"] --> D
    C["Population points 2022<br/>census population<br/>on census addresses"] --> D
    E["Building footprints<br/>(optional)"] --> D
    D["pipeline.py"] --> F["tables by tract,<br/>neighborhood, municipality"]
    D --> G["map and chart"]
```

1. **Flood extent.** Any polygon file GDAL reads (GeoPackage, shapefile, GeoJSON), in any coordinate system. It is projected to the SIRGAS 2000 / UTM zone of its centre and clipped to the study area.
2. **Study area.** The municipalities you name (IBGE codes) or, by default, every municipality the extent touches. Their 2022 census tracts carry the municipality, the neighborhood and the urban or rural situation.
3. **Addresses.** Every address of the 2022 census address register (CNEFE) in the study area counts as reached when it falls inside the extent, by kind: private dwelling, collective dwelling, farm, school, health facility, religious building, building under construction and other (shops, offices, services).
4. **People and households.** The 2022 census population of each tract placed on its addresses: the points behind the [BrazilPop](https://doi.org/10.5281/zenodo.22918300) grids (Possantti & Faccin, 2026). Each point carries the residents and the occupied dwellings it stands for, so the people reached are the residents of the addresses the water reached.
5. **Buildings (optional).** Building footprints count as reached when they touch the extent, as in the 2024 analysis, and belong to the tract that contains their centroid.

## Run it

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp config/config.local.json.example config/config.local.json   # set the three folders
python pipeline.py                                    # registered cases + the paper + README images
python pipeline.py --case porto_alegre                # one registered case (porto_alegre, valleys)
python pipeline.py --flood extent.gpkg --name my_flood                    # any flood extent
python pipeline.py --flood extent.gpkg --name my_flood --municipalities 4314902 4304606
python pipeline.py --flood extent.gpkg --name my_flood --buildings footprints.shp
python pipeline.py --only detoni2025                  # reproduce the paper and check its numbers
pytest                                                # unit tests + validation against the paper
```

A case is a flood extent and a study area. `--flood` runs any extent (with `--layer` for a file with several layers); the registered cases live in `src/floods/cases.py`, with the names written on the maps. The first run of a case caches its extracts in `outputs_dir/cache` (the state's CNEFE is read once, in about a minute); later runs take seconds. After changing the study area or the footprints of a case, delete its files in `outputs_dir/cache` (`<case>_tracts.parquet`, `<case>_buildings.parquet`).

`config/config.local.json` (gitignored) sets three folders:

| Key | Purpose |
|---|---|
| `sources_dir` | Shared raw-data catalog. Reads the IBGE 2022 census tracts (`ibge/censo/2022/setores_censitarios/t1/br_setores.gpkg`) and the CNEFE 2022 of each state (`ibge/censo/2022/cnefe/t0/<code>_<uf>.csv`); for the paper, the layers of the 2024 GIS project (flood extent, 2010 census tracts, rivers, highways), the footprints in `google/open_buildings/vales_rs_2024/t1/` and the COREDE list in `spgg_rs/coredes/t1/` |
| `outputs_dir` | This project's outputs: one folder per case and `detoni2025/`, each with `tables/` and `figures/`, and `cache/` |
| `population_dir` | Population points, one folder per census year: `2022/pontos_uf=<IBGE state code>.parquet` with `lon`, `lat` (SIRGAS 2000), `w_pes` (residents), `w_dom` (occupied private dwellings) and `zona` (census tract). Optional: without it, the tables leave out people and households |

The population points are not distributed with this repository; the BrazilPop grids built from them are on Zenodo. Only aggregated results are published here.

## Outputs (`outputs_dir/<case>`)

| File | Content |
|---|---|
| `tables/tracts.csv` | One row per 2022 census tract: municipality, neighborhood, urban or rural, area and flooded area (km²), people, households, addresses of each kind, buildings, each with the number reached |
| `tables/neighborhoods.csv` | The same summed by neighborhood, with the share reached (`pct_*`) |
| `tables/municipalities.csv` | The same summed by municipality |
| `tables/summary.csv` | Totals of the case: total, reached and share for each item |
| `figures/map.png`, `figures/reached.png` | The map and the chart (copied to `docs/img/<case>_*.png` for this README) |

## The two cases

### Porto Alegre

`python pipeline.py --case porto_alegre`: the extent of 6 May 2024 over the city's 2,748 census tracts (2022). It covers 122.6 km², including the islands of the Jacuí delta.

| Reached | Count | Share of the city |
|---|---|---|
| People | 139,349 | 10.4% |
| Households (occupied private dwellings) | 60,738 | 10.9% |
| Private dwellings (CNEFE addresses) | 75,523 | 11.3% |
| Shops, offices and services (other purposes) | 14,469 | 24.4% |
| Health facilities | 244 | 15.6% |
| Schools | 194 | 17.0% |

Seven neighborhoods had at least 90% of their residents inside the extent: Anchieta, Arquipélago, Farrapos, Humaitá, Navegantes, Praia de Belas and São Geraldo. The most people reached were in Sarandi (26,991, 52%), Menino-Deus (19,166, 69%), Farrapos (17,591) and Humaitá (12,744). Centro Histórico holds 109 of the 244 health facilities reached. There are no footprints for Porto Alegre yet, so this case counts addresses and people, not buildings.

### Rio Pardo and Taquari valleys

`python pipeline.py --case valleys`: the same extent over the 59 municipalities of the two COREDE regions, now with the 2022 census and the addresses, and with the footprints of the paper.

| Reached | Count | Share of the valleys |
|---|---|---|
| People | 63,656 | 8.1% |
| Households | 25,539 | 8.2% |
| Private dwellings (CNEFE addresses) | 31,296 | 8.5% |
| Health facilities | 114 | 9.3% |
| Schools | 98 | 7.4% |
| Buildings (Open Buildings) | 43,600 | 8.7% |

The building count matches the paper (43,591 published; the general pipeline places each footprint in a 2022 tract, the paper in a 2010 one). The Taquari valley had nearly twice the people reached of the Rio Pardo valley (41,161 against 22,495). The 2024 footprint extract leaves out, wholly or in part, 17 municipalities at the edges of the region; in two of them, Taquari and General Câmara, the water reached about 2,200 people, whom the paper's building counts miss and the address counts include.

**Any extent.** Run without a study area, the same extent of 6 May 2024 touches 114 municipalities of the Guaíba hydrographic region, where 551,748 people (9.7%) lived at addresses the water reached (`python pipeline.py --flood <extent> --name guaiba_region`).

## Reproducing Detoni et al. (2025)

`python pipeline.py --only detoni2025` rebuilds, in Python, the geospatial analysis behind the paper [*Extreme weather events and their socio-spatial impacts on small cities in Rio Grande do Sul, Brazil*](https://www.rbgdr.net/revista/index.php/rbgdr/article/view/8020) (Detoni, Faccin, Silveira, Rorato & Machado, 2025), first produced in a few weeks in 2024 as a technical report for regional decision-makers: which of the 512k Google Open Buildings footprints (confidence of at least 0.075) in the 59 municipalities of the Vale do Rio Pardo and Vale do Taquari COREDE regions touch the flood extent, split into urban and rural by the 2010 census tracts, as in 2024. It reads the layers of the 2024 GIS project as they were and writes its tables and figures to `outputs_dir/detoni2025/`.

- **43,600 buildings reached by the flood** in the two valleys: 26,633 in the Taquari valley and 16,967 in the Rio Pardo valley. That is 8.7% of all buildings, and 11.6% of the buildings in urban census tracts.
- **Small towns were hit hardest.** The flood reached about half the urban buildings of Marques de Souza (54%) and Muçum (51%), and more than 40% in Roca Sales, Cruzeiro do Sul and Estrela.
- **Mostly urban damage.** 69% of the flooded buildings were in urban census tracts, which hold 52% of all buildings in the two valleys.
- **Venâncio Aires (7,502) and Estrela (6,495) had the most flooded buildings**, followed by Cruzeiro do Sul, Encantado, Santa Cruz do Sul and Lajeado.

The step stops with an error if a count drifts more than 1% from the published value, or a share more than 0.5 percentage points.

| Check | Published | Computed |
|---|---|---|
| Flooded buildings, Vale do Rio Pardo | 16,967 | 16,967 |
| Flooded buildings, Vale do Taquari | 26,624 | 26,633 |
| Arroio do Meio / Cruzeiro do Sul / Estrela / Lajeado | 2,635 / 3,942 / 6,500 / 3,122 | 2,635 / 3,930 / 6,495 / 3,143 |
| Share of urban and rural buildings flooded, 23 municipalities (46 values) | Quadros 1 and 2 | all within 0.4 points |

A stricter test, centroid inside the extent, gives 6% fewer buildings (40,885) and is kept in the tables.

![Map of the Rio Pardo and Taquari valleys with the flood extent along the rivers, flooded buildings in orange and boxes marking the seven town maps](docs/img/detoni2025_map_region.png)

![Two bar charts of flooded buildings per municipality, split into urban and rural census tracts, for the Taquari and the Rio Pardo valleys](docs/img/detoni2025_flooded_by_municipality.png)

![Dot chart of the share of buildings flooded in urban and rural census tracts per municipality, with Marques de Souza, Muçum, Roca Sales, Cruzeiro do Sul and Estrela above 40% urban](docs/img/detoni2025_share_flooded.png)

<details>
<summary>Seven town maps</summary>

![Map of Lajeado, Estrela, Arroio do Meio and Cruzeiro do Sul with a wide flood area along the Taquari River and flooded buildings in the riverside cores](docs/img/detoni2025_map_lajeado_estrela.png)

![Map of Encantado, Roca Sales and Muçum with the flood following the Taquari River and flooded buildings in the riverside cores](docs/img/detoni2025_map_encantado_mucum.png)

![Map of Santa Cruz do Sul and Vera Cruz with the flood along the Pardinho River and flooded buildings on the western edge of Santa Cruz do Sul](docs/img/detoni2025_map_santa_cruz.png)

![Map of Rio Pardo with the flood from the Jacuí and Pardo rivers and flooded buildings in the southwest of the town](docs/img/detoni2025_map_rio_pardo.png)

![Map of Candelária with the flood along the Pardo River east of the town](docs/img/detoni2025_map_candelaria.png)

![Map of Marques de Souza and Travesseiro with the flood along the Forqueta River](docs/img/detoni2025_map_marques_de_souza.png)

![Map of Sinimbu with a narrow flood area along the Pardinho River and flooded buildings in the town center](docs/img/detoni2025_map_sinimbu.png)

</details>

## Notes on the data

- **An approximation.** A flood extent comes from satellite images of one day and the footprints from a model; the counts are approximate values, not a damage survey. An address inside the extent was reached by the water on that day; it says nothing about how deep the water was or for how long.
- **People on addresses.** The population points spread each tract's census population over its addresses, so a tract half inside the extent counts about half its residents, weighted by where the dwellings are. The census counts residents where they live, not where they were during the flood.
- **Two sets of census tracts.** The general pipeline uses the 2022 tracts; the paper step keeps the 2010 tracts of the 2024 analysis, so its urban/rural split matches the published one.
- **One day's extent.** The extent of 6 May 2024 maps the water seen on that day; places flooded only before or after it are missing. For Porto Alegre, Possantti et al. (2024) also map the flood from the peak water level, which a next step can run as another case.

## Repository layout

```
pipeline.py              orchestrator (reach, figures, detoni2025, docs)
src/floods/
  config.py              paths from config/config.local.json
  cases.py               registered cases (flood extent + study area) and cases from the command line
  data.py                flood extent, 2022 census tracts, CNEFE, population points, footprints
  reach.py               what the water reached, by tract, neighborhood and municipality
  figures.py             map and chart of a case
  detoni2025.py          reproduction of Detoni et al. (2025): 2024 layers, tables, check against the paper
  figures_detoni2025.py  the paper's figures
  style.py               figure style: source line and repository name
  brand.py               visual identity (colors, palettes, Source Code Pro, layout); copied
                         from the author's brand repository, do not edit here
tests/                   synthetic unit tests + validation against the paper
assets/fonts/            Source Code Pro (SIL OFL)
```

## Next steps

- **Buildings for any case.** Open Buildings footprints for the whole state (or Overture buildings), so Porto Alegre and any other case count buildings too, and building heights (GlobalBuildingAtlas) to estimate the floor area reached.
- **Other extents.** The Porto Alegre flood by water level (Possantti et al., 2024) and Copernicus EMS rapid mapping extents for floods elsewhere in Brazil.

## Credits

Paper: Detoni, Faccin, Silveira, Rorato & Machado (2025). *Extreme weather events and their socio-spatial impacts on small cities in Rio Grande do Sul, Brazil.* Revista Brasileira de Gestão e Desenvolvimento Regional, 21(1).

Data: flood extent by [Possantti et al. (2024)](https://zenodo.org/records/11177244); [IBGE](https://www.ibge.gov.br/), 2010 and 2022 censuses and the national address register (CNEFE); BrazilPop (Possantti & Faccin, 2026), [doi:10.5281/zenodo.22918300](https://doi.org/10.5281/zenodo.22918300); [Google Open Buildings](https://sites.research.google/open-buildings/) (CC BY 4.0); DAER-RS; SPGG-RS. Figures use the Source Code Pro typeface (SIL Open Font License).

## License

GNU General Public License v3.0, see [LICENSE](LICENSE).
