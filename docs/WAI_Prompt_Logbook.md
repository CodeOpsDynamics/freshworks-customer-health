# Prompt Logbook – LCSAI WAI
**Himanshu Rai (XW013-25) · Freshworks Inc. · Tool: Claude (Anthropic)**

**How I worked:** I wrote the prompts, set every requirement, made every decision, designed the customer value logic (Step 3) and the recovery strategy (Step 6), and wrote all judgement statements. AI was used as an assistant for simulation, computation, coding and drafting. Quoted prompts are verbatim; *Summary of my brief* marks instructions I gave over several messages.

## Contribution by step

| Step | My contribution | AI assistance |
|---|---|---|
| 1 Data | Data brief, NRR anchor, verification rule; approved all 16 cleaning rules | Simulation code; defect list |
| 2 Goals | Independent review: cut, reworded and added goals; segment priority | First draft; consistency check |
| 3 Value | **Entire value model** (fields, weights, method) | **None** (arithmetic only) |
| 4–5 Onboarding, health | Weights, cut-offs, choice of option A after back-test | Metric calculation; options |
| 6 Strategy | **All diagnoses, playbooks, targets, Phase 2, green plan** | **None** (arithmetic only) |
| Workflow, dashboard, report | Requirements, HubSpot set-up, format, judgements, final approval | Code, configuration, drafting |

## Prompt log

### Entry 0 – Company choice
- **My prompt or instruction:** Reviewed the WAI guidelines and class tracker; asked for real SaaS firms with public CS metrics.
- **My contribution and decision:** **Chose Freshworks Inc.** and locked it in the class tracker; set the rule that every number must be anchored to Freshworks' public filings.
- **AI assistance:** Shortlisted firms with published NRR.
- **Checks:** NRR 104% confirmed in the Q3 2026 earnings release.

### Entry 1 – Step 1a · Data simulation
- **My prompt or instruction:** "Act as a CS data architect. Simulate a 100-customer Freshworks book … stratify 45/40/15 … calibrate portfolio NRR to 104% … correlate adoption, friction, NPS and churn through a hidden customer-fit factor." Added: verify every input on freshworks.com.
- **My contribution and decision:** **Designed the data brief**: segment mix, NRR anchor, correlated behaviour, real prices. Chose simulation over a flat public churn file so expansion and contraction behave like a real SaaS book.
- **AI assistance:** Wrote the simulator and generated six linked tables.
- **Checks:** Prices checked against freshworks.com; two plan errors found and corrected (Copilot availability; Freshservice Enterprise price marked as an assumption).

### Entry 2 – Step 1b · Cleaning
- **My prompt or instruction:** "Simulate a realistic raw export with typical defects … propose a cleaning rule for each defect with its trade-off — I will approve the rules before they're applied."
- **My contribution and decision:** **Approved all 16 rules**; asked for the three highest-impact rules to be re-tested, then chose: infer industry only from an unambiguous keyword (flagged), correct negative times (flagged), blank invalid NPS.
- **AI assistance:** Produced 47 defects with rule, trade-off and alternative.
- **Checks:** Impact tested: capping vs blanking NPS moves portfolio NPS only 25.0 → 24.6, but capping would invent a detractor.

### Entry 3 – Step 1c · Master file
- **My prompt or instruction:** Required live formulas rather than pasted values.
- **My contribution and decision:** **Chose auditability**: every KPI traces back to its source rows.
- **AI assistance:** Built the formula workbook.
- **Checks:** 3,509 formulas, 0 errors; NRR 104.0%, GRR 87.4%, NPS 25.

### Entry 4 – Step 2 · Goal map
- **My prompt or instruction:** "Act as a B2B customer success strategist … draft a customer goal map for each segment … tie every goal to a measurable field … I will decide the final map."
- **My contribution and decision:** **Wrote my own review of the draft**: cut 3 goals, reworded 7 to be measurable, **added the missing integration/stability goal** (140 integration + 163 bug tickets) and set the two-speed priority: grow mid-market, protect enterprise.
- **AI assistance:** Drafted 36 goals; cross-checked my review and proposed fixes for three logic gaps, which I accepted.
- **Checks:** Final map: 37 goals (32 shown, 5 partly shown); all counts recomputed from clean data.

### Entry 5 – Steps 4–5 · Metrics and weights
- **My prompt or instruction:** "Calculate per customer: time to first value … 90-day adoption … support friction … early churn … health components 0–100. Give me 2–3 weighting options … Don't pick one; I will."
- **My contribution and decision:** **Chose option A, equal weights, green ≥ 70 / red < 50**: options predict churn equally, so the simplest is easiest for CSMs; 9 red is an actionable workload.
- **AI assistance:** Computed metrics, options A/B/C and zone counts.
- **Checks:** Leakage-free back-test AUC 0.84 / 0.85 / 0.82; rounding mismatch found and fixed.

