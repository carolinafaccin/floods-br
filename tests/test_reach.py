"""Unit tests of the general overlay on synthetic data."""
import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from floods import reach
from floods.cases import Case

FLOOD = box(0, 0, 1, 1)   # covers the left half of tract A


def _tracts():
    return gpd.GeoDataFrame({"cd_setor": ["A", "B"], "cd_mun": ["1", "1"], "municipality": ["M", "M"],
                             "neighborhood": ["N1", "N2"], "group": ["M", "M"], "urban": [True, False]},
                            geometry=[box(0, 0, 2, 1), box(2, 0, 4, 1)], crs=31982)


def _inputs():
    cnefe = pd.DataFrame({"cd_setor": ["A", "A", "A", "B"], "cod_especie": [1, 1, 5, 1],
                          "x": [0.5, 1.5, 0.2, 3.0], "y": [0.5, 0.5, 0.5, 0.5]})
    cnefe["reached"] = reach.inside(FLOOD, cnefe["x"], cnefe["y"])
    points = pd.DataFrame({"cd_setor": ["A", "A", "B"], "people": [3.0, 2.0, 4.0], "households": [1.0, 1.0, 2.0],
                           "x": [0.5, 1.5, 3.0], "y": [0.5, 0.5, 0.5]})
    points["reached"] = reach.inside(FLOOD, points["x"], points["y"])
    b = gpd.GeoDataFrame({"x": [0.9, 1.5, 3.0], "y": [0.5, 0.5, 0.5]},
                         geometry=[box(0.8, 0.4, 1.2, 0.6), box(1.4, 0.4, 1.6, 0.6), box(2.9, 0.4, 3.1, 0.6)],
                         crs=31982)
    b = reach.flag_buildings(b, FLOOD)
    b["cd_setor"] = reach.assign_tract(b, _tracts())
    return cnefe, points, b


def test_by_tract_counts():
    cnefe, points, b = _inputs()
    t = reach.by_tract(_tracts(), FLOOD, cnefe, points, b).set_index("cd_setor")
    assert t.loc["A", "private_dwelling"] == 2 and t.loc["A", "private_dwelling_reached"] == 1
    assert t.loc["A", "health_reached"] == 1 and t.loc["A", "addresses_reached"] == 2
    assert t.loc["A", "people"] == 5 and t.loc["A", "people_reached"] == 3
    assert t.loc["B", "people_reached"] == 0 and t.loc["B", "addresses"] == 1
    # the footprint straddling the edge counts (touches), its centroid is inside too; the one at x=1.5 does not
    assert t.loc["A", "buildings"] == 2 and t.loc["A", "buildings_reached"] == 1
    assert abs(t.loc["A", "flooded_km2"] - 1e-6) < 1e-12


def test_summary_and_shares():
    cnefe, points, b = _inputs()
    t = reach.by_tract(_tracts(), FLOOD, cnefe, points, b)
    s = reach.summary(t, Case(slug="x", title="X", flood=None)).set_index("item")
    assert s.loc["people", "reached"] == 3 and s.loc["people", "total"] == 9
    assert s.loc["people", "pct"] == round(100 * 3 / 9, 2)
    m = reach.aggregate(t, ["cd_mun"])
    assert m.loc[0, "pct_private_dwelling"] == round(100 / 3, 2)
