# Master dataset codebook

Files: `master_dataset.csv` (and the same table as `master_dataset.xlsx`), one row per company.
Built by `scripts/build_master.py` from the raw SEC Form D files (2012 Q1 to 2025 Q4), the matched studio file (`output/outcome_check.csv`) and the matched YC file (`output/yc/match_results.csv`).
No group comparisons have been run. Hypotheses come first (Session 2).

## Groups
| group | Who | How selected |
|---|---|---|
| `studio` | Portfolio companies of 16 US startup studios | Unique name match to a Form D issuer. Filter on `built_status`: rows marked `unclassified: check by hand` still need your classification |
| `yc` | US Y Combinator companies, batches 2012–2023 | Unique name match to a Form D issuer, excluding companies already in the studio group |
| `control` | Ordinary young startups | Not studio, not YC, a corporation (LLCs and partnerships excluded) incorporated within five years at first raise. Exact match on industry group, state and year of first raise. Up to 3 per studio/YC company, random draw (seed 42), no reuse |

## Variables
| Variable | Meaning | Source |
|---|---|---|
| `cik` | SEC company identifier (permanent) | Form D |
| `group` | studio / yc / control | Built |
| `entity_name` | Legal name in the latest Form D | Form D `ENTITYNAME` |
| `portfolio_name` | Name as shown on the studio website or YC directory | Hand-collected / YC |
| `studio` | Studio that lists the company | Hand-collected |
| `built_status` | built (website label), built (studio person in Form D), or unclassified | Website label + Form D related persons |
| `website_label` | Raw label from the website (built, invested, archive, etc.) | Hand-collected |
| `yc_status` | YC directory status: Active / Acquired / Inactive / Public | YC directory |
| `matched_to_cik`, `matched_to_group` | For controls: the studio or YC company they were matched to | Built |
| `match_tier` | exact or core (partial) name match | Matching script |
| `studio_person_listed` | A studio team member appears in the company's Form D | Form D `RELATEDPERSONS` |
| `studio_person_exec` | That person is listed as Executive Officer (deep involvement) | Form D `RELATEDPERSONS` |
| `entity_name`, `state`, `industry_group`, `entity_type` | At first raise | Form D |
| `inc_timespan_at_first_raise` | withinFiveYears / overFiveYears / yetToBeFormed | Form D |
| `year_of_incorporation` | Only reported if incorporated within five years | Form D |
| `first_raise_date`, `first_raise_year` | Filing date of the first new (non-amendment) Form D in 2012–2025 | Form D |
| `first_raise_amount_sold` | Amount sold reported in that first filing (USD) | Form D `TOTALAMOUNTSOLD` |
| `first_raise_n_investors` | Investors reported in that first filing | Form D `TOTALNUMBERALREADYINVESTED` |
| `n_new_raises` | Number of new (non-amendment) Form D offerings, 2012–2025 | Form D |
| `second_raise_date`, `months_to_second_raise` | Second new offering and gap from the first | Form D |
| `follow_on_window_complete` | True if the full 3-year window after the first raise ends by 31 Dec 2025 | Built |
| `follow_on_within_3y` | 1 if a second new raise within 3 years, 0 if not, blank if window incomplete | Built (main outcome) |

## Known limitations (state them in the dissertation)
- The first raise *in the data* may not be the company's first ever raise: filings start in 2012, and pre-2012 companies (e.g. MongoDB) enter later in life. Restrict to companies incorporated recently when testing.
- Not every round is filed on Form D; amendments are not counted as new raises.
- Amounts are as filed; some issuers report 0 or leave the field blank.
- 7 studio rows collapse into others because two portfolio names matched the same company (e.g. Kevala in High Alpha and PSL).
- Control matching uses year of first raise, not founding year, because the founding year is missing for older firms.
