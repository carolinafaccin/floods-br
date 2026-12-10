# The cases

What each registered case reached, with its tables and figures (see the [README](../README.md) for the method and how to run a case). Possantti et al. (2024) published, in successive versions of their database, every extent of the May 2024 flood they mapped over the Guaíba hydrographic region. Each one is a registered case over every municipality it touches, and the regional cases cut one of them to a study area. The study areas differ, so compare the counts, not the shares.

| Case (`--case`) | Flood extent (Possantti et al., 2024) | Municipalities | Flooded km² | People reached | Households | Health facilities | Schools |
|---|---|---|---|---|---|---|---|
| `guaiba_region` | 6 May: Sentinel-2 water, validated by eye, and Planet/SkySat in the Taquari, Pardo and Caí valleys (v0.4, the extent of the 2024 analysis) | 114 | 4,086 | 551,748 (9.7%) | 217,422 | 613 | 541 |
| `guaiba_ada` | Area directly affected on 6 and 8 May, water and mud (v1.4) | 175 | 6,086 | 630,922 (9.4%) | 244,356 | 626 | 586 |
| `guaiba_planet` | 6 May: Planet and SkySat images, elevation model and field points, the whole region (v1.4) | 175 | 6,610 | 626,374 (9.3%) | 242,621 | 606 | 580 |
| `guaiba_sentinel` | 6 May: Sentinel-2 water, validated (v1.4) | 58 | 3,272 | 480,218 (10.3%) | 188,921 | 467 | 432 |
| `sinos_gravatai` | 8 May: Sentinel-2 water, validated, upper Sinos and Gravataí (v1.4) | 11 | 185 | 904 (0.1%) | 352 | 0 | 0 |
| `guaiba_simulated` | HEC-RAS simulation for 5.50 m at the Mauá pier, a model, not an observation (v1.4) | 86 | 4,876 | 951,953 (17.4%) | 375,300 | 904 | 907 |
| `porto_alegre` | as `guaiba_region` | 1 | 123 | 139,349 (10.4%) | 60,738 | 244 | 194 |
| `porto_alegre_peak` | Porto Alegre at the peak water level, 5.30 m at the Mauá pier (v1.4) | 1 | 137 | 153,661 (11.5%) | 67,088 | 243 | 203 |
| `valleys` | as `guaiba_region` | 59 | 1,507 | 63,656 (8.1%) | 25,539 | 114 | 98 |
| `cai_valley` | as `guaiba_region` | 19 | 192 | 20,015 (10.8%) | 7,787 | 44 | 33 |
| `central_region` | as `guaiba_ada` | 26 | 1,885 | 4,224 (0.8%) | 1,587 | 2 | 4 |

The database also has the mud seen by Sentinel-2 on 6 May (part of the area directly affected), the unvalidated Sentinel-2 water, a map of flow severity, the historical Porto Alegre floods (1941, 1967, 2015, 2023) and Porto Alegre at simulated levels from 5.00 to 7.00 m; any of them runs with `--flood <database> --layer <layer>`. Version 0.4 (May 2024) mapped only the Taquari, Pardo and Caí valleys from Planet and SkySat; version 1.4 (January 2025) extends that mapping to the whole region, from Santa Maria to the Guaíba, and adds the 8 May images. Its GeoPackage goes in `sources_dir` under `possantti/cheias_rhguaiba_2024/v1.4/t0/`.

## Guaíba hydrographic region

`python pipeline.py --case guaiba_region`: the extent of the 2024 analysis over the 114 municipalities it touches, from Santa Maria to Porto Alegre and up the Taquari to the Serra. Canoas had the most people reached (148,896, 43% of the city), ahead of Porto Alegre (139,349) and São Leopoldo (76,060, 35%); Eldorado do Sul had the highest share (81%, 32,066 people). A tenth of the region's health facilities (613) and schools (541) were inside the extent.

![Map of the whole Guaíba hydrographic region, outlined, and the 114 municipalities touched by the flood extent of 6 May 2024, from Santa Maria in the west to Porto Alegre in the east, with the water along the Jacuí, Vacacaí, Pardo, Taquari, Caí and Sinos rivers and the addresses reached in orange, densest in Canoas, Porto Alegre and São Leopoldo; on the right, 551,748 people, 217,422 households, 251,477 private dwellings, 613 health facilities and 541 schools reached](img/guaiba_region_map.png)

![Two bar charts for the Guaíba hydrographic region: people reached by municipality, led by Canoas (148,896, 43%), Porto Alegre, São Leopoldo and Eldorado do Sul (81%); and the share of each kind of address reached, between 8% and 12% except farms (3%)](img/guaiba_region_reached.png)

