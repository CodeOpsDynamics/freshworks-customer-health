# Prompt Logbook – LCSAI WAI (Himanshu Rai, XW013-25)

AI tool: Claude (Anthropic), claude.ai project "LCSAI – Customer Success with AI".
Rule followed: each entry records the prompt exactly as sent, what the AI produced, and the human checks and decisions made on it. AI analysis and the student's decision are recorded separately. Steps 3 (customer value) and 6 (strategy) were done without AI, as the guidelines require.

---

## Entry 0 – Company selection research (pre-step)
- **Date:** 18 Dec 2026
- **Prompt (summary of exchange):** asked the AI to review the WAI guidelines, the course outline and the company tracker, and to propose a real SaaS company with public CS metrics.
- **AI output:** shortlisted Freshworks (NRR 104%, Q3 2026; customers > $100K ARR up 25%; customers > $5K ARR up 5%) and HubSpot (NRR 101%).
- **Human decision:** chose Freshworks Inc. and locked it in the class tracker (row 13, 18.12.26).

## Entry 1 – Step 1a: Data creation
- **Date / time:** 18 Dec 2026, 13:13 IST
- **Prompt (verbatim):**
  > Act as a CS data architect. Simulate a 100-customer Freshworks book (Freshdesk, Freshdesk Omni, Freshservice, Freddy AI) across six linked tables. Stratify 45/40/15 by SMB, mid-market and enterprise. Calibrate portfolio NRR to Freshworks' reported 104% (Q3 2026) and use current list prices. Make adoption, friction, NPS and churn correlated through a hidden customer-fit factor, so the data behaves like real CS data.
- **Human instruction added in the same message:** every input must be verified on freshworks.com, and real data must be used wherever it exists.
- **AI output:** a Python simulator (01_simulate_customers.py) producing six tables: Accounts, Subscriptions, Feature_Usage, Support_Tickets, Churn_Renewal, NPS_CSAT. Prices, plan features and add-ons from freshworks.com pricing pages; Freddy AI effects follow freshworks.com claims; NRR calibrated to 104% with a single expansion scaling factor (1.15).
- **Verification and corrections (human-directed):** Freshservice Enterprise is "contact sales" on the official page, so $119 is a documented assumption sourced to a freshworks.com article. Copilot was found to be available on Freshservice Pro and Enterprise; the simulator was corrected.
- **Student's evaluation / judgement (31 Dec 2026):** I decided to simulate the Freshworks customer dataset and calibrate it to their real 104% NRR rather than pull a random Kaggle file because generic churn datasets don't capture how a real multi-product B2B SaaS business works. Most public datasets are flat tables with vague features, whereas here I needed realistic expansion, contraction, and renewal dynamics across accounts, subscriptions, feature usage, support tickets, and surveys. To keep it grounded in reality, I checked Freshworks' actual product lineup and public pricing on freshworks.com—matching real products and tiers like Freshdesk, Freshdesk Omni, and Freshservice (Starter, Growth, Pro), per-agent pricing, monthly vs. annual billing uplifts, and add-ons like Freddy AI Agent and Copilot seats—so the ARR calculations actually reflect what a Freshworks customer would pay.

## Entry 2 – Step 1b: Raw export and cleaning
- **Date / time:** 18 Dec 2026, 13:23 IST
- **Prompt (verbatim):**
  > Simulate a realistic raw helpdesk/CRM export for this book with typical defects (duplicates, mixed date formats, out-of-range survey scores, orphan records, text-formatted numbers). Then propose a cleaning rule for each defect with its trade-off — I will approve the rules before they're applied.