### Entry 6 – Step 4 · Onboarding index
- **My prompt or instruction:** Index to use the four guideline metrics.
- **My contribution and decision:** **Set equal weights** so no component can hide a problem in another; noted churned 39 vs expanded 75 as proof it works.
- **AI assistance:** Computed the index and bands.
- **Checks:** Limitation logged: 4 of 15 enterprises go live after day 90.

### Entry 7 – Step 3 · Customer value
- **My prompt or instruction:** **No AI** for the logic (guideline).
- **My contribution and decision:** **Designed the full value model myself**: fields and weights for expected, experienced and relationship value, min-max scaling and missing-value re-weighting.
- **AI assistance:** Arithmetic only, applying my specification.
- **Checks:** Segment means and 30 re-weighted cases checked.

### Entry 8 – Step 5 · Dashboard
- **My prompt or instruction:** *Summary of my brief:* "Build an interactive health-score dashboard that the professor can stress-test: weights and zone cut-offs must be adjustable live, with the effect on zones visible at once; open on my chosen model (option A, 70/50); host it on GitHub Pages so it stays accessible after submission."
- **My contribution and decision:** **Defined the dashboard brief** (live sensitivity testing, public hosting, my model as the default) and **reviewed the views** before publishing.
- **AI assistance:** Coded and published the dashboard; added presets, back-test AUC and customer drill-down.
- **Checks:** Tested: 0 errors; zone counts for every preset match the workbook.

### Entry 9 – Workflow · HubSpot
- **My prompt or instruction:** *Summary of my brief:* "Build a health-zone recovery workflow in HubSpot from my zone model: load the 92 scored accounts, enrol every yellow and red account, create CSM tasks, and keep evidence that survives the 14-day trial."
- **My contribution and decision:** **Set up the HubSpot account and trial**; triggers use my 70/50 cut-offs; **reviewed and approved the design** (red: 48-hour call → alert → 7-day re-check → escalation below 50; yellow: 5-day check-in); **flagged the trial-expiry risk**, so run evidence was captured.
- **AI assistance:** Configured properties, the import and the workflow steps.
- **Checks:** 43 accounts enrolled (34 yellow, 9 red) = model; 0 errors; 43 CSM tasks; screenshots archived.

### Entry 10 – Step 6 · Strategy
- **My prompt or instruction:** **Written independently** (guideline: no AI). AI used only afterwards to stress-test my targets.
- **My contribution and decision:** **Wrote every diagnosis, playbook, intervention and target** for 4 at-risk accounts and 1 green advocate; after the test, **kept my targets and sequenced a Phase 2** (feature workshops, ROI review, re-survey).
- **AI assistance:** Arithmetic only: re-scored my targets, holding other inputs constant.
- **Checks:** Targets lift health 7–16 points; three accounts leave red; none reaches green, hence Phase 2.

### Entry 11 – Report and presentation
- **My prompt or instruction:** *Summary of my brief:* "Draft the report and deck from my decisions, judgement statements and the logged outputs only. Prof. Saxena's WAI structure takes precedence over the institute policy; Part A on pages 1–5 and Part B on 6–8; APA 7th; every number traceable to the workbooks; course sample format; deck in two versions, with and without 2–3 minute speaker notes."
- **My contribution and decision:** **Set the structure, format and page limits; wrote all judgement statements**; reviewed each draft for accuracy and **approved the final text**.
- **AI assistance:** Drafted prose, figures, slides and speaker notes from my decisions.
- **Checks:** Figures checked against the workbooks; references checked against SEC filings and publishers; page limits checked.

## My judgement statements
- **Health-score weights:** “Since all three weighting options give almost the same AUC (0.82 to 0.85), tweaking the weights doesn't really improve churn prediction, so 25% each keeps the score simple and easy to explain to CSMs. The 70/50 cutoffs also give a realistic workload—9 red accounts to jump on right away and 34 yellow ones to watch, instead of flagging half the book as an emergency.”
- **Onboarding weights:** “Each metric captures a different piece of onboarding—how fast they go live, whether they actually use features, how much friction they hit, and early drop-off—so none of them should hide a problem in another. Equal weights keep it balanced, and the gap between churned (39) and expanded (75) accounts shows it already separates good onboarding from bad.”
- **Segment priority:** “Mid-market should be the main growth focus because it has the strongest NRR at 126%… Enterprise can't be ignored on retention since just 15 accounts hold two-thirds of the sample ARR at 97% NRR.”
- **Recovery sequencing:** “Fixing SLA breaches and getting seats active has to come first because customers won't adopt extra features or raise their NPS/CSAT while daily support is broken and half the team isn't even logging in.”