The area directly affected of version 1.4 (`--case guaiba_ada`) reaches 630,922 people in 175 municipalities. It adds the Paranhana valley (Igrejinha, 9,798 people; Rolante, 5,033; Três Coroas, 3,921), the Gravataí (Alvorada, 16,772; Gravataí, 8,800; Cachoeirinha, 8,483) and more of the Sinos (São Leopoldo, 90,975; Novo Hamburgo, 26,660), but it has 115,812 people in Porto Alegre, 23,536 fewer than the Sentinel-2 water of 6 May. The extent seen only by Sentinel-2 on 6 May (`guaiba_sentinel`) misses the valleys upstream and reaches 480,218 people. The HEC-RAS simulation for 5.50 m, a level slightly above the 5.30 m mapped for the peak in Porto Alegre, reaches 951,953 people, 249,314 of them in Porto Alegre.

## Porto Alegre

`python pipeline.py --case porto_alegre`: the extent of 6 May 2024 over the city's 2,748 census tracts (2022). It covers 122.6 km², including the islands of the Jacuí delta.

![Map of Porto Alegre with the flood extent of 6 May 2024 along the Guaíba lake and the Jacuí delta, covering the islands and the north of the city, and the census addresses reached in orange, densest in Humaitá, Farrapos, Sarandi and Menino-Deus; on the right, 139,349 people, 60,738 households, 75,523 private dwellings, 244 health facilities and 194 schools reached](img/porto_alegre_map.png)

![Two bar charts for Porto Alegre: people reached by neighborhood, led by Sarandi, Menino-Deus, Farrapos and Humaitá, the last two entirely; and the share of each kind of address reached, highest for shops, offices and services (24%), collective dwellings, schools and health facilities, and 11% for private dwellings](img/porto_alegre_reached.png)

| Reached | Count | Share of the city |
|---|---|---|
| People | 139,349 | 10.4% |
| Households (occupied private dwellings) | 60,738 | 10.9% |
| Private dwellings (CNEFE addresses) | 75,523 | 11.3% |
| Shops, offices and services (other purposes) | 14,469 | 24.4% |
| Health facilities | 244 | 15.6% |
| Schools | 194 | 17.0% |

Seven neighborhoods had at least 90% of their residents inside the extent: Anchieta, Arquipélago, Farrapos, Humaitá, Navegantes, Praia de Belas and São Geraldo. The most people reached were in Sarandi (26,991, 52%), Menino-Deus (19,166, 69%), Farrapos (17,591) and Humaitá (12,744). Centro Histórico holds 109 of the 244 health facilities reached. There are no footprints for Porto Alegre yet, so this case counts addresses and people, not buildings.

At the peak water level (`--case porto_alegre_peak`, 5.30 m at the Mauá pier, a hydrostatic estimate on the terrain by Possantti et al.), 153,661 people (11.5%) and 67,088 households were inside the water. The peak adds the south of the city, Ponta Grossa (6,289 people, 70%), Belém Novo (3,893) and Serraria, and more of Cidade Baixa (9,468, 73%), and leaves a little less of Sarandi and Menino-Deus than the 6 May image.

## Rio Pardo and Taquari valleys

`python pipeline.py --case valleys`: the same extent over the 59 municipalities of the two COREDE regions, now with the 2022 census and the addresses, and with the footprints of the paper.

![Map of the 59 municipalities of the Rio Pardo and Taquari valleys with the flood extent along the Taquari, Pardo, Pardinho and Jacuí rivers and the addresses reached in orange, densest around Lajeado and Estrela; on the right, 63,656 people, 25,539 households, 114 health facilities, 98 schools and 43,600 buildings reached](img/valleys_map.png)

![Two bar charts for the Rio Pardo and Taquari valleys: people reached by municipality, led by Estrela, Venâncio Aires and Lajeado, with the highest shares in Muçum and Cruzeiro do Sul (over 40%); and the share of each kind of address reached, between 6% and 10% except farms (3%)](img/valleys_reached.png)

| Reached | Count | Share of the valleys |
|---|---|---|
| People | 63,656 | 8.1% |
| Households | 25,539 | 8.2% |
| Private dwellings (CNEFE addresses) | 31,296 | 8.5% |
| Health facilities | 114 | 9.3% |
| Schools | 98 | 7.4% |
| Buildings (Open Buildings) | 43,600 | 8.7% |

The building count matches the paper (43,591 published; the general pipeline places each footprint in a 2022 tract, the paper in a 2010 one). The Taquari valley had nearly twice the people reached of the Rio Pardo valley (41,161 against 22,495). **The 2024 Open Buildings extract does not fully cover 17 of the 59 municipalities of the valleys**: it leaves them out, wholly or in part, at the edges of the region. The building counts here and in the paper therefore miss the buildings of those parts; in two of them, Taquari and General Câmara, the water reached about 2,200 people, whom the address and people counts include.

## Caí valley