- **AI output:** a raw export (Freshworks_CS_Raw_Data.xlsx) with 47 defective records across 16 defect types, each with a proposed cleaning rule, its trade-off and an alternative.
- **Follow-up instruction from the student (13:25 IST):** the approve-or-alternative decision on the three most consequential rules (3, 11, 14) must be thought through several times before concluding.
- **AI analysis of rules 3, 11 and 14, tested against the data:**
  - Rule 3, missing industry (FW-C037 "Helix EdTech Ltda", FW-C052 "Orbit Capital Inc."): "Unclassified" loses both accounts from industry cuts; both names carry an unambiguous keyword; industry is not a health-score input. Recommendation: infer only from an unambiguous keyword and add an `industry_inferred` flag.
  - Rule 11, negative resolution times (FW-T00022, FW-T00177, FW-T00314): absolute values sit inside the observed range, so a sign error is most plausible; blanking removes the SLA outcome. Recommendation: absolute value, recompute SLA, `resolution_corrected` flag (changes breach rate by about 0.2 pp).
  - Rule 14, out-of-range NPS (FW-C003 = 11; FW-C034 = −1): portfolio NPS 25.0 blanked vs 24.6 capped; capping −1 would wrongly record a detractor. Recommendation: blank.
- **Student decision (18 Dec 2026, 13:35 IST):** approved the recommended option for rules 3, 11 and 14; all other rules accepted as proposed.
- **Applied and verified (13:40 IST):** FW-C037 → EdTech and FW-C052 → FinTech & BFSI (flagged); three tickets corrected (two now breach SLA); NPS for FW-C003 and FW-C034 blanked; portfolio NPS 25.0 (n = 140). Clean tables: Accounts 100, Subscriptions 127, Feature_Usage 1,149, Support_Tickets 885, Churn_Renewal 100, NPS_CSAT 270.
- **Student's evaluation / judgement (31 Dec 2026):**
  - Inferring the two industries: Leaving them as "Unclassified" would have created a tiny, useless bucket in my segment breakdowns and skewed industry-level comparisons. Since the company names and context made their vertical pretty clear, inferring them kept those accounts usable in the analysis instead of artificially isolating them.
  - Correcting negative times: Deleting rows with negative response or resolution times would have meant throwing away valid support tickets—losing real context around SLA breaches, volume, CSAT, and customer health. Since a negative duration is usually just a sign-flip or timestamp-order issue rather than a fake ticket, correcting it preserves the integrity of the dataset.
  - Blanking invalid NPS scores: Scores outside the 0–10 scale (like an 11) are clear data-entry or export errors, not "slightly enthusiastic" promoters. If you cap them at 0 or 10, you're guessing the customer's true intent and artificially inflating your Promoter or Detractor counts. Blanking them out removes the bad value while still keeping the rest of the survey row (like their CSAT, effort score, or verbatim comment) intact.

## Entry 3 – Step 1c: Master data file
- **Date:** 18 Dec 2026 (built); logged 31 Dec 2026
- **Prompt:** no separate prompt; produced by 03_build_master_workbook.py from the Entry 1 request and re-run after the Entry 2 cleaning decisions.
- **AI output:** Freshworks_CS_Master_Dataset.xlsx: Master sheet (100 rows, 36 columns) of live formulas over the six cleaned tables, plus Calibration, Cleaning_Log and Data_Dictionary sheets.
- **Verification:** recalculated in LibreOffice: 3,509 formulas, 0 errors. NRR 104.0%, GRR 87.4%, NPS 25, logo churn at first renewal 14.3%.
- **Student's evaluation / judgement (31 Dec 2026):** I used live Excel formulas instead of pasted values because auditability and maintainability matter way more than a static snapshot. With live formulas, anyone reviewing the workbook can click on a KPI—whether it's ARR, NRR, SLA breach rate, or NPS—and trace it straight back to the exact source rows in the raw tabs. It also eliminates copy-paste errors and means that if a number gets cleaned, corrected, or updated downstream, the entire master summary updates automatically instead of silently going out of sync.

## Entry 4 – Step 2: Customer goal map
- **Date / time:** 31 Dec 2026, 18:24 IST
- **Prompt (verbatim):**
  > Act as a B2B customer success strategist. Using stated_business_goal, segment and engagement_model from Accounts, the NPS/CSAT verbatims and the support-ticket categories, draft a customer goal map for each segment (SMB, Mid-market, Enterprise). Cover functional, economic and relational goals, each split into one superordinate goal and 2–3 subordinate goals. Tie every goal to a measurable field in the dataset, and mark which goals the data shows and which are assumed. I will decide the final map
