from pathlib import Path

import os
import tempfile

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault(
    "MPLCONFIGDIR",
    str(Path(tempfile.gettempdir()) / "ecom_growth_agent_matplotlib"),
)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


OUTPUT_PATH = ROOT / "assets" / "error_analysis.png"


def add_box(ax, xy, width, height, title, lines, facecolor, edgecolor):
    box = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.035,rounding_size=0.025",
        linewidth=2.6,
        edgecolor=edgecolor,
        facecolor=facecolor,
    )
    ax.add_patch(box)

    x, y = xy
    ax.text(
        x + width / 2,
        y + height - 0.08,
        title,
        ha="center",
        va="top",
        fontsize=19,
        fontweight="bold",
        color="#111827",
    )
    ax.text(
        x + width / 2,
        y + height / 2 - 0.035,
        "\n".join(lines),
        ha="center",
        va="center",
        fontsize=18,
        fontweight="semibold",
        color="#243044",
        linespacing=1.55,
    )


def main():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=160)
    fig.patch.set_facecolor("#f7f8fb")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.94,
        "Error Taxonomy Analysis",
        ha="center",
        va="center",
        fontsize=36,
        fontweight="bold",
        color="#111827",
    )

    add_box(
        ax,
        (0.045, 0.56),
        0.30,
        0.28,
        "Current V1 Distribution",
        ["OTHER = 27.5%"],
        "#fff7ed",
        "#f97316",
    )

    add_box(
        ax,
        (0.675, 0.54),
        0.30,
        0.32,
        "Proposed V2 Distribution",
        [
            "HUMAN_REFERENCE_GAP = 10",
            "UNCLEAR_ACTIONABILITY = 1",
            "OTHER = 0",
        ],
        "#ecfdf5",
        "#10b981",
    )

    ax.text(
        0.5,
        0.735,
        "OTHER (27.5%)",
        ha="center",
        va="center",
        fontsize=24,
        fontweight="bold",
        color="#374151",
    )

    down_arrow = FancyArrowPatch(
        (0.5, 0.685),
        (0.5, 0.59),
        arrowstyle="-|>",
        mutation_scale=42,
        linewidth=4.2,
        color="#4b5563",
    )
    ax.add_patch(down_arrow)

    ax.text(
        0.5,
        0.415,
        "HUMAN_REFERENCE_GAP (10)\nUNCLEAR_ACTIONABILITY (1)",
        ha="center",
        va="center",
        fontsize=20,
        fontweight="semibold",
        color="#374151",
        linespacing=1.55,
    )

    bottom_box = FancyBboxPatch(
        (0.22, 0.105),
        0.56,
        0.17,
        boxstyle="round,pad=0.035,rounding_size=0.025",
        linewidth=2.6,
        edgecolor="#2563eb",
        facecolor="#eff6ff",
    )
    ax.add_patch(bottom_box)
    ax.text(
        0.5,
        0.21,
        "Expected OTHER Share",
        ha="center",
        va="center",
        fontsize=23,
        fontweight="bold",
        color="#1e3a8a",
    )
    ax.text(
        0.5,
        0.15,
        "27.5% \u2192 0.0%",
        ha="center",
        va="center",
        fontsize=31,
        fontweight="bold",
        color="#1d4ed8",
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PATH, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
