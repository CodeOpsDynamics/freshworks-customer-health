# Prompt Logbook – LCSAI WAI
**Himanshu Rai (XW013-25) · Freshworks Inc. · Tool: Claude (Anthropic)**

**Principle:** AI for simulation, computation and drafting; every decision, the customer value logic (Step 3) and the strategy (Step 6) are my own. Each entry records the prompt, the output, how I verified it and what I decided.

## AI-use compliance by step

| Step | AI role | My judgement |
|---|---|---|
| 1 Data | Simulated data, proposed cleaning rules | Verified inputs, approved each rule |
| 2 Goals | Drafted goal map, cross-checked my review | Cut, reworded and added goals; set priority |
| 3 Value | **None** (arithmetic only) | Entire value logic and weights |
| 4–5 Onboarding, health | Computed metrics and weighting options | Chose weights and cut-offs after back-test |
| 6 Strategy | **None** (arithmetic only) | All diagnoses, playbooks and targets |
| Workflow, dashboard, report | Built and drafted from my decisions | Verified outputs; approved final text |

## Prompt log

### Entry 1 – Step 1a · Data simulation (18 Dec)
- **Prompt:** “Act as a CS data architect. Simulate a 100-customer Freshworks book (Freshdesk, Freshdesk Omni, Freshservice, Freddy AI) across six linked tables. Stratify 45/40/15 by SMB, mid-market and enterprise. Calibrate portfolio NRR to Freshworks' reported 104% (Q3 2026) and use current list prices. Make adoption, friction, NPS and churn correlated through a hidden customer-fit factor, so the data behaves like real CS data. Every input must be verified on freshworks.com, and real data must be used wherever it exists.”
- **AI output:** Python simulator; six linked tables (accounts, subscriptions, usage, tickets, renewals, surveys); NRR calibrated via one expansion factor.
- **Verification and evaluation:** Checked every price and plan against freshworks.com. Found two errors and corrected them: Copilot is available on Freshservice Pro/Enterprise; Freshservice Enterprise price is "contact sales", so $119 is a documented assumption.
- **My decision:** Simulated instead of using a flat public churn file, because multi-product expansion and contraction must behave like a real SaaS book.

### Entry 2 – Step 1b · Cleaning (18 Dec)
- **Prompt:** “Simulate a realistic raw helpdesk/CRM export for this book with typical defects (duplicates, mixed date formats, out-of-range survey scores, orphan records, text-formatted numbers). Then propose a cleaning rule for each defect with its trade-off — I will approve the rules before they're applied.”
- **AI output:** 47 defective records across 16 defect types, each with a rule, trade-off and alternative.
- **Verification and evaluation:** Stress-tested the three highest-impact rules on the data: capping vs blanking NPS moves portfolio NPS only 25.0 → 24.6, but capping FW-C034's −1 would invent a detractor.
- **My decision:** Approved: infer industry only from an unambiguous name keyword (flagged); take absolute value of negative resolution times (flagged); blank out-of-range NPS.

### Entry 3 – Step 1c · Master file (18 Dec)
- **Prompt:** Build script re-run after cleaning decisions.
- **AI output:** Master workbook: 100 × 36, 3,509 live formulas, calibration, cleaning log, dictionary.
- **Verification and evaluation:** Recalculated: 0 formula errors; NRR 104.0%, GRR 87.4%, NPS 25 reproduce the calibration targets.
- **My decision:** Live formulas over pasted values so every KPI traces back to its source rows.

### Entry 4 – Step 2 · Goal map (31 Dec)
- **Prompt:** “Act as a B2B customer success strategist. Using stated_business_goal, segment and engagement_model from Accounts, the NPS/CSAT verbatims and the support-ticket categories, draft a customer goal map for each segment (SMB, Mid-market, Enterprise). Cover functional, economic and relational goals, each split into one superordinate goal and 2–3 subordinate goals. Tie every goal to a measurable field in the dataset, and mark which goals the data shows and which are assumed. I will decide the final map.”
- **AI output:** Draft of 36 goals with fields, evidence and status (27 shown, 5 partly, 4 assumed).
- **Verification and evaluation:** Independent review: cut 3, reworded 7 to be measurable, added the missing integration/stability goal (140 integration + 163 bug tickets). AI cross-check corrected figures read from the raw export and flagged three logic gaps; I reviewed its proposed fixes and accepted them.
- **My decision:** Final map of 37 goals (32 shown, 5 partly shown). Priority: grow mid-market, protect enterprise, with a sampling caveat.

