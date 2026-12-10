"""Figures of a case: a map of what the water reached and a chart by place and by address kind."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

from . import style
from .reach import KIND_LABEL

FLOOD = style.PEACH
REACHED = style.ORANGE
HEALTH = style.CAT[1]     # rust
SCHOOL = style.CAT[0]     # green
LAND2 = "#ECE6DE"
BASIN = style.SAGE_DARK
BASIN_FILL = "#FAF8F5"   # the rest of the wider area, lighter than the municipalities
HEAD, FOOT = 1.5, 0.6
MIN_MAP_H = 4.6   # inches
SOURCE = "Source: flood extent {flood}; IBGE, Census 2022 and CNEFE 2022; BrazilPop{buildings}. Own calculations."


def _fmt(n):
    return f"{int(round(n)):,}"


def source(case, basin=False):
    """The source line; `basin`: the map outlines the hydrographic region."""
    flood = "Possantti et al. (2024)" if "Possantti" in case.flood_label else case.flood_label
    extra = "; Google Open Buildings v3" if case.buildings else ""
    if basin:
        extra += "; SEMA-RS, hydrographic regions"
    return SOURCE.format(flood=flood, buildings=extra)


def _legend(fig, handles, x, y, title=None, **kw):
    opts = dict(loc="upper left", bbox_to_anchor=(x, y), fontsize=8.5, title_fontsize=9, handlelength=1.2,
                alignment="left", labelspacing=0.7)
    opts.update(kw)
    leg = fig.legend(handles=handles, title=title, **opts)
    leg.get_title().set_fontweight("semibold")
    return leg


def _pct(p):
    """A share in whole percent, '<1%' for a share above zero that rounds to zero."""
    return "<1%" if 0 < p < 0.5 else f"{p:.0f}%"


def _label(entry):
    """A map label: a place name, or (name, dx, dy) to move it dx, dy km from the place's representative point."""
    return (entry, 0, 0) if isinstance(entry, str) else entry


def _stat_lines(s, has_buildings):
    """'What the water reached' lines from the summary table."""
    s = s.set_index("item")
    rows = []
    if "people" in s.index:
        rows.append(("People", "people"))
        rows.append(("Households", "households"))
    rows += [("Private dwellings", "private_dwelling"), ("Health facilities", "health"), ("Schools", "school")]
    if has_buildings:
        rows.append(("Buildings", "buildings"))
    out = []
    for label, k in rows:
        if k in s.index:
            out.append(f"{label}\n{_fmt(s.loc[k, 'reached'])} · {s.loc[k, 'pct']:.1f}%")
    return out


def map_case(case, mun, places, flood, cnefe, s, out, width=10.5, basin=None):
    """The study area, the flood extent and the addresses inside it, with the totals reached on the right.
    `places`: polygons indexed by name, where the names in case.labels are written. `basin`: a wider area (polygon
    in the same CRS) outlined around the study area; the map then covers both."""
    minx, miny, maxx, maxy = mun.total_bounds
    if basin is not None:
        bx0, by0, bx1, by1 = basin.bounds
        minx, miny, maxx, maxy = min(minx, bx0), min(miny, by0), max(maxx, bx1), max(maxy, by1)
    pad = 0.02 * max(maxx - minx, maxy - miny)
    frac = 0.66
    map_w = width * frac
    map_h = map_w * (maxy - miny + 2 * pad) / (maxx - minx + 2 * pad)
    map_h = max(map_h, MIN_MAP_H)   # a wide, short map still leaves room for the two legends on the right
    H = map_h + HEAD + FOOT + 0.2
    fig = plt.figure(figsize=(width, H))
    ax = fig.add_axes([0.01, (FOOT + 0.2) / H, frac, map_h / H])
    ax.set_anchor("N")
    if case.group_label:
        for g, color in zip(sorted(mun["group"].unique()), [style.LAND, LAND2] * len(mun)):
            mun[mun["group"] == g].plot(ax=ax, color=color, edgecolor="white", linewidth=0.6, zorder=0)
    else:
        mun.plot(ax=ax, color=style.LAND, edgecolor="white", linewidth=0.6, zorder=0)
    if basin is not None:
        b = gpd.GeoSeries([basin], crs=mun.crs)
        b.plot(ax=ax, color=BASIN_FILL, linewidth=0, zorder=-1)
        b.boundary.plot(ax=ax, color=BASIN, linewidth=1.1, zorder=3)
    gpd.GeoSeries([mun.union_all()], crs=mun.crs).boundary.plot(ax=ax, color=style.INK, linewidth=0.7, zorder=4)
    gpd.GeoSeries([flood], crs=mun.crs).plot(ax=ax, color=FLOOD, linewidth=0, zorder=1)
    hit = cnefe[cnefe["reached"]]
    dot = 0.5 if len(mun) > 5 else 0.6
    ax.scatter(hit["x"], hit["y"], s=dot, color=REACHED, linewidth=0, zorder=2, rasterized=True)
    h = hit[hit["cod_especie"] == 5]
    e = hit[hit["cod_especie"] == 4]
    ax.scatter(e["x"], e["y"], s=16, marker="^", color=SCHOOL, edgecolor="white", linewidth=0.5, zorder=5)
    ax.scatter(h["x"], h["y"], s=18, marker="P", color=HEALTH, edgecolor="white", linewidth=0.5, zorder=6)
    for name, dx, dy in map(_label, case.labels):
        if name not in places.index:
            continue
        p = places.loc[name].geometry.representative_point()
        ax.text(p.x + dx * 1000, p.y + dy * 1000, name, fontsize=8.5, fontweight="semibold", color=style.INK,
                ha="center", va="center", path_effects=style.halo(2.5), zorder=7)
    style.map_axes(ax, (minx, miny, maxx, maxy), pad=pad)
    km = 20 if (maxx - minx) > 60_000 else 5
    style.scalebar(ax, km=km, loc=(0.05, 0.03))
    x0 = 0.04 + frac
    handles = [Patch(facecolor=FLOOD, label="Flood extent"),
               Line2D([], [], marker="o", ls="", color=REACHED, markersize=3.5, label="Addresses reached"),
               Line2D([], [], marker="P", ls="", color=HEALTH, markeredgecolor="white", markersize=8,
                      label="Health facilities\nreached"),
               Line2D([], [], marker="^", ls="", color=SCHOOL, markeredgecolor="white", markersize=7,
                      label="Schools reached")]
    if basin is not None:
        handles += [Patch(facecolor=style.LAND, edgecolor=style.INK, linewidth=0.7,
                          label="Municipalities the\nflood reached"),
                    Line2D([], [], color=BASIN, linewidth=1.1, label=case.basin_label or "Wider area")]
    if case.group_label:
        groups = sorted(mun["group"].unique())
        handles += [Patch(facecolor=c, label=g) for g, c in zip(groups, [style.LAND, LAND2] * len(groups))]
    leg = _legend(fig, handles, x0, 1 - HEAD / H)
    fig.canvas.draw()
    y = leg.get_window_extent().transformed(fig.transFigure.inverted()).y0 - 0.35 / H
    stats = [Line2D([], [], ls="", label=t) for t in _stat_lines(s, case.buildings is not None)]
    _legend(fig, stats, x0, y, "Reached · share of the area", handlelength=0, handletextpad=0, fontsize=8.5,
            labelspacing=0.9)
    style.header(fig, f"What {case.event} reached in {case.the}{case.title}",
                 f"Census addresses (CNEFE 2022) inside the flood extent{case.observed}.")
    style.footer(fig, source(case, basin=basin is not None))
    style.save(fig, out)


