"""Two plain-language charts for the README (study 02).

1. 24-month default rate by year of origination (results/data_summary.csv)
2. 2024 loans: projected default rate by credit score and down payment
   (results/proj_pd_grid_fico_ltv.csv, produced by project.py)

Usage: uv run python studies/02_credit_risk/src/context_charts.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

OUT = Path(__file__).resolve().parents[1] / "results"
TEXT, TEXT2, BLUE = "#191919", "#666666", "#257de0"
RAMP = LinearSegmentedColormap.from_list("blue", ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#0f4a96", "#0e3d7e"])
plt.rcParams.update({"font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.edgecolor": "#cccccc"})


def vintage_chart() -> None:
    s = pd.read_csv(OUT / "data_summary.csv", index_col=0)
    rate = pd.to_numeric(s.loc["default_rate_24m"]) * 100
    years = [str(c) for c in rate.index]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    bars = ax.bar(years, rate.values, color=BLUE, width=0.55)
    for b, v in zip(bars, rate.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v:.1f}%", ha="center", va="bottom", fontsize=10, color=TEXT)
    ax.set_ylabel("Defaulted within 2 years (%)")
    ax.set_ylim(0, rate.max() * 1.25)
    ax.spines[["top", "right"]].set_visible(False)
    ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True)
    ax.set_title("US mortgages: share of loans in default within 2 years,\nby year the loan was made (Freddie Mac sample, 50,000 loans per year)", fontsize=10, loc="left")
    ax.annotate("2008 crisis", xy=(0, rate.iloc[0]), xytext=(0.55, rate.iloc[0] * 0.88), fontsize=9, color=TEXT2,
                arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
    fig.tight_layout(); fig.savefig(OUT / "default_rate_by_vintage.png", dpi=200); plt.close(fig)


def heatmap() -> None:
    g = pd.read_csv(OUT / "proj_pd_grid_fico_ltv.csv", index_col=0)
    rows = ["780+", "740-779", "700-739", "660-699", "620-659"]  # <620: too few loans
    cols = ["<=60", "60-80", "80-90", "90-95", ">95"]
    m = g.loc[rows, cols].astype(float).values * 100
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.imshow(m, cmap=RAMP, aspect="auto", vmin=0, vmax=np.nanmax(m))
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            ax.text(j, i, f"{v:.1f}%", ha="center", va="center", fontsize=9.5,
                    color="white" if v > np.nanmax(m) * 0.45 else TEXT)
    ax.set_xticks(range(5), ["40%+", "20-40%", "10-20%", "5-10%", "under 5%"])
    ax.set_yticks(range(5), ["780+ (excellent)", "740-779", "700-739", "660-699", "620-659 (fair)"])
    ax.set_xlabel("Down payment (share of the home's price paid upfront)")
    ax.set_ylabel("Credit score (FICO)")
    ax.set_title("2024 loans: projected chance of default within 2 years", fontsize=10, loc="left")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, 5, 1), minor=True); ax.set_yticks(np.arange(-.5, 5, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="minor", length=0)
    fig.tight_layout(); fig.savefig(OUT / "pd_heatmap_2024.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    vintage_chart()
    heatmap()