- **AI output:** Step2_Customer_Goal_Map_DRAFT.docx: 36 goals with fields, evidence and status (27 shown, 5 partly, 4 assumed), a segment evidence table and cross-segment patterns.
- **Verification:** every count computed in Python from the cleaned tables.
- **Student review (31 Dec, 18:44 IST, without AI):** keep 21, cut 3, reword 7; added reliable integrations and product stability (140 integration, 163 bug tickets, 6 CRM verbatims); two-speed segment priority (protect enterprise, grow mid-market).
- **AI check of the review (19:05 IST):** corrected figures read from the raw export (mid-market ARR $3.72M, net expansion $465k, 140 integration tickets); flagged the sample caveat and three logic gaps.
- **Student decision (19:32 IST):** asked the AI to resolve the gaps. Adopted: all superordinate goals kept; mid-market SLA goal kept with superordinate "Deliver fast, reliable service as ticket volume grows"; enterprise relational onboarding goal replaced by "An engaged executive sponsor through regular business reviews"; integration goal added in all segments; segment priority kept with the sampling caveat.
- **Final output:** Step2_Customer_Goal_Map.docx: 25 kept, 8 reworded, 3 cut, 4 added = 37 goals (32 shown, 5 partly shown).

## Entry 5 – Steps 4 and 5: Onboarding metrics and health-score components
- **Date / time:** 31 Dec 2026, 18:44 IST
- **Prompt (verbatim):**
  > Calculate per customer: time to first value (signup to go-live), feature adoption in the first 90 days, support friction in the first 90 days (ticket volume, high/urgent share, SLA breaches) and early churn. Then calculate health-score components for value realisation, adoption, support friction and relationship (NPS, CSAT, renewal status), each normalised 0–100. Give me 2–3 weighting options with their trade-offs and show how many customers land in green, yellow and red under each. Don't pick one; I will.
- **AI output:** Step4_5_Onboarding_and_Health_Calculations.xlsx and scripts 04/05. Median TTFV SMB 12, mid-market 24, enterprise 37 days. Options A 25/25/25/25, B 35/20/15/30, C 20/35/25/20; at 70/50: A 49/34/9, B 55/27/10, C 49/33/10 (C corrected after a rounding fix). Leakage-free AUC A 0.84, B 0.85, C 0.82.
- **Student decision (19:32 IST):** Option A with green ≥ 70 and red < 50.
- **Student's own reasoning (written without AI):** "Since all three weighting options give almost the same AUC (0.82 to 0.85), tweaking the weights doesn't really improve churn prediction, so 25% each keeps the score simple and easy to explain to CSMs. The 70/50 cutoffs also give a realistic workload—9 red accounts to jump on right away and 34 yellow ones to watch, instead of flagging half the book as an emergency."

## Entry 6 – Step 4: Onboarding effectiveness index
- **Date / time:** 31 Dec 2026, 19:50 IST
- **Basis:** Entry 5 metrics; equal weights (TTFV, 90-day adoption, 90-day friction, early churn), bands 70+ / 50–69 / < 50.
- **AI output:** Step4_Onboarding_Effectiveness_Index.docx and 06_onboarding_index.py. Book 65.1; SMB 63.0, mid-market 68.6, enterprise 62.3; expanded 75.2, renewed 65.3, churned 39.1. Limitation: 4 of 15 enterprises went live after day 90.
- **Student's own reasoning (written without AI):** "Each metric captures a different piece of onboarding—how fast they go live, whether they actually use features, how much friction they hit, and early drop-off—so none of them should hide a problem in another. Equal weights keep it balanced, and the gap between churned (39) and expanded (75) accounts shows it already separates good onboarding from bad."

