"""Build the master dataset: one row per company, three groups (studio, YC, matched control).

Usage:
    python3 -I build_master.py <formd_zip_dir> <studio_outcome_csv> <yc_match_csv> <output_dir>

Steps (each prints a row count):
    1. Load every Form D filing 2012-2025, drop pooled investment funds.
    2. Collapse to one row per company (CIK): first raise, number of new raises, second raise,
       follow-on within 3 years, first amount sold, industry, state, incorporation info.
    3. Studio group  = uniquely matched studio portfolio companies (all built statuses kept,
                       filter on `built_status` later).
       YC group      = uniquely matched US Y Combinator companies (2012-2023 batches),
                       excluding any CIK already in the studio group.
    4. Control group = young corporations (incorporated within five years at first raise; LLCs and
                       partnerships excluded, as VC-backed startups are almost always corporations) that are in
                       neither group, matched exactly on industry group, state and year of first
                       raise; up to 3 controls per studio/YC company, drawn at random (seed 42),
                       without replacement.
This script builds the data only. It does not compare groups (hypotheses come first).
Raw files are never modified.
"""
import csv
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

FOLLOW_ON_YEARS = 3
LAST_DATA_DATE = pd.Timestamp("2025-12-31")
CONTROLS_PER_FIRM = 3
SEED = 42


def read_tsv(zf, table, cols):
    member = next(n for n in zf.namelist() if n.upper().endswith(f"/{table}.TSV"))
    raw = zf.read(member).decode("utf-8", errors="replace")
    return pd.read_csv(io.StringIO(raw), sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
                       on_bad_lines="skip", usecols=lambda c: c in cols)


def load_filings(zip_dir: Path) -> pd.DataFrame:
    frames = []
    for zp in sorted(zip_dir.glob("*_d.zip")):
        with zipfile.ZipFile(zp) as zf:
            iss = read_tsv(zf, "ISSUERS", ["ACCESSIONNUMBER", "IS_PRIMARYISSUER_FLAG", "CIK", "ENTITYNAME",
                                           "STATEORCOUNTRY", "ENTITYTYPE", "YEAROFINC_TIMESPAN_CHOICE",
                                           "YEAROFINC_VALUE_ENTERED"])
            off = read_tsv(zf, "OFFERING", ["ACCESSIONNUMBER", "INDUSTRYGROUPTYPE", "ISAMENDMENT",
                                            "TOTALAMOUNTSOLD", "TOTALNUMBERALREADYINVESTED"])
            sub = read_tsv(zf, "FORMDSUBMISSION", ["ACCESSIONNUMBER", "FILING_DATE"])
        iss = iss[iss["IS_PRIMARYISSUER_FLAG"].str.upper() == "YES"]
        frames.append(iss.merge(off, on="ACCESSIONNUMBER", how="left").merge(sub, on="ACCESSIONNUMBER", how="left"))
    fd = pd.concat(frames, ignore_index=True).drop_duplicates("ACCESSIONNUMBER")
    print(f"[1] Form D primary-issuer filings: {len(fd):,}")
    fd = fd[fd["INDUSTRYGROUPTYPE"] != "Pooled Investment Fund"].copy()
    print(f"[1] after dropping pooled investment funds: {len(fd):,}")
    raw_date = fd["FILING_DATE"].astype(str).str[:11].str.strip()
    fd["FILING_DATE"] = pd.to_datetime(raw_date, format="%Y-%m-%d", errors="coerce").fillna(
        pd.to_datetime(raw_date, format="%d-%b-%Y", errors="coerce"))
    fd["AMT"] = pd.to_numeric(fd["TOTALAMOUNTSOLD"], errors="coerce")
    fd["NINV"] = pd.to_numeric(fd["TOTALNUMBERALREADYINVESTED"], errors="coerce")
    fd["NEW"] = fd["ISAMENDMENT"].str.lower().eq("false")
    return fd


def company_table(fd: pd.DataFrame) -> pd.DataFrame:
    new = fd[fd["NEW"] & fd["FILING_DATE"].notna()].sort_values(["CIK", "FILING_DATE"])
    rank = new.groupby("CIK").cumcount()
    first = new[rank == 0].set_index("CIK")
    second = new[rank == 1].set_index("CIK")
    latest = fd.sort_values("FILING_DATE").groupby("CIK").tail(1).set_index("CIK")
    co = pd.DataFrame(index=first.index)
    co["entity_name"] = latest["ENTITYNAME"]
    co["state"] = first["STATEORCOUNTRY"]
    co["industry_group"] = first["INDUSTRYGROUPTYPE"]
    co["entity_type"] = first["ENTITYTYPE"]
    co["inc_timespan_at_first_raise"] = first["YEAROFINC_TIMESPAN_CHOICE"]
    co["year_of_incorporation"] = pd.to_numeric(first["YEAROFINC_VALUE_ENTERED"], errors="coerce")
    co["first_raise_date"] = first["FILING_DATE"]
    co["first_raise_year"] = co["first_raise_date"].dt.year
    co["first_raise_amount_sold"] = first["AMT"]
    co["first_raise_n_investors"] = first["NINV"]
    co["n_new_raises"] = new.groupby("CIK").size()
    co["second_raise_date"] = second["FILING_DATE"].reindex(co.index)
    co["months_to_second_raise"] = ((co["second_raise_date"] - co["first_raise_date"]).dt.days / 30.44).round(1)
    window_end = co["first_raise_date"] + pd.DateOffset(years=FOLLOW_ON_YEARS)
    co["follow_on_window_complete"] = window_end <= LAST_DATA_DATE
    fo = co["second_raise_date"].notna() & (co["second_raise_date"] <= window_end)
    co["follow_on_within_3y"] = np.where(co["follow_on_window_complete"], fo.astype(int), np.nan)
    co.index.name = "cik"
    print(f"[2] companies with at least one new raise: {len(co):,}")
    return co.reset_index()


