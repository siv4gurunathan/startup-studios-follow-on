# Speaker notes: 5 minutes (about 4:50)

Follows the professor's email: (1) topic, RQ, why interesting, (2) literature in 1–2 sentences, (3) X and Y, hypotheses and data, (4) result with significance and economic meaning, (5) conclusion.
About 520 words at a calm pace. Speak, don't read. The backup slides are only for questions.

---

## Title (0:00–0:10)
> Good morning. My project is: **do startup studios build better-funded start-ups?**

## Slide 1: Research question (0:10–0:55)
> A startup studio is different from a VC. It doesn't just invest; it **builds the company itself** and usually keeps **half of the company or more**. Studios say their companies do better, but I found **very little hard evidence**.
>
> So my question is: **do start-ups built by a studio raise follow-on funding more often than Y Combinator and similar start-ups?** My **X** is whether the company was built by a studio. My **Y** is whether it raised **a new round within three years**. This matters for any founder choosing between a studio and an accelerator.

## Slide 2: Literature (0:55–1:30)
> The literature points both ways. Some studies suggest **studios help**: which studio builds a company matters a lot for its funding, and German company builders grow faster. Others show that **control has a price**: studios keep big stakes. But **none compares studio companies with similar companies built outside studios**. That is my gap.

## Slide 3: Hypothesis (1:30–2:10)
> **H1**: studio-built start-ups are **more likely** to raise a new round, because studios cut weak ideas early and give more resources. It is refuted if the effect is zero or negative.
>
> **H2**: among studio companies, when a studio partner runs the company as an executive, a new round is **less likely**, because outside investors may see less room for the founder.

## Slide 4: Data (2:10–2:55)
> All the data is **free and public**: SEC Form D filings, which US start-ups file when they raise money, matched to 16 studio portfolios and the YC directory. I have **2,016 start-ups**: 65 from studios, 472 from YC, and 1,479 similar start-ups from the same industry, state and year.
>
> In the raw data, **52% of studio companies raised again, against 40% of similar start-ups**, borderline significant (p = 0.06). Studio companies also start with **bigger first rounds**: $2.3M against $1.0M.

## Slide 5: Model and main result (2:55–4:10)
> I use a logit and read it in percentage points. **Column 1** is the raw gap: **12 points**. With controls it **halves to about 7**, mainly because of those bigger first rounds. In **column 3**, with industry and year effects, it is **6.1 points: from about 40% to about 46%**. But it is **not significant** (p = 0.42), so I **cannot confirm** H1. For **H2**, the effect is +4.5 points, the opposite sign, and far from significant.
>
> I ran **three robustness checks fixed in advance**: a linear model, clustering by studio, and exact name matches only. The effect stays **positive every time, never significant**.

## Slide 6: Conclusion (4:10–4:50)
> To conclude: studio companies **lean towards** raising more often, but not significantly, and I find **no clear effect of studio involvement**. Among the studies I found, this is the first comparison of this kind, with free data.
>
> The main limit is **only 65 studio companies**, and studios may simply **pick good ideas**. The next step would be more studios, or paid data like PitchBook. Thank you.

---

## Timing checkpoints
| At | You should be on |
|---|---|
| 0:55 | Slide 2 (Literature) |
| 2:10 | Slide 4 (Data) |
| 2:55 | Slide 5 (Model and main result) |
| 4:10 | Slide 6 (Conclusion) |
| 4:50 | "Thank you" |

If you're running late, cut the first-round amounts on slide 4 and the "first comparison" sentence on slide 6. Don't read the robustness numbers; point at them.

## The one question: likely candidates (answer in 2–3 sentences)
- **"Your result isn't significant. What did you show?"** → The direction is positive (+6 pp) and stable in all my checks, but with 65 studio firms the estimate is too imprecise. The honest answer is "we don't know yet", and that's useful because studios' claims aren't backed by this data.
- **"Do studios cause better funding?"** → I can't say that. Studios choose their ideas, so it could be selection. That's why I compare with YC, which is also selective, and only say "associated with".
- **"What is Form D?"** → The filing US start-ups must send to the SEC when they raise private money; it's public and free, so I can follow every company's funding rounds.
- **"Who are the similar start-ups?"** → Young US companies from the same industry, state and year that raised money but weren't built by a studio or YC. Not necessarily VC-backed.
- **"Why a logit?"** → The outcome is yes/no; a logit keeps probabilities between 0 and 100%, and I report the result in percentage points.
- **"Tell me more about H2."** → H2: among studio companies, those where a studio partner runs the company as an executive would raise less often. The raw effect is +4.5 points, the opposite sign, and far from significant (p = 0.81); with 65 firms I can't say whether involvement helps or hurts.
- **"Is the result robust?"** → In two checks the effect stays around +6 points (a linear model, and clustering by studio). In the third, using only exact name matches, the full model can't be estimated with so few firms; without fixed effects it's +10.9. It's positive every time, but never significant.
- **"Why only 65 studio companies?"** → I could only keep companies I could confirm were studio-built and find in SEC filings, then I kept young tech firms with a full 3-year window.