### Entry 5 – Steps 4–5 · Metrics & weights (31 Dec)
- **Prompt:** “Calculate per customer: time to first value (signup to go-live), feature adoption in the first 90 days, support friction in the first 90 days (ticket volume, high/urgent share, SLA breaches) and early churn. Then calculate health-score components for value realisation, adoption, support friction and relationship (NPS, CSAT, renewal status), each normalised 0–100. Give me 2–3 weighting options with their trade-offs and show how many customers land in green, yellow and red under each. Don't pick one; I will.”
- **AI output:** Metrics workbook; options A/B/C with zone counts at 70/50 and 75/55.
- **Verification and evaluation:** Required a leakage-free back-test (renewal outcome removed): AUC 0.84 / 0.85 / 0.82. Caught a rounding mismatch in option C counts and had scores kept unrounded.
- **My decision:** Option A, equal weights, green ≥ 70 / red < 50: options predict churn equally, so the simplest is easiest for CSMs; 9 red is an actionable workload.

### Entry 6 – Step 4 · Onboarding index (31 Dec)
- **Prompt:** Index built from the Step 4–5 metrics.
- **AI output:** Onboarding effectiveness index: book 65.1; churned 39.1 vs expanded 75.2.
- **Verification and evaluation:** Flagged a limitation: a signup-based 90-day window penalises enterprises that go live after day 90 (4 of 15).
- **My decision:** Equal weights, so no component can hide a problem in another.

### Entry 7 – Step 3 · Customer value (31 Dec)
- **Prompt:** No AI for the logic (guideline). AI supplied only a blank field list.
- **AI output:** Arithmetic only: my specification applied to 100 customers.
- **Verification and evaluation:** Checked segment means and missing-value re-weighting (26 relationship, 4 experienced).
- **My decision:** My own fields and weights for expected, experienced and relationship value; kept expected value as "upfront commitment".

### Entry 8 – Step 5 · Dashboard (31 Dec)
- **Prompt:** “Make the dashboard interactive so weights and cut-offs can be changed live; publish on GitHub Pages.”
- **AI output:** Interactive dashboard: weight sliders, presets, seven views, customer drill-down.
- **Verification and evaluation:** Tested in headless Chrome: 0 errors; zone counts for every preset match the Python output.
- **My decision:** Default set to my chosen model; presets B and C kept for sensitivity.

### Entry 9 – Workflow · HubSpot (31 Dec)
- **Prompt:** Build the health-zone recovery workflow in HubSpot from the scored customer file.
- **AI output:** Custom properties, import of 92 active customers, branching recovery workflow.
- **Verification and evaluation:** Verified on publishing: 43 enrolled (34 yellow, 9 red) = model; 43 runs, 0 errors, 43 CSM tasks.
- **My decision:** Red: 48-hour call, alert, 7-day escalation; yellow: 5-day adoption check-in.

### Entry 10 – Step 6 · Strategy (31 Dec)
- **Prompt:** No AI for the strategy (guideline). AI supplied only customer facts.
- **AI output:** Arithmetic only: improvement model re-scoring my recovery targets.
- **Verification and evaluation:** Model showed targets lift health 7–16 points but none reaches green.
- **My decision:** My diagnoses, playbooks and targets for 4 at-risk accounts and 1 green account; kept targets and added a Phase 2.

### Entry 11 – Report & deck (1 Jan)
- **Prompt:** “Draft the report and presentation from my decisions and the logged outputs, in the course format.”
- **AI output:** Draft text, figures, appendices, slides and speaker notes.
- **Verification and evaluation:** Checked every figure against the workbooks; verified references against SEC filings and publishers; checked the 8-page limit.
- **My decision:** Reviewed and approved the final text; my judgements are quoted verbatim.

## My judgement statements (written without AI)
- **Health-score weights:** “Since all three weighting options give almost the same AUC (0.82 to 0.85), tweaking the weights doesn't really improve churn prediction, so 25% each keeps the score simple and easy to explain to CSMs. The 70/50 cutoffs also give a realistic workload—9 red accounts to jump on right away and 34 yellow ones to watch, instead of flagging half the book as an emergency.”
- **Onboarding weights:** “Each metric captures a different piece of onboarding—how fast they go live, whether they actually use features, how much friction they hit, and early drop-off—so none of them should hide a problem in another. Equal weights keep it balanced, and the gap between churned (39) and expanded (75) accounts shows it already separates good onboarding from bad.”
- **Recovery sequencing:** “Fixing SLA breaches and getting seats active has to come first because customers won't adopt extra features or raise their NPS/CSAT while daily support is broken and half the team isn't even logging in.”