`python pipeline.py --case cai_valley`: the extent of the 2024 analysis over the 19 municipalities of the Vale do Caí COREDE region. 20,015 people (10.8%) were reached, most in São Sebastião do Caí (8,336, 34% of the town), Montenegro (6,459) and Bom Princípio (3,020, 23%), with 44 health facilities and 33 schools.

## Central Rio Grande do Sul (Santa Maria and Cachoeira do Sul)

`python pipeline.py --case central_region`: the area directly affected over the 26 municipalities of the Central (Santa Maria) and Jacuí Centro (Cachoeira do Sul) COREDE regions, the only extent that maps the Jacuí, Vacacaí and Vacacaí-Mirim valleys from Planet and SkySat. The water covered 1,885 km², but it stayed mostly on floodplains and fields: 4,224 people (0.8%) were reached, in Cachoeira do Sul (1,327), São Sepé (643), Agudo (594), Restinga Sêca (525) and Santa Maria (505), and farms are the address kind most reached (1.7%). On the extent of the 2024 analysis, which there has only the Sentinel-2 water, the same area has 1,718 people.

## Sinos and Gravataí valleys, 8 May

`python pipeline.py --case sinos_gravatai`: the validated Sentinel-2 water of 8 May covers 185 km² of the upper Sinos (Sapiranga, Parobé, Taquara) and the Gravataí wetlands, where few people live: 904 were reached. The lower Sinos (São Leopoldo, Novo Hamburgo) and the Gravataí towns are in the area directly affected of `guaiba_ada`.

## Figures of the other cases

![Map of the 175 municipalities touched by the area directly affected of 6 and 8 May 2024, wider than the 6 May extent, reaching up the Taquari-Antas, the Paranhana and the Gravataí; on the right, 630,922 people, 244,356 households, 626 health facilities and 586 schools reached](img/guaiba_ada_map.png)

![Two bar charts for the area directly affected: people reached by municipality, led by Canoas, Porto Alegre and São Leopoldo, with Igrejinha, Alvorada, Gravataí and Cachoeirinha in the top twelve; and the share of each kind of address reached](img/guaiba_ada_reached.png)

![Map of Porto Alegre with the flood extent at the peak water level of 5.30 m, covering the north, the islands, the Centro and Menino-Deus and the southern shore down to Lami; on the right, 153,661 people, 67,088 households, 243 health facilities and 203 schools reached](img/porto_alegre_peak_map.png)

![Two bar charts for Porto Alegre at the peak level: people reached by neighborhood, led by Sarandi, Menino-Deus, Farrapos (100%) and Humaitá (99%); and the share of each kind of address reached, highest for shops, offices and services (25%)](img/porto_alegre_peak_reached.png)

![Map of the 19 municipalities of the Caí valley with the flood along the Caí river from Feliz to Montenegro and the addresses reached around São Sebastião do Caí and Montenegro; on the right, 20,015 people, 7,787 households, 44 health facilities and 33 schools reached](img/cai_valley_map.png)

![Two bar charts for the Caí valley: people reached by municipality, led by São Sebastião do Caí (34%), Montenegro and Bom Princípio; and the share of each kind of address reached, between 5% and 18%](img/cai_valley_reached.png)

![Map of central Rio Grande do Sul, the Central and Jacuí Centro regions, with the area directly affected along the Jacuí, Vacacaí and Vacacaí-Mirim rivers between Santa Maria, Agudo and Cachoeira do Sul and few addresses reached; on the right, 4,224 people, 1,587 households, 2 health facilities and 4 schools reached](img/central_region_map.png)

![Two bar charts for central Rio Grande do Sul: people reached by municipality, led by Cachoeira do Sul, São Sepé, Agudo, Restinga Sêca and Santa Maria, all under 6%; and the share of each kind of address reached, highest for farms (1.7%)](img/central_region_reached.png)

![Map of the 11 municipalities touched by the water seen on 8 May 2024 in the upper Sinos, from Sapiranga to Taquara, and in the Gravataí wetlands between Gravataí and Viamão; on the right, 904 people reached and no health facility or school](img/sinos_gravatai_map.png)

![Two bar charts for the 8 May extent: people reached by municipality, led by Sapiranga and Gravataí, all under 1%; and the share of each kind of address reached, all under 1%](img/sinos_gravatai_reached.png)

![Map of the 86 municipalities touched by the HEC-RAS simulation for 5.50 m at the Mauá pier, with the water along the Jacuí, Taquari, Caí, Sinos and Gravataí and the Guaíba shore; on the right, 951,953 people, 375,300 households, 904 health facilities and 907 schools reached](img/guaiba_simulated_map.png)

![Two bar charts for the simulated flood: people reached by municipality, led by Porto Alegre, Canoas, São Leopoldo and Alvorada; and the share of each kind of address reached, between 15% and 21% except farms (6%)](img/guaiba_simulated_reached.png)
