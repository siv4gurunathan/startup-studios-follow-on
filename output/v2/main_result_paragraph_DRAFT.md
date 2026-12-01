# C2. Main result, H1 (DRAFT, rewrite or approve)

Source: `scripts/main_logit_v2.py` on `output/v2/analysis_sample_v2.csv` (21/10/2026). Logit, average marginal effects in percentage points, delta-method SEs clustered by matching cell (268 clusters). N = 2,016 in all three columns, equal to the sample log.

| Dependent: follow-on within 3 years | (1) raw | (2) controls | (3) controls + FE |
|---|---|---|---|
| Studio-built | +11.9 (7.5) | +6.7 (7.6) | +6.1 (7.5) |
| Y Combinator | +4.9** (2.3) | +2.3 (2.3) | +2.8 (2.4) |
| Studio − YC (Wald) | +7.0 (7.6), p = 0.36 | +4.5 (7.6), p = 0.56 | +3.3 (7.5), p = 0.66 |
| Controls (ln amount, not-disclosed, CA/NY/MA/WA) | No | Yes | Yes |
| Industry FE, first-raise-year FE | No | No | Yes |
| N | 2,016 | 2,016 | 2,016 |
| Pseudo-R² | 0.002 | 0.020 | 0.049 |

Base rate: 40.4% of matched controls raise a follow-on round within three years. *, **, ***: 10%, 5%, 1%.

**Four-sentence paragraph (slide 54 format):**
Column (3) tests H1. Studio-built start-ups are 6.1 percentage points more likely than matched ordinary start-ups to raise a follow-on round within three years (SE 7.5, p = 0.42), about 15% above the controls' base rate of 40.4%, and 3.3 points more likely than YC start-ups (p = 0.66); neither difference is statistically significant. The estimate is about half the raw difference of 11.9 points, because studio firms raise larger first rounds, as the univariate comparison anticipated; its 95% confidence interval (−8.6 to +20.8 points) includes zero but also includes the +5-point effect the plan treats as meaningful, so by the pre-registered criterion H1 is neither supported nor refuted. With only 65 studio firms, and no way to separate the studios' choice of good ideas from the help they give, the design cannot identify a causal effect.

---

# C2. Main result, H2 (DRAFT, rewrite or approve), following plan v2

| Dependent: follow-on within 3 years (studio firms only) | (1) raw |
|---|---|
| Studio partner listed as executive | +4.5 (18.7), p = 0.81 |
| N | 65 (18 with an executive studio partner, 47 without) |
| Pseudo-R² | 0.001 |
| Fisher's exact test (univariate) | 55.6% vs 51.1%, p = 0.79 |

Logit AME in percentage points; delta-method SE clustered by matching cell (52 clusters). Columns (2) and (3) of the original plan cannot be estimated: with 65 firms some regressors perfectly predict the outcome (plan v2, change log).

**Paragraph:**
Column (1) tests H2, the only column that can be estimated with 65 studio firms. Start-ups where a studio partner is listed as an executive are 4.5 percentage points *more* likely to raise a follow-on round (SE 18.7, p = 0.81), the opposite of the expected sign, and Fisher's exact test agrees (55.6% against 51.1%, p = 0.79). The 95% confidence interval (about −32 to +41 points) is so wide that it includes zero and both meaningful negative and positive effects, so H2 is neither supported nor refuted; the data are simply too few to say whether deep studio involvement helps or hurts. Beyond the small sample, the measure only captures current studio partners, which would bias the estimate toward zero.
