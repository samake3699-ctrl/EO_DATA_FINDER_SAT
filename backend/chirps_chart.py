
from pathlib import Path
from calendar import month_name

import matplotlib.pyplot as plt

from analysis_results import get_chirps_results


DATA_DIR = Path(__file__).parent / "data" / "chirps"


def generate_chirps_chart(year=2025, month=10):
    # Read the calculated rainfall results
    result = get_chirps_results(year, month)

    primary = result["primaryReference"]
    secondary = result["secondaryReference"]
    observed = result["observedRainfallMm"]

    labels = [
        f"Average\n{primary['period']}",
        f"Average\n{secondary['period']}",
        f"{month_name[month]}\n{year}",
    ]

    values = [
        primary["averageMm"],
        secondary["averageMm"],
        observed,
    ]

    colors = ["#297a59", "#65a67b", "#e69a45"]

    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.bar(
        labels, values, color=colors, width=0.55
    )

    ax.bar_label(
        bars, fmt="%.2f mm", padding=5
    )

    ax.set_title(
        f"CHIRPS Rainfall Comparison - "
        f"{month_name[month]} {year}\n"
        "Sikasso, Mali"
    )

    ax.set_ylabel("Monthly rainfall (mm)")
    ax.set_ylim(0, max(values) * 1.25)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)

    fig.text(
        0.5, 0.02,
        f"Source: CHIRPS v3 | "
        f"{month_name[month]} {year} | "
        "Sikasso pilot point",
        ha="center",
        fontsize=9
    )

    fig.tight_layout(rect=[0, 0.05, 1, 1])

    output_path = (
        DATA_DIR /
        f"sikasso_chirps_comparison_{year}_{month:02d}.png"
    )

    fig.savefig(output_path, dpi=180)
    plt.close(fig)

    return output_path


if __name__ == "__main__":
    path = generate_chirps_chart(2026, 10)
    print("Chart saved:", path)
