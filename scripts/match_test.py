"""Feasibility test: how many studio portfolio companies can be found in SEC Form D filings?

Usage:
    python3 -I match_test.py <portfolio_csv> <formd_zip_dir> <output_dir>

Steps:
    1. Load every quarterly Form D ZIP (ISSUERS, OFFERING, FORMDSUBMISSION tables).
    2. Drop pooled investment funds (VC funds themselves file Form D).
    3. Normalise company names (lower case, no punctuation, no legal suffixes).
    4. Match each portfolio company to Form D issuers on the "core" name:
         exact  = normalised names identical
         core   = identical after also removing descriptive words (therapeutics, health, labs ...)
    5. Write one row per portfolio company with candidate CIKs, plus a per-studio summary.
Raw files are never modified.
"""
import csv
import io
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd

LEGAL = {"inc", "incorporated", "llc", "l", "c", "corp", "corporation", "co", "company",
         "ltd", "limited", "lp", "llp", "pbc", "plc", "the"}
DESCRIPTIVE = {"therapeutics", "therapeutic", "health", "labs", "lab", "technologies",
               "technology", "tech", "bio", "biosciences", "bioscience", "biotechnology",
               "biomedicines", "medicines", "medicine", "sciences", "science", "ai",
               "software", "holdings", "group", "systems", "solutions", "app", "apps",
               "pharmaceuticals", "pharma", "io", "com", "hq", "studio", "studios",
               "network", "networks", "platform", "platforms", "global", "us", "usa",
               "america", "and"}


def norm(name: str) -> str:
    name = str(name).lower().replace("&", " and ")
    name = re.sub(r"[™®]", "", name)
    name = re.sub(r"[^a-z0-9]+", " ", name)
    toks = [t for t in name.split() if t not in LEGAL]
    return " ".join(toks)


def core(name_normed: str) -> str:
    toks = [t for t in name_normed.split() if t not in DESCRIPTIVE]
    return " ".join(toks) if toks else name_normed


def read_tsv(zf: zipfile.ZipFile, table: str, cols: list[str]) -> pd.DataFrame:
    member = next(n for n in zf.namelist() if n.upper().endswith(f"/{table}.TSV") or n.upper() == f"{table}.TSV")
    raw = zf.read(member).decode("utf-8", errors="replace")
    df = pd.read_csv(io.StringIO(raw), sep="\t", dtype=str, quoting=csv.QUOTE_NONE,
                     on_bad_lines="skip", usecols=lambda c: c in cols)
    return df


def load_formd(zip_dir: Path) -> pd.DataFrame:
    frames = []
    for zp in sorted(zip_dir.glob("*_d.zip")):
        with zipfile.ZipFile(zp) as zf:
            iss = read_tsv(zf, "ISSUERS", ["ACCESSIONNUMBER", "IS_PRIMARYISSUER_FLAG", "CIK", "ENTITYNAME",
                                           "CITY", "STATEORCOUNTRY", "ENTITYTYPE", "YEAROFINC_VALUE_ENTERED",
                                           "ISSUER_PREVIOUSNAME_1", "EDGAR_PREVIOUSNAME_1"])
            off = read_tsv(zf, "OFFERING", ["ACCESSIONNUMBER", "INDUSTRYGROUPTYPE", "ISAMENDMENT",
                                            "TOTALAMOUNTSOLD", "TOTALNUMBERALREADYINVESTED", "SALE_DATE"])
            sub = read_tsv(zf, "FORMDSUBMISSION", ["ACCESSIONNUMBER", "FILING_DATE", "SUBMISSIONTYPE"])
        iss = iss[iss["IS_PRIMARYISSUER_FLAG"].str.upper() == "YES"]
        df = iss.merge(off, on="ACCESSIONNUMBER", how="left").merge(sub, on="ACCESSIONNUMBER", how="left")
        df["SOURCE_FILE"] = zp.name
        frames.append(df)
    all_df = pd.concat(frames, ignore_index=True)
    print(f"Form D primary-issuer filings loaded: {len(all_df):,} from {len(frames)} quarterly files")
    funds = all_df["INDUSTRYGROUPTYPE"].eq("Pooled Investment Fund")
    all_df = all_df[~funds].copy()
    print(f"After dropping pooled investment funds: {len(all_df):,} filings, "
          f"{all_df['CIK'].nunique():,} distinct companies (CIKs)")
    return all_df


