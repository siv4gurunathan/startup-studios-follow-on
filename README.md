# Do startup studios build better-funded start-ups?

Advanced Research Methods project by Sivagurunathan Nathan (2026).

**Question:** Do US start-ups built by a startup studio raise follow-on funding more often than Y Combinator start-ups and similar start-ups?

**Answer so far:** studio-built start-ups are 6.1 percentage points more likely to raise a new round within 3 years (from about 40% to about 46%). The result is not statistically significant (p = 0.42), and it holds in three robustness checks planned in advance. The sample is 2,016 start-ups: 65 studio, 472 YC and 1,479 similar start-ups.

## What is in this repository

| Folder | Contents |
|---|---|
| `presentation/` | Slides (`presentation.pdf`, Beamer source), speaker notes and a one-glance cheat sheet |
| `scripts/` | Python scripts for every step: name matching, sample building, tests, logit, robustness |
| `run_all.sh` | Rebuilds every dataset and table into a new `output/rerun_<date>/` folder |
| `data/` | Hand-collected studio portfolios and the filtered Y Combinator list |
| `output/master/` | Master dataset (3,717 firms) with codebook and SHA-256 checksum |
| `output/v2/` | Analysis sample (2,016 firms), sample log and all result tables |

## Data sources (all free and public)

- **SEC Form D data sets**, 2012Q1 to 2025Q4, from the SEC's DERA Form D page. Download the quarterly zips into `data/raw/formd/` (they are not in this repo because of their size, 158 MB).
- **Y Combinator directory** from the unofficial yc-oss project. Save it as `data/raw/yc/yc_all.json`.
- **Studio portfolios**, hand-collected from 16 US studios' websites and the Wayback Machine (`data/studio_portfolios.csv`).
- `data/studio_people.csv` (studio team names, used only to classify companies as studio-built) is not published.

## Method in one paragraph

Y = 1 if a company filed a second new Form D within 3 years of its first one. X = 1 if the company was built by a studio (YC is a second dummy; similar start-ups from the same industry, state and first-raise year are the base). Logit with average marginal effects in percentage points, controls for first-round size, tech hubs, industry and year, standard errors clustered by matching cell. The pre-analysis plan was frozen before any result. Robustness: linear probability model, exact-name matches only, clustering by studio.

## Reproduce

```bash
pip install pandas numpy statsmodels scipy
sh run_all.sh
```

The slides compile with Tectonic: `tectonic presentation/presentation.tex`.