## Entry 7 – Step 3: Customer value (NO AI for the logic)
- **Date / time:** 31 Dec 2026, 20:10 IST
- **Student's work (without AI):** completed Step3_Customer_Value_Worksheet_Completed.xlsx from a blank template. Expected: arr_at_start 35%, features_available 25%, agents_licensed 20%, copilot_seats 20%. Experienced: features_used 25%, active users 25%, ticket CSAT 20%, days to go-live 15% (lower better), SLA breach 15% (lower better). Relationship: latest NPS 30%, current ARR 30%, survey CSAT 20%, effort 20% (lower better). Min-max, weighted average, re-weighting when missing.
- **AI use (arithmetic only):** 07_customer_value.py. SMB 3.9/39.3/39.4; mid-market 16.7/50.6/51.9; enterprise 58.6/59.2/65.9. Churned experienced 31.9, relationship 15.2 vs expanded 56.6 and 61.1.

## Entry 8 – Step 5: Interactive health dashboard
- **Date / time:** 31 Dec 2026, 20:19–21:00 IST
- **Instruction:** interactive so the professor can change it; host on GitHub.
- **AI output:** index.html with weight sliders, cut-offs, presets A/B/C (A default), live zones, ARR by zone, AUC, histogram and seven views.
- **Verification:** headless Chrome, no errors; preset zone counts match Python.

## Entry 9 – Workflow: automated recovery in HubSpot
- **Date / time:** 31 Dec 2026, 20:28–21:00 IST
- **Instruction:** "log into HubSpot and build it" (the student created the account and trial himself).
- **AI output:** custom properties; import of 92 active customers; workflow "Freshworks CS: Health-zone recovery workflow" (yellow/red trigger; red: 48h recovery call task, alert email, 7-day wait, escalation if still < 50; yellow: 5-day adoption check-in task).
- **Verification:** 43 enrolled (34 yellow, 9 red), 43 runs, 34 complete, 9 in delay, 0 errors, 43 tasks. Screenshots in docs/hubspot/.

## Entry 10 – Step 6 strategy and judgement statements (NO AI)
- **Date / time:** 31 Dec 2026, 21:08 IST
- **Student's work (without AI):** completed My_Judgement_Answers.xlsx (data/Step6_and_Judgements_Student_Completed.xlsx): judgements 1a–1c and 2; Step 6 for FW-C100, FW-C091, FW-C051 and FW-C017.
- **AI use (arithmetic only):** 08_improvement_model.py: C100 55.7 → 62.5; C091 44.9 → 55.3; C051 36.1 → 47.0; C017 39.3 → 55.7. Reported as a fact that targets do not reach the stated health targets.
- **Student decision on the gap (21:17 IST, without AI):** kept the targets. "Fixing SLA breaches and getting seats active has to come first because customers won't adopt extra features or raise their NPS/CSAT while daily support is broken and half the team isn't even logging in." Phase 2 (days 60–90): feature-adoption workshops, QBR with updated ROI, CSAT/NPS re-survey.
- **Green-zone plan (without AI):** FW-C096 Granite Cloud: case study and reference/referral programme, cross-sell at next QBR; track reference-influenced pipeline/ARR, reference calls or referrals, NPS ≥ 9 and multi-product expansion ARR.

## Entry 11 – Report, appendices and video script (drafting)
- **Date / time:** 31 Dec 2026, 21:20 IST
- **Instruction:** write the report from my decisions, judgements and the logged outputs, in the professor's format.
- **AI output:** report (.docx/.pdf), appendices 3.5 and 3.6, figures, video script. References checked against SEC filings and publisher pages.
- **Rules applied:** judgement quotes and Step 3/6 content unchanged in meaning; Step 6 shortened in the body, full in Appendix 3.6.
- **Student review:** to read and approve before submission.

## Entry 12 – Final formatting (1 Jan 2027)
- **Instruction:** "Video I'll record; you do everything else. Use the sample files' format (green colour etc.) for the report and PPT." The problem-statement wording stays as drafted.
- **AI output:** report restyled to the course sample format (green double page border, header/footer, IIM Ranchi cover, green Key insight and My judgement boxes, Part B "Workflow and Dashboard (Pages 6–8)" with sections A–F); charts recoloured navy/gold; CSAT/NPS-by-zone chart added (NPS +65 / 0 / −88; CSAT 81 / 62 / 48); appendices bordered; deck charts regenerated.
- **Checks:** Part A still pages 1–5, Part B pages 6–8.
