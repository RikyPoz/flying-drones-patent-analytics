"""Growth chart for Step 1: drone patent families per earliest priority year.

Run from anywhere:  python Step1/make_growth_chart.py
Writes Step1/figures/growth_families_per_year.pdf (appendix), _appendix.png and _deck.png (slide).

Data: families per priority_year, printed in Step0/3-DataExtractionAndCleaning.ipynb (cell 4)
of RikyPoz/flying-drones-patent-analytics, commit ec7c80e (main, 18 Dec 2026).
Sum = 118,448 families. 2023-24 are incomplete (publication lag), shaded, not used for growth.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

YEARS = list(range(2000, 2025))
FAMILIES = [76, 87, 88, 140, 121, 149, 183, 185, 255, 311, 368, 454, 585, 898, 1770,
            3793, 7302, 9895, 10719, 10490, 11747, 12484, 13070, 15122, 18156]
assert len(YEARS) == len(FAMILIES) and sum(FAMILIES) == 118_448
LAST_COMPLETE = 2022
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

# CAGRs recomputed from these counts must match the appendix (A4)
def cagr(a, b):
    return (FAMILIES[YEARS.index(b)] / FAMILIES[YEARS.index(a)]) ** (1 / (b - a)) - 1
assert round(cagr(2005, 2022) * 100, 1) == 30.1
assert round(cagr(2010, 2022) * 100, 1) == 34.6
assert round(cagr(2015, 2022) * 100, 1) == 19.3

DARK, BODY, MUTED, LINE = "#14213D", "#4A5568", "#6B7585", "#D5DBE3"
INCOMPLETE, BAND = "#BFD0E6", "#EEF1F5"
for f in fm.findSystemFonts():
    if "Inter" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Inter", "font.size": 15, "axes.edgecolor": LINE,
                     "axes.labelcolor": BODY, "xtick.color": BODY, "ytick.color": BODY})


def draw(path, width, height, dpi, bg, k=1.0):
    "k scales all text (1.0 for the slide, smaller for the appendix page)."
    fig, ax = plt.subplots(figsize=(width, height), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.axvspan(LAST_COMPLETE + 0.5, 2024.6, color=BAND, lw=0, zorder=0)
    colors = [DARK if y <= LAST_COMPLETE else INCOMPLETE for y in YEARS]
    ax.bar(YEARS, FAMILIES, width=0.72, color=colors, zorder=2)

    ax.annotate("76", (2000, 76), xytext=(0, 5), textcoords="offset points",
                ha="center", va="bottom", fontsize=14 * k, color=DARK, fontweight="semibold")
    ax.annotate("13,070", (2022.36, 13_070), xytext=(0, 5), textcoords="offset points",
                ha="right", va="bottom", fontsize=14 * k, color=DARK, fontweight="semibold")
    ax.text(2023.55, 19_300, "2023–24\nincomplete", ha="center", va="bottom",
            fontsize=12.5 * k, color=MUTED, linespacing=1.15)

    ax.set_xlim(1999.3, 2024.6)
    ax.set_ylim(0, 22_000)
    ax.set_xticks([2000, 2005, 2010, 2015, 2020, 2024])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_yticks([0, 5_000, 10_000, 15_000, 20_000])
    ax.grid(axis="y", color=LINE, lw=0.8, zorder=1)
    ax.set_ylabel("patent families per priority year", fontsize=14 * k)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=0, labelsize=13.5 * k)
    fig.tight_layout()
    fig.savefig(path, facecolor=bg)
    plt.close(fig)


# deck: shown at 1000 x 560 px on a light slide (rendered 2x); appendix: same chart, white
draw(OUT / "growth_families_per_year_deck.png", 10, 5.6, 200, "#FBFBF8")
draw(OUT / "growth_families_per_year.pdf", 7.2, 3.4, 300, "white", k=0.68)
draw(OUT / "growth_families_per_year_appendix.png", 7.2, 3.4, 300, "white", k=0.68)
print(f"Saved 3 files in {OUT}")