def chart_case(case, table, s, out, top=12, width=11):
    """Left: people reached by municipality (or neighborhood), with the share of its residents. Right: the share of
    each kind of address reached, with the count."""
    unit = "municipality" if table["cd_mun"].nunique() > 1 else "neighborhood"
    value = "people_reached" if "people_reached" in table else "private_dwelling_reached"
    base = value[:-8]
    d = table[table[value] > 0].nlargest(top, value).sort_values(value)
    kinds = s[s["item"].isin(KIND_LABEL)].copy()
    kinds = kinds[kinds["total"] > 0].sort_values("pct")
    n = max(len(d), len(kinds))
    H = HEAD + FOOT + 0.75 + 0.27 * n
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(width, H), gridspec_kw={"width_ratios": [1, 1], "wspace": 0.85})
    fig.subplots_adjust(left=0.17, right=0.92, top=1 - (HEAD + 0.25) / H, bottom=(FOOT + 0.5) / H)
    y = np.arange(len(d)) + (n - len(d))
    a1.barh(y, d[value], color=REACHED, height=0.62)
    xmax = d[value].max() * 1.45
    for i, v, p in zip(y, d[value], d[f"pct_{base}"]):
        a1.text(v + xmax * 0.01, i, f"{_fmt(v)} · {_pct(p)}", va="center", fontsize=7.5, color=style.INK)
    a1.set_yticks(y)
    a1.set_yticklabels(d[unit], fontsize=8)
    a1.set_xlim(0, xmax)
    a1.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: _fmt(v)))
    what = "People" if base == "people" else "Private dwellings"
    a1.set_title(f"{what} reached, by {unit}\n(share of its total)", loc="left", fontsize=9.5,
                 fontweight="semibold", color=style.INK)
    y2 = np.arange(len(kinds)) + (n - len(kinds))   # top-aligned with the left panel
    a2.barh(y2, kinds["pct"], color=style.CAT[1], height=0.62)
    xmax2 = max(5, kinds["pct"].max() * 1.6)
    for i, p, r in zip(y2, kinds["pct"], kinds["reached"]):
        a2.text(p + xmax2 * 0.01, i, f"{p:.1f}% · {_fmt(r)}", va="center", fontsize=7.5, color=style.INK)
    a2.set_yticks(y2)
    a2.set_yticklabels([KIND_LABEL[k] for k in kinds["item"]], fontsize=8)
    a2.set_xlim(0, xmax2)
    a2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    a2.set_title("Addresses reached, by kind\n(share of each kind · count)", loc="left", fontsize=9.5,
                 fontweight="semibold", color=style.INK)
    for a in (a1, a2):
        a.xaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 2.5, 5, 10], integer=True))
        a.tick_params(axis="y", length=0)
        a.spines["left"].set_visible(False)
        a.grid(axis="y", visible=False)
        a.set_ylim(-0.6, n - 0.4)
    tot = s.set_index("item")
    lead = (f"{_fmt(tot.loc['people', 'reached'])} people" if "people" in tot.index
            else f"{_fmt(tot.loc['private_dwelling', 'reached'])} dwellings")
    sub = f"{lead} lived at addresses inside the flood extent{case.observed}"
    share = f"({tot.loc[base, 'pct']:.1f}% of the area's total)."
    style.header(fig, f"{case.title}: who and what the water reached",
                 sub + ("\n" if len(sub) + len(share) > 110 else " ") + share)
    style.footer(fig, source(case))
    style.save(fig, out)
