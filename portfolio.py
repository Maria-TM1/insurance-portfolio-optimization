"""Reproduce the synthetic home insurance underwriting case study."""
import csv
from pathlib import Path

import matplotlib
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
TARGET = 4
REGIONAL_CAP = 220  # kEUR of total insured value, including existing policies
STRESS_CAP = 9000  # EUR of stressed claims, including existing policies
EXISTING_EXPOSURE = {"Coastal": 110, "Inland": 70, "Urban": 90}
EXISTING_STRESS = 3500


def main():
    with (ROOT / "applications.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    margin = np.array([
        float(row["premium_eur"]) - float(row["frequency"]) * float(row["severity_eur"])
        - float(row["expense_eur"]) for row in rows
    ])
    exposure = np.array([int(row["insured_value_keur"]) for row in rows])
    stress = np.array([int(row["stress_claims_eur"]) for row in rows])
    regions = {
        region: exposure * np.array([row["region"] == region for row in rows])
        for region in EXISTING_EXPOSURE
    }
    matrix = np.vstack([np.ones(len(rows)), stress, *regions.values()])
    upper = np.array([
        TARGET, STRESS_CAP - EXISTING_STRESS,
        *(REGIONAL_CAP - value for value in EXISTING_EXPOSURE.values()),
    ])

    def feasible(selection):
        return bool(np.all(matrix @ selection <= upper + 1e-8))

    result = milp(
        -margin, integrality=np.ones(len(rows)), bounds=Bounds(0, 1),
        constraints=LinearConstraint(matrix, -np.inf, upper),
        options={"mip_rel_gap": 0.0},
    )
    if not result.success:
        raise RuntimeError(result.message)
    optimised = np.rint(result.x).astype(int)
    order = np.argsort(-margin, kind="stable")
    naive = np.zeros(len(rows), dtype=int)
    naive[order[:TARGET]] = 1
    greedy = np.zeros(len(rows), dtype=int)
    for index in order:
        if margin[index] <= 0:
            break
        candidate = greedy.copy()
        candidate[index] = 1
        if feasible(candidate):
            greedy = candidate

    if not feasible(optimised) or margin @ optimised + 1e-8 < margin @ greedy:
        raise RuntimeError("Optimisation validation failed")

    methods = {"Margin only": naive, "Risk-aware greedy": greedy, "MILP": optimised}
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    with (out / "comparison.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["method", "policies", "margin_eur", "stress_eur",
                         *[f"{name}_exposure_keur" for name in regions], "feasible"])
        for name, selection in methods.items():
            writer.writerow([
                name, " ".join(row["id"] for row, selected in zip(rows, selection) if selected),
                round(float(margin @ selection), 2), EXISTING_STRESS + stress @ selection,
                *(EXISTING_EXPOSURE[region] + values @ selection
                  for region, values in regions.items()), feasible(selection),
            ])

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), layout="constrained")
    for ax, values, title in [
        (axes[0], [margin @ s for s in methods.values()], "Expected incremental margin (€)"),
        (axes[1], [EXISTING_STRESS + stress @ s for s in methods.values()], "Total stressed claims (€)"),
    ]:
        bars = ax.barh(list(methods), values, color=["#a15738", "#6a8793", "#06484a"])
        ax.bar_label(bars, fmt="%.0f", padding=4)
        ax.set_xlim(0, max(values) * 1.24)
        ax.set_title(title)
        ax.invert_yaxis()
    axes[1].axvline(STRESS_CAP, color="#26312e", linestyle="--", label="Stress limit")
    axes[1].legend(loc="lower right")
    fig.savefig(out / "comparison.png", dpi=160)
    fig.savefig(out / "comparison.svg")
    plt.close(fig)


if __name__ == "__main__":
    main()
