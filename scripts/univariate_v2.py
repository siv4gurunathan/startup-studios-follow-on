"""Univariate tests for the analysis sample v2, exactly as in pre-analysis plan v1 (Section 4).

Usage: python3 -I univariate_v2.py <analysis_sample_v2.csv> <output_dir>

1. Follow-on rate: studio vs controls, YC vs controls, studio vs YC: two-proportion z-test and chi-square.
2. First-raise amount (disclosed only): studio vs controls, studio vs YC: Wilcoxon rank-sum, medians.
3. H2: follow-on rate, studio_exec = 1 vs 0 within studio firms: Fisher's exact test.
Also reports the controls by group (stage-setting: known determinants of Y that differ between groups).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def prop_test(a: pd.Series, b: pd.Series) -> dict:
    n1, n2, x1, x2 = len(a), len(b), a.sum(), b.sum()
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)
    z = (p1 - p2) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    chi2, p_chi, _, _ = stats.chi2_contingency([[x1, n1 - x1], [x2, n2 - x2]], correction=False)
    return {"N1": n1, "N2": n2, "rate1_%": 100 * p1, "rate2_%": 100 * p2, "diff_pp": 100 * (p1 - p2),
            "z": z, "chi2": chi2, "p": p_chi}


def wilcox(a: pd.Series, b: pd.Series) -> dict:
    a, b = a.dropna(), b.dropna()
    u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    n1, n2 = len(a), len(b)
    z = (u - n1 * n2 / 2) / np.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
    return {"N1": n1, "N2": n2, "median1": a.median(), "median2": b.median(), "wilcoxon_z": z, "p": p}


def main() -> None:
    d = pd.read_csv(sys.argv[1], dtype={"cik": str})
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    g = {k: d[d["group"] == k] for k in ["studio", "yc", "control"]}
    pairs = [("studio", "control"), ("yc", "control"), ("studio", "yc")]

    y = pd.DataFrame({f"{a} vs {b}": prop_test(g[a]["follow_on_3y"], g[b]["follow_on_3y"]) for a, b in pairs}).T
    amt = lambda df: pd.to_numeric(df["first_raise_amount_sold"], errors="coerce").where(lambda x: x > 0)
    w = pd.DataFrame({f"{a} vs {b}": wilcox(amt(g[a]), amt(g[b])) for a, b in [("studio", "control"), ("studio", "yc")]}).T

    s = g["studio"]
    tab = pd.crosstab(s["studio_exec"], s["follow_on_3y"])
    odds, p_f = stats.fisher_exact(tab.values)
    h2 = {"N_exec": int((s.studio_exec == 1).sum()), "N_not": int((s.studio_exec == 0).sum()),
          "rate_exec_%": 100 * s.loc[s.studio_exec == 1, "follow_on_3y"].mean(),
          "rate_not_%": 100 * s.loc[s.studio_exec == 0, "follow_on_3y"].mean(), "fisher_p": p_f}
    h2["diff_pp"] = h2["rate_exec_%"] - h2["rate_not_%"]

    ctrl = pd.DataFrame({k: {"N": len(v), "follow_on_%": 100 * v.follow_on_3y.mean(),
                             "median_amount_USD": amt(v).median(), "amount_not_disclosed_%": 100 * v.amount_nd.mean(),
                             "CA_%": 100 * v.hub_CA.mean(), "NY_%": 100 * v.hub_NY.mean(),
                             "mean_first_raise_year": v.first_raise_year.mean()} for k, v in g.items()}).T

    pd.set_option("display.float_format", lambda x: f"{x:,.3f}")
    print("== 1. Follow-on within 3 years (two-proportion z / chi-square)"); print(y.to_string())
    print("\n== 2. First-raise amount, disclosed only (Wilcoxon rank-sum)"); print(w.to_string())
    print("\n== 3. H2 within studio firms (Fisher's exact)"); print(tab.to_string()); print(pd.Series(h2).to_string())
    print("\n== Group profile (controls that may confound)"); print(ctrl.to_string())
    y.to_csv(out / "univariate_followon.csv"); w.to_csv(out / "univariate_amount.csv")
    pd.Series(h2).to_csv(out / "univariate_h2.csv"); ctrl.to_csv(out / "group_profile.csv")


if __name__ == "__main__":
    main()