def main() -> None:
    zip_dir, studio_csv, yc_csv, out_dir = map(Path, sys.argv[1:5])
    out_dir.mkdir(parents=True, exist_ok=True)
    fd = load_filings(zip_dir)
    co = company_table(fd)
    co["cik"] = co["cik"].astype(str)

    st = pd.read_csv(studio_csv, dtype=str)
    st = st.rename(columns={"candidate_ciks": "cik", "company": "portfolio_name", "role_on_site": "website_label"})
    st = st[["cik", "studio", "portfolio_name", "website_label", "built_status", "match_tier",
             "studio_person_listed", "studio_person_exec"]].drop_duplicates("cik")
    st["group"] = "studio"

    yc = pd.read_csv(yc_csv, dtype=str)
    yc = yc[yc["status"] == "unique"].rename(columns={"candidate_ciks": "cik", "company": "portfolio_name",
                                                      "role_on_site": "yc_status"})
    yc = yc[~yc["cik"].isin(st["cik"])][["cik", "portfolio_name", "yc_status", "match_tier"]].drop_duplicates("cik")
    yc["group"] = "yc"
    print(f"[3] studio companies: {len(st):,}   YC companies: {len(yc):,}")

    treated = pd.concat([st, yc], ignore_index=True).merge(co, on="cik", how="left")
    missing = treated["first_raise_date"].isna().sum()
    print(f"[3] treated firms without a new (non-amendment) raise in 2012-2025: {missing}")

    # Control pool: young firms, not studio or YC.
    pool = co[~co["cik"].isin(treated["cik"])
              & co["inc_timespan_at_first_raise"].isin(["withinFiveYears", "yetToBeFormed"])
              & co["entity_type"].eq("Corporation")].copy()
    print(f"[4] control pool (young non-studio, non-YC firms): {len(pool):,}")
    rng = np.random.default_rng(SEED)
    used, rows, unmatched = set(), [], 0
    keys = ["industry_group", "state", "first_raise_year"]
    pool_groups = {k: g["cik"].tolist() for k, g in pool.groupby(keys)}
    for r in treated.dropna(subset=keys).sort_values("cik").itertuples(index=False):
        cands = [c for c in pool_groups.get((r.industry_group, r.state, r.first_raise_year), []) if c not in used]
        if not cands:
            unmatched += 1
            continue
        pick = rng.choice(cands, size=min(CONTROLS_PER_FIRM, len(cands)), replace=False)
        for c in pick:
            used.add(c)
            rows.append({"cik": c, "group": "control", "matched_to_cik": r.cik, "matched_to_group": r.group})
    ctrl = pd.DataFrame(rows).merge(co, on="cik", how="left")
    print(f"[4] controls drawn: {len(ctrl):,}   treated firms with no available control: {unmatched}")

    master = pd.concat([treated, ctrl], ignore_index=True)
    first_cols = ["cik", "group", "entity_name", "portfolio_name", "studio", "built_status", "website_label",
                  "yc_status", "matched_to_cik", "matched_to_group", "match_tier",
                  "studio_person_listed", "studio_person_exec"]
    master = master[first_cols + [c for c in master.columns if c not in first_cols]]
    for c in ["first_raise_date", "second_raise_date"]:
        master[c] = pd.to_datetime(master[c]).dt.strftime("%Y-%m-%d")
    master.to_csv(out_dir / "master_dataset.csv", index=False)
    master.to_excel(out_dir / "master_dataset.xlsx", index=False)

    counts = master.groupby("group").agg(
        companies=("cik", "count"),
        with_first_raise=("first_raise_date", lambda s: s.notna().sum()),
        follow_on_window_complete=("follow_on_window_complete", lambda s: (s == True).sum()))
    counts.to_csv(out_dir / "master_counts.csv")
    print("\n[5] Sample sizes (counts only, no outcome comparisons):")
    print(counts.to_string())
    print("\nStudio rows by built_status:")
    print(master.loc[master.group == "studio", "built_status"].value_counts().to_string())


if __name__ == "__main__":
    main()
