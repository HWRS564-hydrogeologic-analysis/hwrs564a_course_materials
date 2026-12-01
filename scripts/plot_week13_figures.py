#!/usr/bin/env python3
"""Rebuild the static Week 13 lecture figures from committed Pinal data.

Run `python scripts/plot_week13_figures.py` from any directory.
Lecture code examples have no dependency on this script or a hidden setup cell.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/week13"
OUT.mkdir(parents=True, exist_ok=True)

def week13_tue_statistical_evidence():
    paired = pd.read_csv(ROOT / "data/week13_pinal_recovery_slopes.csv")
    gap = paired.gap_ftyr.to_numpy()
    mean_gap = gap.mean()
    B = 5000
    rng = np.random.default_rng(56413)
    boot_means = np.array([rng.choice(gap, size=len(gap), replace=True).mean() for _ in range(B)])
    ci_low, ci_high = np.quantile(boot_means, [0.025, 0.975])
    null_rng = np.random.default_rng(130564)
    null_means = np.array([(gap * null_rng.choice([-1, 1], size=len(gap))).mean() for _ in range(B)])
    p_value = (np.count_nonzero(np.abs(null_means) >= abs(mean_gap)) + 1) / (B + 1)
    BLUE, RED = "#0C234B", "#AB0520"
    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})

    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.hist(gap, bins=25, color=BLUE, alpha=0.85)
    ax.axvline(0, color="0.4", lw=1, label="equal slopes")
    ax.axvline(mean_gap, color=RED, ls="--", lw=2, label=f"mean {mean_gap:+.2f} ft/year")
    ax.set(xlabel="observed − simulated recovery slope (ft/year)", ylabel="sites")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "week13_tue_statistical_evidence_01.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    axes[0].hist(gap, bins=25, color=BLUE)
    axes[0].set(xlabel="site difference (ft/year)", ylabel="sites", title="Observed differences")
    axes[1].hist(boot_means, bins=35, color=BLUE)
    axes[1].axvline(ci_low, color=RED, ls="--")
    axes[1].axvline(ci_high, color=RED, ls="--")
    axes[1].set(xlabel="resampled mean (ft/year)", ylabel="bootstrap replicates", title="Estimated means")
    fig.tight_layout()
    fig.savefig(OUT / "week13_tue_statistical_evidence_02.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.hist(null_means, bins=35, color="0.65")
    ax.axvline(mean_gap, color=RED, ls="--", label=f"observed mean {mean_gap:+.2f}")
    ax.axvline(-abs(mean_gap), color=RED, ls=":", label="equally extreme opposite tail")
    ax.set(xlabel="mean under sign-flip null model (ft/year)", ylabel="simulations")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "week13_tue_statistical_evidence_03.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
def week13_thu_regression_evaluation():
    heads = pd.read_csv(ROOT / "data/cache/pinal_model_head_obs.csv")
    paired = pd.read_csv(ROOT / "data/week13_pinal_recovery_slopes.csv")
    one = heads.loc[heads.site.eq("A3273OC") & heads.year.ge(1985) & heads.year.lt(2005)].sort_values("year")
    x = one.year.to_numpy() - 1985
    b_obs, a_obs = np.polyfit(x, one.observed, 1)
    b_sim, a_sim = np.polyfit(x, one.simulated, 1)
    fitted = a_obs + b_obs * x
    residual = one.observed.to_numpy() - fitted
    error = one.simulated.to_numpy() - one.observed.to_numpy()
    BLUE, RED = "#0C234B", "#AB0520"
    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False})

    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.scatter(one.year, one.observed, color=BLUE, s=25, label="observed head")
    ax.plot(one.year, one.simulated, color=RED, ls="-", marker="s", ms=3, label="simulated head")
    ax.plot(one.year, fitted, color=BLUE, ls="--", label=f"observed trend {b_obs:+.2f} ft/year")
    ax.plot(one.year, a_sim + b_sim*x, color=RED, ls=":", label=f"simulated trend {b_sim:+.2f} ft/year")
    ax.set(xlabel="year", ylabel="head elevation (ft)", title="A3273OC: 36 observations, 1988.83–2004.89")
    ax.legend(frameon=False, ncol=2, fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT / "week13_thu_regression_evaluation_01.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    axes[0].scatter(one.year, residual, color=BLUE, s=24)
    axes[0].set(xlabel="year", ylabel="trend residual (ft)")
    axes[1].scatter(fitted, residual, color=BLUE, s=24)
    axes[1].set(xlabel="fitted head (ft)", ylabel="trend residual (ft)")
    for ax in axes: ax.axhline(0, color="0.5", lw=1)
    fig.tight_layout()
    fig.savefig(OUT / "week13_thu_regression_evaluation_02.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    obs = np.linspace(100, 200, 20)
    sim = obs + 50
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    axes[0].plot(obs, sim, "o", color=BLUE)
    axes[0].plot([100, 250], [100, 250], color="0.5", ls="--", label="1:1 agreement")
    axes[0].set(xlabel="observed head (ft)", ylabel="simulated head (ft)", title="Synthetic: r = 1; RMSE = 50 ft")
    axes[0].set_aspect("equal", adjustable="box")
    axes[0].legend(frameon=False, fontsize=10)
    axes[1].scatter(one.year, error, color=BLUE, s=24)
    axes[1].axhline(0, color="0.5", lw=1)
    axes[1].set(xlabel="year", ylabel="simulated − observed head (ft)", title="Pinal site A3273OC")
    fig.tight_layout()
    fig.savefig(OUT / "week13_thu_regression_evaluation_03.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    week13_tue_statistical_evidence()
    week13_thu_regression_evaluation()
    print(f"Wrote six lecture figures to {OUT}")
