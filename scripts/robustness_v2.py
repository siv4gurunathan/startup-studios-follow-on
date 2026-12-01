"""The three robustness checks fixed in pre-analysis plan v1/v2 (Section 6). Nothing else.

Usage: python3 -I robustness_v2.py <analysis_sample_v2.csv> <output_dir>

R1. Linear probability model: OLS on follow_on_3y, same three H1 columns (and H2 raw), SEs clustered by cell.
R2. Exact-name matches only: drop studio and YC firms with match_tier == "core"; logit AMEs as in the main spec.
R3. Cluster by studio: main logit specification with SEs clustered by studio_cluster.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from main_logit_v2 import CONTROLS, fit  # same estimation code as the main result

F = {
    "(1) raw": "follow_on_3y ~ studio_d + yc_d",
    "(2) controls": f"follow_on_3y ~ studio_d + yc_d + {CONTROLS}",
    "(3) controls + FE": f"follow_on_3y ~ studio_d + yc_d + {CONTROLS} + C(ind) + C(yr)",
}
H2 = "follow_on_3y ~ studio_exec"


def ols(df, formula, cluster, key):
    m = smf.ols(formula, data=df).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(df[cluster])[0]})
    b, se = m.params[key], m.bse[key]
    return 100 * b, 100 * se, 2 * (1 - stats.norm.cdf(abs(b / se))), int(m.nobs)


def safe_fit(df, f, cluster, keys, key):
    """Run the main estimator; if it cannot be estimated, report that instead of hiding it."""
    try:
        res, extra = fit(df, f, cluster, keys)
        return (*res[key], extra["N"])
    except Exception as ex:
        print(f"  NOT ESTIMABLE ({type(ex).__name__}: {ex}) for formula: {f[:60]}...")
        return (np.nan, np.nan, np.nan, len(df))


def main():
    warnings.simplefilter("ignore")
    d = pd.read_csv(sys.argv[1], dtype={"cik": str})
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    d["ind"] = d["industry_group"].astype(str); d["yr"] = d["first_raise_year"].astype(str)
    s = d[d["group"] == "studio"]
    rows = []

    def add(check, col, x, ame, se, p, n):
        rows.append({"check": check, "column": col, "X": x, "estimate_pp": ame, "se_pp": se, "p": p, "N": n,
                     "same_sign_as_main": None})

    # R1: LPM
    for col, f in F.items():
        add("R1 LPM (OLS), cluster=cell", col, "studio_d", *ols(d, f, "cell", "studio_d"))
    add("R1 LPM (OLS), cluster=cell", "H2 (1) raw", "studio_exec", *ols(s, H2, "cell", "studio_exec"))

    # R2: exact-name matches only
    e = d[~((d["group"] != "control") & (d["match_tier"] == "core"))].copy()
    for col, f in F.items():
        add("R2 exact-name matches only", col, "studio_d", *safe_fit(e, f, "cell", ["studio_d", "yc_d"], "studio_d"))
    es = e[e["group"] == "studio"]
    add("R2 exact-name matches only", "H2 (1) raw", "studio_exec", *safe_fit(es, H2, "cell", ["studio_exec"], "studio_exec"))

    # R3: cluster by studio
    for col, f in F.items():
        add("R3 cluster by studio", col, "studio_d", *safe_fit(d, f, "studio_cluster", ["studio_d", "yc_d"], "studio_d"))
    add("R3 cluster by studio", "H2 (1) raw", "studio_exec", *safe_fit(s, H2, "studio_cluster", ["studio_exec"], "studio_exec"))

    t = pd.DataFrame(rows)
    main_sign = {"studio_d": +1, "studio_exec": +1}  # signs of the main estimates (H1 col 3: +6.1; H2 raw: +4.5)
    t["same_sign_as_main"] = [("n/a" if np.isnan(a) else bool(np.sign(a) == main_sign[x])) for a, x in zip(t.estimate_pp, t.X)]
    pd.set_option("display.float_format", lambda x: f"{x:,.3f}")
    print(t.to_string(index=False))
    print(f"\nR2 sample: studio {int((e.group=='studio').sum())}, YC {int((e.group=='yc').sum())}, controls {int((e.group=='control').sum())}")
    t.to_csv(out / "robustness_v2.csv", index=False)


if __name__ == "__main__":
    main()
