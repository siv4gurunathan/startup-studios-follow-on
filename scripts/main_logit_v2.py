"""Main specification, exactly as in pre-analysis plan v1 (Section 5).

Usage: python3 -I main_logit_v2.py <analysis_sample_v2.csv> <output_dir> [cluster_column]

H1: logit of follow_on_3y on studio_d, yc_d (base = matched controls), three columns:
    (1) raw; (2) + ln_amount, amount_nd, hub dummies; (3) + industry FE + first-raise-year FE.
H2: logit of follow_on_3y on studio_exec, studio firms only:
    (1) raw; (2) + controls; (3) + first-raise-year FE only.
Reported as average marginal effects (percentage points; discrete change for dummies) with
delta-method standard errors from the clustered covariance matrix (default cluster: matching cell).
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

CONTROLS = "ln_amount + amount_nd + hub_CA + hub_NY + hub_MA + hub_WA"


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.10 else ""


def fit(df, formula, cluster, keys):
    warnings.simplefilter("ignore")
    m = smf.logit(formula, data=df).fit(disp=0, maxiter=200, cov_type="cluster",
                                        cov_kwds={"groups": pd.factorize(df[cluster])[0]})
    me = m.get_margeff(at="overall", method="dydx", dummy=True)
    names = list(m.params.index[1:])
    res = {}
    for k in keys:
        i = names.index(k)
        ame, se = me.margeff[i], me.margeff_se[i]
        p = 2 * (1 - stats.norm.cdf(abs(ame / se)))
        res[k] = (100 * ame, 100 * se, p)
    extra = {"N": int(m.nobs), "pseudo_R2": m.prsquared, "converged": m.mle_retvals.get("converged"),
             "clusters": df[cluster].nunique()}
    if {"studio_d", "yc_d"} <= set(keys):  # Wald test: studio AME = YC AME
        i, j = names.index("studio_d"), names.index("yc_d")
        V = me.margeff_cov
        diff = me.margeff[i] - me.margeff[j]
        se = np.sqrt(V[i, i] + V[j, j] - 2 * V[i, j])
        extra["studio_minus_yc_pp"] = 100 * diff
        extra["studio_minus_yc_se"] = 100 * se
        extra["studio_minus_yc_p"] = 2 * (1 - stats.norm.cdf(abs(diff / se)))
    return res, extra


def table(df, specs, keys, cluster, title):
    cols = {}
    for name, f in specs:
        try:
            res, extra = fit(df, f, cluster, keys)
        except Exception as e:  # report, never hide
            cols[name] = {"error": f"{type(e).__name__}: {e}"}
            continue
        col = {k: f"{a:+.1f}{stars(p)} ({s:.1f}) p={p:.3f}" for k, (a, s, p) in res.items()}
        col.update({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in extra.items()})
        cols[name] = col
    t = pd.DataFrame(cols)
    print(f"\n== {title}\n(cells: AME in percentage points (clustered delta-method SE); base rate = "
          f"{100 * df['follow_on_3y'].mean():.1f}% overall)")
    print(t.to_string())
    return t


def main():
    d = pd.read_csv(sys.argv[1], dtype={"cik": str})
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    cluster = sys.argv[3] if len(sys.argv) > 3 else "cell"
    d["ind"] = d["industry_group"].astype(str)
    d["yr"] = d["first_raise_year"].astype(str)
    print(f"Clustering by: {cluster}")
    h1 = table(d, [("(1) raw", "follow_on_3y ~ studio_d + yc_d"),
                   ("(2) controls", f"follow_on_3y ~ studio_d + yc_d + {CONTROLS}"),
                   ("(3) controls + FE", f"follow_on_3y ~ studio_d + yc_d + {CONTROLS} + C(ind) + C(yr)")],
               ["studio_d", "yc_d"], cluster, "H1: all firms")
    s = d[d["group"] == "studio"].copy()
    h2 = table(s, [("(1) raw", "follow_on_3y ~ studio_exec"),
                   ("(2) controls", f"follow_on_3y ~ studio_exec + {CONTROLS}"),
                   ("(3) controls + year FE", f"follow_on_3y ~ studio_exec + {CONTROLS} + C(yr)")],
               ["studio_exec"], cluster, "H2: studio firms only")
    tag = "" if cluster == "cell" else f"_{cluster}"
    h1.to_csv(out / f"main_h1{tag}.csv"); h2.to_csv(out / f"main_h2{tag}.csv")


if __name__ == "__main__":
    main()
