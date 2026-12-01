#!/usr/bin/env python3
"""Rebuild Week 13's paired slopes from the committed Pinal HOB cache.

Run from any directory; no network, MODFLOW executable, or model archive needed.
Eligibility matches Week 12: 1985 <= year < 2005, >=5 rows, >=10-year span.
Each site's observed and simulated slopes use exactly the same rows.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = ROOT / "data/cache/pinal_model_head_obs.csv"
    raw = pd.read_csv(source, dtype={"site": str})
    required = ["year", "observed", "simulated"]
    finite = np.isfinite(raw[required].to_numpy()).all(axis=1)
    period = raw.loc[finite & raw.year.ge(1985) & raw.year.lt(2005)]
    rows = []
    for site, group in period.groupby("site", sort=True):
        span = group.year.max() - group.year.min()
        if len(group) < 5 or span < 10:
            continue
        x = group.year.to_numpy() - 1985
        observed = np.polyfit(x, group.observed, 1)[0]
        simulated = np.polyfit(x, group.simulated, 1)[0]
        rows.append({
            "site": site, "row": int(group.row.iloc[0]),
            "col": int(group.col.iloc[0]), "n": len(group),
            "span_years": span, "observed_slope_ftyr": observed,
            "simulated_slope_ftyr": simulated, "gap_ftyr": observed - simulated,
        })
    paired = pd.DataFrame(rows)
    assert paired.site.is_unique and len(paired) > 0
    assert np.allclose(paired.gap_ftyr,
                       paired.observed_slope_ftyr - paired.simulated_slope_ftyr)
    output = ROOT / "data/week13_pinal_recovery_slopes.csv"
    paired.to_csv(output, index=False, float_format="%.10f")
    print(f"{output.name}: {len(paired)} sites; mean gap {paired.gap_ftyr.mean():.4f} ft/yr")
    print(f"Source: {source.relative_to(ROOT)}; excluded {int((~finite).sum())} nonfinite rows")


if __name__ == "__main__":
    main()
