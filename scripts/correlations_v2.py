"""Correlation matrix for the analysis sample v2 (slide 39, rung 3: signs and collinearity).

Usage: python3 -I correlations_v2.py <analysis_sample_v2.csv> <output_dir>

Pearson correlations between Y, the X variables and the controls; lists every pair with |rho| > 0.6
and reports variance inflation factors (VIF) for the regressors of the main model (columns 2).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

VARS = ["follow_on_3y", "studio_d", "yc_d", "ln_amount", "amount_nd", "hub_CA", "hub_NY", "hub_MA", "hub_WA",
        "first_raise_year"]
REGRESSORS = ["studio_d", "yc_d", "ln_amount", "amount_nd", "hub_CA", "hub_NY", "hub_MA", "hub_WA"]


def vif(df, cols):
    X = df[cols].astype(float).values
    X = np.column_stack([np.ones(len(X)), X])
    out = {}
    for i, c in enumerate(cols, start=1):
        y, others = X[:, i], np.delete(X, i, axis=1)
        beta, *_ = np.linalg.lstsq(others, y, rcond=None)
        r2 = 1 - ((y - others @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        out[c] = 1 / (1 - r2)
    return pd.Series(out)


def main():
    d = pd.read_csv(sys.argv[1], dtype={"cik": str})
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    c = d[VARS].astype(float).corr()
    pd.set_option("display.float_format", lambda x: f"{x:,.2f}")
    print(f"Pearson correlations, N = {len(d):,}")
    print(c.to_string())
    pairs = [(a, b, c.loc[a, b]) for i, a in enumerate(VARS) for b in VARS[i + 1:] if abs(c.loc[a, b]) > 0.6]
    print("\nPairs with |rho| > 0.6:", pairs if pairs else "none")
    v = vif(d, REGRESSORS)
    print("\nVariance inflation factors (main-model regressors):")
    print(v.to_string())
    c.to_csv(out / "correlations_v2.csv"); v.to_csv(out / "vif_v2.csv", header=["VIF"])


if __name__ == "__main__":
    main()
