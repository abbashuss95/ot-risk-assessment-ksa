"""Pictures for the example report and the README: heat maps and the zone drawing.

Uses matplotlib 3.11 or newer, which joins Arabic letters and orders right-to-left text by itself.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from common import heat, level_of, zone_names  # noqa: E402

plt.rcParams["font.family"] = ["Noto Sans Arabic", "DejaVu Sans"]
plt.rcParams["svg.hashsalt"] = "ot-risk-assessment-ksa"
TEAL = "#0F6E6E"


def ar(text: str) -> str:
    return text


def t(lang: str, en: str, ar_text: str) -> str:
    return en if lang == "en" else ar(ar_text)


def heatmaps(m: dict, rows: list[dict], out: Path, lang: str) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), dpi=150)
    panels = [(t(lang, "Before the action plan", "قبل خطة المعالجة"), "l_before", "c"),
              (t(lang, "After the action plan", "بعد خطة المعالجة"), "l_after", "c_after")]
    for ax, (name, kl, kc) in zip(axes, panels, strict=True):
        grid = heat(rows, kl, kc)
        for lk in range(1, 6):
            for c in range(1, 6):
                lv = level_of(m, lk * c)
                ax.add_patch(plt.Rectangle((c - 0.5, lk - 0.5), 1, 1, facecolor="#" + lv["colour"],
                                           edgecolor="white", linewidth=2))
                n = grid[(lk, c)]
                if n:
                    ax.text(c, lk, str(n), ha="center", va="center", fontsize=16, fontweight="bold", color="#222222")
        ax.set_xlim(0.5, 5.5)
        ax.set_ylim(0.5, 5.5)
        ax.set_xticks(range(1, 6))
        ax.set_yticks(range(1, 6))
        ax.set_xlabel(t(lang, "Consequence", "الأثر"))
        ax.set_ylabel(t(lang, "Likelihood", "الاحتمالية"))
        ax.set_title(name, color=TEAL, fontweight="bold")
        ax.set_aspect("equal")
        for s in ax.spines.values():
            s.set_visible(False)
    fig.suptitle(t(lang, "Number of risks in each cell", "عدد المخاطر في كل خانة"), fontsize=10, color="#555555")
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, metadata={"Software": None})
    plt.close(fig)


# fixed layout for the example facility: zone -> (x, y, width)
LAYOUT = {
    "Internet": (0.2, 8.6, 2.6), "Z0": (3.4, 8.6, 4.0), "Z7": (8.0, 8.6, 3.2),
    "Z1": (3.4, 6.6, 4.0), "Z2": (3.4, 4.6, 4.0),
    "Z3": (0.2, 2.2, 3.4), "Z4": (4.0, 2.2, 3.4), "Z6": (7.8, 2.2, 3.4), "Z5": (0.2, 0.2, 3.4),
}
BOX_H = 1.3


def zone_drawing(m: dict, ex: dict, out: Path, lang: str) -> None:
    names = zone_names(ex)
    finals = {z: s["final"] for z, s in ex["slt"].items()}
    fig, ax = plt.subplots(figsize=(11, 7.2), dpi=150)
    centers = {}
    colours = {"Z0": "#E7E6E6", "Internet": "#E7E6E6", "Z1": "#D6EEF8", "Z2": "#DCEBDD", "Z3": "#FFF2CC",
               "Z4": "#FFF2CC", "Z5": "#F8D7D7", "Z6": "#FCE4D6", "Z7": "#EDE7F6"}
    for z, (x, y, w) in LAYOUT.items():
        if z == "Internet":
            label = t(lang, "Internet (vendors)", "الإنترنت (المورّدون)")
        else:
            en, ar_name = (n.split(" (")[0] for n in names[z])
            label = f"{z}  " + (en if lang == "en" else ar(ar_name))
        ax.add_patch(FancyBboxPatch((x, y), w, BOX_H, boxstyle="round,pad=0.05,rounding_size=0.15",
                                    facecolor=colours.get(z, "#FFFFFF"), edgecolor=TEAL, linewidth=1.6))
        ax.text(x + w / 2, y + BOX_H * 0.64, label, ha="center", va="center", fontsize=10.5, fontweight="bold")
        if z in finals:
            ax.text(x + w / 2, y + BOX_H * 0.26, f"SL-T {finals[z]}", ha="center", va="center", fontsize=9.5,
                    color=TEAL)
        elif z == "Z0":
            ax.text(x + w / 2, y + BOX_H * 0.26, t(lang, "outside scope", "خارج النطاق"), ha="center",
                    va="center", fontsize=9, color="#666666")
        centers[z] = (x + w / 2, y + BOX_H / 2, x, y, w)

    def edge(z, side):
        cx, cy, x, y, w = centers[z]
        return {"top": (cx, y + BOX_H), "bottom": (cx, y), "left": (x, cy), "right": (x + w, cy)}[side]

    routes = {"C1": ("Z0", "bottom", "Z1", "top"), "C2": ("Z1", "bottom", "Z2", "top"),
              "C3": ("Z2", "bottom", "Z3", "top"), "C4": ("Z2", "bottom", "Z4", "top"),
              "C5": ("Z2", "bottom", "Z6", "top"), "C6": ("Internet", "bottom", "Z1", "left"),
              "C7": ("Z3", "bottom", "Z5", "top"), "C8": ("Z7", "left", "Z0", "right")}
    for cid, a, b, *_ in ex["conduits"]:
        a_side, b_side = routes[cid][1], routes[cid][3]
        p1, p2 = edge(a, a_side), edge(b, b_side)
        if cid == "C3":
            p1 = (p1[0] - 1.2, p1[1])
        if cid == "C5":
            p1 = (p1[0] + 1.2, p1[1])
        if cid == "C6":
            p1 = (p1[0], p1[1])
            p2 = (p2[0], p2[1])
        ax.annotate("", xy=p2, xytext=p1, arrowprops={"arrowstyle": "<->", "color": "#444444", "lw": 1.4,
                                                      "shrinkA": 2, "shrinkB": 2})
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my, cid, ha="center", va="center", fontsize=8.5, color="#333333",
                bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": "#999999", "lw": 0.6})
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 10.2)
    ax.axis("off")
    ax.set_title(t(lang, "Zones and conduits (C = conduit)", "المناطق والقنوات (C = قناة)"), color=TEAL,
                 fontweight="bold", fontsize=13)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, metadata={"Software": None})
    plt.close(fig)
