# Freshworks Customer Health
**Customer success analytics for Freshworks Inc.: onboarding, health scoring and recovery**

Himanshu Rai · Roll No. XW013-25 · IIM Ranchi EMBA 2025–27
Working with AI project for *Leading Customer Success with Artificial Intelligence* (Prof. Shilpi Saxena)

**[Open the live dashboard](https://codeopsdynamics.github.io/freshworks-customer-health/)**

![Dashboard](docs/dashboard.png)

## The answer in three numbers
| Finding | Result | Meaning |
|---|---|---|
| Net revenue retention by segment | SMB 98% · Mid-market 126% · Enterprise 97% | The book's 104% depends on one growing segment |
| Onboarding index by renewal outcome | Churned 39 · Expanded 75 | The first 90 days are the earliest warning signal |
| Health score back-test | AUC 0.84 | The score ranks churned customers below retained ones 84% of the time |

## What is here
| Folder | Contents |
|---|---|
| `index.html` | Interactive dashboard: change the health-score weights and cut-offs, and every view updates. Works offline |
| `data/` | Master dataset (6 linked tables, live formulas, calibration to Freshworks' public metrics), raw export, Step 3–5 calculation workbooks |
| `code/` | `01`–`07` rebuild every file from scratch: simulation, cleaning, master workbook, onboarding and health metrics, weighting options, onboarding index, customer value |
| `report/` | Research report (.docx, .pdf), presentation deck and standalone dashboard |
| `appendices/` | Appendices 3.2–3.6: goal map, customer value table, onboarding effectiveness index, dashboard insights, Step 6 strategy table |

## Run it
```bash
pip install -r requirements.txt
cd code
python 01_simulate_customers.py 23
python 02_raw_export_and_cleaning.py
python 03_build_master_workbook.py
python 04_onboarding_health.py
python 05_weighting_options.py
python 06_onboarding_index.py
python 07_customer_value.py
```
Open the master workbook once in Excel and save it so its formulas are calculated.

## Use of AI
Claude (Anthropic) was used for data simulation, code, calculations and the dashboard. Customer value logic (Step 3) and the recovery strategy (Step 6) were done without AI, as the assignment requires. Every prompt, output and human decision is in the prompt logbook in the report.

## Limits
Customer-level data is synthetic: Freshworks does not publish it. Portfolio figures are calibrated to Freshworks' Q3 2026 results (NRR 104%) and freshworks.com pricing. The sample is stratified (45 SMB / 40 mid-market / 15 enterprise), so segment shares describe the sample, not Freshworks' SMB-heavy base.
