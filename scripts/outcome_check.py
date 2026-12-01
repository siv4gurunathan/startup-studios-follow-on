"""Check, for uniquely matched studio companies, whether Form D gives the outcomes we need:
- number of distinct new offerings (follow-on proxy)
- related persons who are studio people (involvement proxy)
Usage: python3 -I outcome_check.py <match_results.csv> <formd_zip_dir> <studio_people_csv>

Also classifies each matched company as studio-built or not:
  1. the studio website label (built / invested), else
  2. a studio team member listed in the company's Form D (executive, director or promoter), else
  3. "unclassified: check by hand".
"""
import csv, io, sys, zipfile
from pathlib import Path
import pandas as pd

res = pd.read_csv(sys.argv[1], dtype=str)
uniq = res[res.status == "unique"].copy()
ciks = set(uniq.candidate_ciks)
people = pd.read_csv(sys.argv[3], dtype=str)

rows_iss, rows_off, rows_rp = [], [], []
for zp in sorted(Path(sys.argv[2]).glob("*_d.zip")):
    with zipfile.ZipFile(zp) as zf:
        def rd(t):
            m = next(n for n in zf.namelist() if n.upper().endswith(f"/{t}.TSV"))
            return pd.read_csv(io.StringIO(zf.read(m).decode("utf-8", "replace")), sep="\t", dtype=str,
                               quoting=csv.QUOTE_NONE, on_bad_lines="skip")
        iss = rd("ISSUERS"); iss = iss[iss.CIK.isin(ciks) & (iss.IS_PRIMARYISSUER_FLAG.str.upper() == "YES")]
        if iss.empty:
            continue
        acc = set(iss.ACCESSIONNUMBER)
        off = rd("OFFERING"); off = off[off.ACCESSIONNUMBER.isin(acc)]
        rp = rd("RELATEDPERSONS"); rp = rp[rp.ACCESSIONNUMBER.isin(acc)]
        rows_iss.append(iss[["ACCESSIONNUMBER", "CIK"]]); rows_off.append(off); rows_rp.append(rp)
iss = pd.concat(rows_iss); off = pd.concat(rows_off).merge(iss, on="ACCESSIONNUMBER"); rp = pd.concat(rows_rp).merge(iss, on="ACCESSIONNUMBER")

# New offerings = non-amendment filings
new = off[off.ISAMENDMENT.str.lower() == "false"]
n_new = new.groupby("CIK").ACCESSIONNUMBER.nunique()
uniq["n_new_offerings"] = uniq.candidate_ciks.map(n_new).fillna(0).astype(int)

rp["full"] = (rp.FIRSTNAME.fillna("") + " " + rp.LASTNAME.fillna("")).str.lower().str.strip()
people["full"] = (people["first"] + " " + people["last"]).str.lower()
hits = rp.merge(people, on="full")
inv = hits.merge(uniq[["candidate_ciks", "studio"]], left_on=["CIK", "studio"], right_on=["candidate_ciks", "studio"])
inv["exec"] = inv[["RELATIONSHIP_1", "RELATIONSHIP_2", "RELATIONSHIP_3"]].fillna("").apply(
    lambda r: "Executive Officer" in " ".join(r), axis=1)
by_cik = inv.groupby("CIK").agg(studio_person=("full", "nunique"), studio_exec=("exec", "max"))
uniq["studio_person_listed"] = uniq.candidate_ciks.map(by_cik.studio_person).fillna(0).astype(int) > 0
uniq["studio_person_exec"] = uniq.candidate_ciks.map(by_cik.studio_exec).fillna(False).astype(bool)

print("Uniquely matched companies:", len(uniq))
print("\nNew (non-amendment) offerings per company:")
print(uniq.n_new_offerings.value_counts().sort_index().to_string())
print("\nShare with 2+ new offerings (follow-on observable):", round((uniq.n_new_offerings >= 2).mean() * 100, 1), "%")
print("\nStudio people found in RELATEDPERSONS, by studio (studios with a people list only):")
sub = uniq[uniq.studio.isin(people.studio.unique())]
print(sub.groupby("studio").agg(companies=("company", "count"), studio_person_listed=("studio_person_listed", "sum"),
                                studio_person_exec=("studio_person_exec", "sum")).to_string())
def built_status(r):
    role = str(r.role_on_site)
    if role.startswith("built") or role == "founded-by label":
        return "built (website label)"
    if role == "invested":
        return "invested (website label)"
    if r.studio_person_listed:
        return "built (studio person in Form D)"
    return "unclassified: check by hand"
uniq["built_status"] = uniq.apply(built_status, axis=1)
print("\nBuilt-vs-invested classification of uniquely matched companies:")
print(pd.crosstab(uniq.studio, uniq.built_status, margins=True).to_string())
uniq.to_csv(Path(sys.argv[1]).parent / "outcome_check.csv", index=False)
