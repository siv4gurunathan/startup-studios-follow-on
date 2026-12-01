"""Build the analysis sample v2 from the master dataset, following pre-analysis plan v1 (21/10/2026).

Usage:
    python3 -I build_v2.py <master_dataset.csv> <output_dir>

The input file is never modified. Every rule comes from the frozen plan (Section 3 and Section 2).
The script prints and logs the row count after every step. It computes NO outcome statistics.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

BIO_STUDIOS = {"Flagship Pioneering", "Third Rock Ventures"}
BIO_INDUSTRIES = {"Biotechnology", "Pharmaceuticals"}
YOUNG = {"withinFiveYears", "yetToBeFormed"}
WINDOW_END = "2022-12-31"
HUBS = ["CA", "NY", "MA", "WA"]

log_lines = []


def log(step, rule, df, removed=None):
    counts = df["group"].value_counts().to_dict()
    line = (f"Step {step}: {rule} | rows = {len(df):,} "
            f"(studio {counts.get('studio', 0)}, yc {counts.get('yc', 0)}, control {counts.get('control', 0)})"
            + (f" | removed {removed:,}" if removed is not None else ""))
    print(line)
    log_lines.append(line)


def main() -> None:
    master, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(master, dtype={"cik": str, "matched_to_cik": str})
    assert not df["cik"].duplicated().any(), "duplicate CIKs in master"
    log(0, "universe: master dataset (studio, YC, matched controls)", df)

    n = len(df)
    df = df[~((df["group"] == "studio") & df["built_status"].str.startswith("unclassified", na=False))]
    log(1, "drop studio firms not classified as built", df, n - len(df))

    n = len(df)
    df = df[df["first_raise_date"].notna()]
    log(2, "drop firms with no new Form D in 2012-2025", df, n - len(df))

    n = len(df)
    df = df[~df["studio"].isin(BIO_STUDIOS) & ~df["industry_group"].isin(BIO_INDUSTRIES)]
    log(3, "drop Flagship/Third Rock firms and Biotechnology/Pharmaceuticals industries (all groups)", df, n - len(df))

    n = len(df)
    df = df[df["inc_timespan_at_first_raise"].isin(YOUNG)]
    log(4, "keep firms incorporated within 5 years at first raise (all groups)", df, n - len(df))

    n = len(df)
    df = df[df["first_raise_date"] <= WINDOW_END]
    log(5, "keep firms with first raise on or before 31/12/2022 (3-year window observed)", df, n - len(df))

    n = len(df)
    kept_treated = set(df.loc[df["group"] != "control", "cik"])
    df = df[(df["group"] != "control") | df["matched_to_cik"].isin(kept_treated)]
    log(6, "drop controls whose matched studio/YC firm was removed", df, n - len(df))

    n = len(df)
    df = df[df["state"].notna() & df["industry_group"].notna()]
    log(7, "drop firms with missing state or industry (plan Section 7)", df, n - len(df))

    # ---- variables (plan Section 2); no rows removed below ----
    df = df.copy()
    df["studio_d"] = (df["group"] == "studio").astype(int)
    df["yc_d"] = (df["group"] == "yc").astype(int)
    df["studio_exec"] = np.where(df["group"] == "studio",
                                 df["studio_person_exec"].astype(str).str.lower().eq("true").astype(int), np.nan)
    amt = pd.to_numeric(df["first_raise_amount_sold"], errors="coerce")
    df["amount_nd"] = (amt.isna() | (amt <= 0)).astype(int)
    ln = np.log(amt.where(amt > 0))
    lo, hi = ln.quantile(0.01), ln.quantile(0.99)
    n_lo, n_hi = int((ln < lo).sum()), int((ln > hi).sum())
    ln_w = ln.clip(lo, hi)
    fill = ln_w.mean()
    df["ln_amount"] = ln_w.fillna(fill)
    for h in HUBS:
        df[f"hub_{h}"] = (df["state"] == h).astype(int)
    df["first_raise_year"] = pd.to_datetime(df["first_raise_date"]).dt.year
    # matching cell: industry x state x first-raise year (controls inherit their treated firm's cell)
    df["cell"] = df["industry_group"] + "|" + df["state"] + "|" + df["first_raise_year"].astype(str)
    df["studio_cluster"] = np.where(df["group"] == "studio", "studio:" + df["studio"].astype(str), "firm:" + df["cik"])
    df["follow_on_3y"] = pd.to_numeric(df["follow_on_within_3y"], errors="coerce")
    assert df["follow_on_3y"].notna().all(), "outcome missing after step 5"

    vars_line = (f"Variables: ln_amount winsorized at 1/99 (bounds {np.exp(lo):,.0f} to {np.exp(hi):,.0f} USD; "
                 f"{n_lo} low and {n_hi} high values capped); amount not disclosed for {int(df['amount_nd'].sum())} firms "
                 f"(ln_amount set to the sample mean {fill:.3f}, indicator amount_nd = 1)")
    print(vars_line); log_lines.append(vars_line)
    log("final", "analysis sample v2", df)

    keep = ["cik", "group", "entity_name", "portfolio_name", "studio", "built_status", "yc_status", "matched_to_cik",
            "match_tier", "state", "industry_group", "first_raise_date", "first_raise_year", "first_raise_amount_sold",
            "amount_nd", "ln_amount", "hub_CA", "hub_NY", "hub_MA", "hub_WA", "studio_d", "yc_d", "studio_exec",
            "cell", "studio_cluster", "follow_on_3y"]
    df[keep].to_csv(out_dir / "analysis_sample_v2.csv", index=False)
    (out_dir / "sample_log_v2.txt").write_text("\n".join(log_lines) + "\n")
    print(f"written: {out_dir / 'analysis_sample_v2.csv'}")


if __name__ == "__main__":
    main()
