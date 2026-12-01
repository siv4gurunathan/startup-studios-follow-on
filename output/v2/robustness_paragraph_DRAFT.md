# C3. Robustness: the three planned checks (DRAFT, rewrite or approve)

Source: `scripts/robustness_v2.py` on `output/v2/analysis_sample_v2.csv` (21/10/2026). Checks exactly as listed in plan v1/v2, Section 6. Estimates are in percentage points (SE in brackets).

| Check | Why this one | Studio estimate, col. (3) | p | N | Sign kept? |
|---|---|---|---|---|---|
| Main result (logit AME, cluster by cell) | — | +6.1 (7.5) | 0.42 | 2,016 | — |
| R1 Linear probability model (OLS) | Logit functional form could drive the result | +6.4 (7.7) | 0.40 | 2,016 | Yes |
| R2 Exact-name matches only | Partial-name matches may be the wrong company | **not estimable** (singular matrix) | — | 1,876 | — |
| ↳ R2, column (2) (controls, no FE) | (reported because column 3 fails) | +10.9 (8.6) | 0.20 | 1,876 | Yes |
| R3 Cluster by studio | Companies of the same studio are not independent | +6.1 (7.9) | 0.44 | 2,016 | Yes |

H2 (raw column) under the same checks: +4.5 (LPM, p = 0.81), +4.4 (exact names, N = 51, p = 0.83), +4.5 (cluster by studio, p = 0.70). The sign is the same in all three, opposite to H2's expected sign, and never significant.

**Honest paragraph:**
Table C3 reports the three checks listed in the plan. The studio estimate keeps its positive sign in every check that can be estimated: +6.4 points in a linear probability model and +6.1 points when standard errors are clustered by studio, with neither significant, as in the main result. Restricting the sample to exact-name matches (51 studio and 346 YC firms) makes the fixed-effects column impossible to estimate because some industry–year cells perfectly predict the outcome; with controls but no fixed effects, the estimate rises to +10.9 points (p = 0.20), which suggests that matching errors, if anything, dilute rather than create the studio effect. Overall, the checks confirm the direction of the main result but not its precision: the conclusion stays that studio-built start-ups may be more likely to raise a follow-on round, but the sample is too small to show it with confidence.
