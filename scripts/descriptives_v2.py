"""Descriptive statistics for the analysis sample v2 (Task 3, section B4).

Usage: python3 -I descriptives_v2.py <analysis_sample_v2.csv> <output_dir>

Whole-sample statistics only (mean, median, SD, N, missing). Group comparisons of the outcome are
the univariate step and are NOT computed here.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    d = pd.read_csv(sys.argv[1], dtype={"cik": str})
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    amt = pd.to_numeric(d["first_raise_amount_sold"], errors="coerce")
    raw_ln = np.log(amt.where(amt > 0))
    rows = {
        "follow_on_3y (Y)": d["follow_on_3y"],
        "studio (X, H1)": d["studio_d"],
        "yc (X, H1)": d["yc_d"],
        "studio_exec (X, H2; studio firms only)": d.loc[d["group"] == "studio", "studio_exec"],
        "first-raise amount, USD (raw, disclosed only)": amt.where(amt > 0),
        "ln_amount (winsorized 1/99, before mean-fill)": raw_ln.clip(raw_ln.quantile(0.01), raw_ln.quantile(0.99)),
        "amount_nd (not disclosed)": d["amount_nd"],
        "hub_CA": d["hub_CA"], "hub_NY": d["hub_NY"], "hub_MA": d["hub_MA"], "hub_WA": d["hub_WA"],
        "first_raise_year": d["first_raise_year"],
    }
    tab = pd.DataFrame({k: {"Mean": v.mean(), "Median": v.median(), "SD": v.std(), "N": int(v.notna().sum()),
                            "Missing": int(v.isna().sum())} for k, v in rows.items()}).T
    tab.to_csv(out / "descriptives_v2.csv")
    pd.set_option("display.float_format", lambda x: f"{x:,.3f}")
    print(f"Sample: {len(d):,} firms (studio {int(d.studio_d.sum())}, YC {int(d.yc_d.sum())}, controls {int((d.group=='control').sum())})")
    print(tab.to_string())
    print("\nIndustry groups (share of sample):")
    print((d["industry_group"].value_counts(normalize=True) * 100).round(1).head(8).to_string())
    print("\nFirst-raise year (count):")
    print(d["first_raise_year"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