def main() -> None:
    portfolio_csv, zip_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)

    fd = load_formd(zip_dir)
    fd["AMT"] = pd.to_numeric(fd["TOTALAMOUNTSOLD"], errors="coerce")
    # FILING_DATE comes in two formats across years ("2015-01-09 ..." and "23-DEC-2020 ...").
    raw_date = fd["FILING_DATE"].astype(str).str[:11].str.strip()
    iso = pd.to_datetime(raw_date, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(raw_date, format="%d-%b-%Y", errors="coerce")
    fd["FILING_DATE"] = iso.fillna(dmy).dt.strftime("%Y-%m-%d")

    # Index every name a CIK has used (current and previous) by exact and core form.
    exact_idx: dict[str, set] = defaultdict(set)
    core_idx: dict[str, set] = defaultdict(set)
    for col in ["ENTITYNAME", "ISSUER_PREVIOUSNAME_1", "EDGAR_PREVIOUSNAME_1"]:
        sub = fd[["CIK", col]].dropna().drop_duplicates()
        for cik, name in sub.itertuples(index=False):
            if not name or name == "None":
                continue
            n = norm(name)
            if not n:
                continue
            exact_idx[n].add(cik)
            core_idx[core(n)].add(cik)

    per_cik = fd.groupby("CIK").agg(
        name=("ENTITYNAME", "last"),
        state=("STATEORCOUNTRY", "last"),
        industry=("INDUSTRYGROUPTYPE", lambda s: s.mode().iat[0] if not s.mode().empty else ""),
        year_inc=("YEAROFINC_VALUE_ENTERED", "first"),
        n_filings=("ACCESSIONNUMBER", "nunique"),
        first_filing=("FILING_DATE", "min"),
        last_filing=("FILING_DATE", "max"),
        max_amount_sold=("AMT", "max"),
    )

    port = pd.read_csv(portfolio_csv, dtype=str)
    rows = []
    for r in port.itertuples(index=False):
        n = norm(r.company)
        c = core(n)
        exact = exact_idx.get(n, set())
        core_hits = core_idx.get(c, set()) if len(c) >= 3 else set()
        cands = exact or core_hits
        tier = "exact" if exact else ("core" if core_hits else "none")
        desc = []
        for cik in sorted(cands)[:5]:
            p = per_cik.loc[cik]
            desc.append(f"{p['name']} | {p['state']} | {p['industry']} | inc {p['year_inc']} | "
                        f"{p['n_filings']} filings {str(p['first_filing'])[:10]}..{str(p['last_filing'])[:10]}")
        rows.append({
            "studio": r.studio, "company": r.company, "role_on_site": r.role_on_site,
            "match_tier": tier, "n_candidate_ciks": len(cands),
            "status": ("not found" if not cands else "unique" if len(cands) == 1 else "ambiguous"),
            "candidate_ciks": ";".join(sorted(cands)[:5]),
            "candidates": " || ".join(desc),
        })
    res = pd.DataFrame(rows)
    res.to_csv(out_dir / "match_results.csv", index=False)

    summ = res.groupby("studio").agg(
        companies=("company", "count"),
        found_any=("status", lambda s: (s != "not found").sum()),
        unique=("status", lambda s: (s == "unique").sum()),
        ambiguous=("status", lambda s: (s == "ambiguous").sum()),
    )
    summ.loc["TOTAL"] = summ.sum()
    summ["found_rate_%"] = (100 * summ["found_any"] / summ["companies"]).round(1)
    summ["unique_rate_%"] = (100 * summ["unique"] / summ["companies"]).round(1)
    summ.to_csv(out_dir / "match_summary.csv")
    print()
    print(summ.to_string())


if __name__ == "__main__":
    main()
