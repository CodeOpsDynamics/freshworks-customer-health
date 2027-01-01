const fs = require('fs');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, AlignmentType,
  HeadingLevel, ImageRun, PageBreak, Footer, PageNumber, NumberFormat, BorderStyle, ExternalHyperlink,
  PositionalTab, PositionalTabAlignment, PositionalTabLeader, PositionalTabRelativeTo, TableLayoutType } = D;

const PAGES = fs.existsSync('pages.json') ? JSON.parse(fs.readFileSync('pages.json')) : {};
const step6 = JSON.parse(fs.readFileSync('step6.json')).slice(1);
const W = 9026; // A4 content width, 1-inch margins
const F = 'Times New Roman';
const REPO = 'https://github.com/CodeOpsDynamics/freshworks-customer-health';
const DASH = 'https://codeopsdynamics.github.io/freshworks-customer-health/';

// inline **bold** and _italic_
function runs(t, o = {}) {
  const out = [];
  t.split(/(\*\*[^*]+\*\*|~[^~]+~)/).forEach(s => {
    if (!s) return;
    if (s.startsWith('**')) out.push(new TextRun({ text: s.slice(2, -2), bold: true, font: F, ...o }));
    else if (s.startsWith('~') && s.endsWith('~') && s.length > 2) out.push(new TextRun({ text: s.slice(1, -1), italics: true, font: F, ...o }));
    else out.push(new TextRun({ text: s, font: F, ...o }));
  });
  return out;
}
const P = (t, o = {}) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 360 }, ...o });
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, font: F })] });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: F })] });
const B = (t, lvl = 0) => new Paragraph({ children: runs(t), numbering: { reference: 'bul', level: lvl }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 40, line: 360 } });
function judge(title, text, plain) {
  const g = '2E8B57';
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ cantSplit: true, children: [new TableCell({
    width: { size: W, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill: 'E3F4EA' },
    borders: { top: { style: BorderStyle.SINGLE, size: 6, color: g }, bottom: { style: BorderStyle.SINGLE, size: 6, color: g }, right: { style: BorderStyle.SINGLE, size: 6, color: g }, left: { style: BorderStyle.SINGLE, size: 24, color: g } },
    margins: { top: 100, bottom: 100, left: 160, right: 160 },
    children: [new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: 300 }, children: [new TextRun({ text: title + ' ', bold: true, font: F, size: 22 }), ...runs(plain ? text : '“' + text + '”', { size: 22, italics: !plain })] })] })] })] });
}
const insight = (t, x) => [gap(40), judge('Key insight:', t, true), gap(60)];
function img(file, wIn, cap) {
  const buf = fs.readFileSync(file);
  const { w, h } = require('./sizes.json')[file];
  const wpx = wIn * 96, hpx = wpx * h / w;
  const ext = file.endsWith('.jpg') ? 'jpg' : 'png';
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 20 }, keepNext: true,
    children: [new ImageRun({ type: ext, data: buf, transformation: { width: wpx, height: hpx }, altText: { title: cap, description: cap, name: cap } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: runs(cap, { size: 19, italics: true, color: '444444' }) })];
}
const bd = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
const borders = { top: bd, bottom: bd, left: bd, right: bd };
function table(cols, rows, opt = {}) {
  const sz = opt.size || 19;
  const mk = (txt, w, head, fill) => new TableCell({
    borders, width: { size: w, type: WidthType.DXA }, margins: { top: 40, bottom: 40, left: 70, right: 70 },
    shading: head ? { type: ShadingType.CLEAR, fill: '0B2B5C' } : (fill ? { type: ShadingType.CLEAR, fill } : undefined),
    children: String(txt).split('\n').map(line => new Paragraph({ keepNext: !!opt.keep, spacing: { after: 0, line: 240 }, children: runs(line, { size: sz, color: head ? 'FFFFFF' : undefined, bold: head || undefined }) })),
  });
  const widths = cols.map(c => c[1]);
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: cols.map(c => mk(c[0], c[1], true)) }),
      ...rows.map((r, i) => new TableRow({ cantSplit: true, children: r.map((t, j) => mk(t, widths[j], false, (opt.fills && opt.fills[i]) || (j === 0 && opt.firstFill ? 'F2F2F2' : undefined))) }))],
  });
}
const cap = t => new Paragraph({ spacing: { before: 80, after: 40 }, keepNext: true, children: runs(t, { size: 20, italics: true }) });
const gap = (a = 80) => new Paragraph({ spacing: { after: a }, children: [] });
const link = (text, url) => new ExternalHyperlink({ link: url, children: [new TextRun({ text, style: 'Hyperlink', font: F })] });

// ---------------- COVER ----------------
const C = (t, o = {}, sp = 80) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: sp }, children: [new TextRun({ text: t, font: F, ...o })] });
const cover = [
  gap(200),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 500 }, children: [new ImageRun({ type: 'png', data: fs.readFileSync('fig/iim_logo.png'), transformation: { width: 150, height: 101 }, altText: { title: 'IIM Ranchi', description: 'IIM Ranchi logo', name: 'logo' } })] }),
  C('INDIAN INSTITUTE OF MANAGEMENT RANCHI', { bold: true, size: 24 }, 60),
  C('EXECUTIVE MASTER OF BUSINESS ADMINISTRATION (EMBA)', { bold: true, size: 24 }, 700),
  C('“Individual Assignment Project for EMBA (Batch 2025-27 Winter)”', { size: 22 }, 60),
  C('Submitted for the course', { size: 22 }, 500),
  C('“Leading Customer Success with Artificial Intelligence (LCSAI)”', { bold: true, size: 28 }, 80),
  C('Leading Customer Success with AI — Working with AI (WAI) Individual Assignment', { italics: true, size: 21, color: 'C0504D' }, 160),
  C('Protecting and Growing Net Revenue Retention at Freshworks Inc.: A Health-Score-Led Customer Success Strategy', { bold: true, size: 30, color: '1F3C88' }, 2200),
  ...[['Submitted by: ', 'Himanshu Rai'], ['Roll No: ', 'XW013-25'], ['Faculty Guide: ', 'Prof. Shilpi Saxena'], ['Date of Submission: ', '12th Jan 2027']].map(([a, b]) =>
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [new TextRun({ text: a, bold: true, font: F, size: 22 }), new TextRun({ text: b, font: F, size: 22, bold: a.startsWith('Submitted') || a.startsWith('Roll') || a.startsWith('Faculty') })] })),
  gap(300),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 }, children: [new TextRun({ text: 'Live dashboard: ', bold: true, font: F, size: 19 }), link(DASH, DASH)] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Repository: ', bold: true, font: F, size: 19 }), link(REPO, REPO)] }),
];

// ---------------- TOC (manual, page numbers from pass 1) ----------------
const tocItems = [
  ['Part A – Research report', null, true],
  ['1. Executive summary', 'Executive summary'], ['2. Company context and problem', 'Company context and problem'],
  ['3. Literature review', 'Literature review'], ['4. Methodology', 'Methodology'], ['5. Analysis and findings', 'Analysis and findings'],
  ['6. Strategy for at-risk customers (Step 6)', 'Strategy for at-risk customers'], ['7. Ethics, AI use and limitations', 'Ethics, AI use and limitations'],
  ['Part B – Workflow and dashboard', null, true],
  ['8. Recovery plan across green, yellow and red', 'Recovery plan across green'], ['9. Health-score improvement model', 'Health-score improvement model'],
  ['10. Automated recovery workflow in HubSpot', 'Automated recovery workflow'], ['11. Interactive dashboard', 'Interactive dashboard'],
  ['References', 'References'], ['Prompt logbook', 'Prompt logbook'], ['Appendices (3.1–3.6)', 'Appendices'],
];
const toc = [
  new Paragraph({ spacing: { after: 240 }, children: [new TextRun({ text: 'Contents', bold: true, font: F, size: 32, color: '1F3864' })] }),
  ...tocItems.map(([t, key, part]) => new Paragraph({ spacing: { before: part ? 160 : 40, after: 40 }, indent: { left: part ? 0 : 360 },
    children: [new TextRun({ text: t, font: F, size: 24, bold: !!part }),
      ...(key ? [new TextRun({ text: '\t' + String(PAGES[key] || ''), font: F, size: 24 })] : [])], tabStops: [{ type: D.TabStopType.RIGHT, position: 9020, leader: 'dot' }] })),
  gap(300),
  new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: 'Submission folder LCSAI_XW013-25_Himanshu_Rai', bold: true, font: F, size: 22 })] }),
  ...['01_Research_Report_Himanshu_Rai (this report: Part A pages 1–5, Part B pages 6–8, then references, prompt logbook and appendix index)',
    '02_Video_Presentation_Himanshu_Rai (1–2 minute video, plus the slide deck with and without speaker notes)',
    '03_Appendices_Himanshu_Rai (datasets .xlsx, goal map, value table, onboarding index, dashboard insights, Step 6 table)', '04_Interactive_Dashboard_Himanshu_Rai (self-contained HTML; also live online)'].map(t => B(t)),
  new Paragraph({ spacing: { before: 120 }, children: runs('Format: Times New Roman 12, 1.5 line spacing, 1-inch margins, justified, APA 7th edition. Tables and captions use 9.5–10 pt for fit.', { size: 20, italics: true }) }),
];

// ---------------- PART A ----------------
const partA = [
  H1('1. Executive summary'),
  P('Freshworks grew Q3 2026 revenue 14% to $245.4 million, yet its net dollar retention held at **104%**, below 105% a year earlier (Freshworks Inc., 2026a). As the company moves upmarket, each renewal carries more ARR, so retention is now the lever that matters most. I built a 100-customer synthetic Freshworks book calibrated to that 104% NRR (GRR 87.4%, NPS 25) and followed the course\'s six-step customer success flow.'),
  P('Three findings drive the strategy. **First**, only mid-market customers expand (NRR 126%); SMB (98%) and enterprise (97%) shrink, and 15 enterprise accounts hold two-thirds of sample ARR. **Second**, onboarding predicts the renewal outcome: churned customers scored 39 on my onboarding effectiveness index against 75 for customers who expanded. **Third**, a balanced four-part health score flags **9 red and 34 yellow** of 92 active accounts and separates past churners with an AUC of 0.84. I wrote recovery plans for four at-risk accounts and one green advocate, automated the red and yellow response in HubSpot (43 accounts enrolled, 43 CSM tasks created) and published an interactive dashboard on which the weights and cut-offs can be changed live.'),
  gap(30), judge('My judgement – health score design:', 'Since all three weighting options give almost the same AUC (0.82 to 0.85), tweaking the weights doesn\'t really improve churn prediction, so 25% each keeps the score simple and easy to explain to CSMs. The 70/50 cutoffs also give a realistic workload—9 red accounts to jump on right away and 34 yellow ones to watch, instead of flagging half the book as an emergency.'), gap(60),

  H1('2. Company context and problem'),
  P('Freshworks sells AI-powered service software: Freshdesk and Freshdesk Omni for customer service, Freshservice for IT and employee service, and Freddy AI (AI Agent and Copilot) across both. Its stated strategy is upmarket: customers above $100,000 ARR rose 25% to 1,821, while customers above $5,000 ARR rose only 5% to 25,498, and these larger customers generate 93% of ARR (Freshworks Inc., 2026a, 2026b). Growth is therefore shifting from new logos to expansion inside the installed base, which is exactly what NRR measures.'),
  P('**Key metrics used.** **NRR** = (starting ARR + expansion − contraction − churn) ÷ starting ARR; **GRR** is the same without expansion, so it shows pure retention; **time to first value (TTFV)** = days from signup to go-live; **health score** = equally weighted value realisation, adoption, support health and relationship (0–100).'),
  P('**Problem statement.** How can Freshworks\' customer success team detect at-risk accounts earlier, and act on them consistently, so that NRR rises above 104% while the customer mix moves towards larger, slower-to-onboard accounts? The analysis uses a synthetic dataset (permitted by the course) with a snapshot date of 30 November 2026.'),

  H1('3. Literature review'),
  P('Customer success is defined as proactively ensuring that customers realise the outcomes they bought, rather than reacting to complaints; Zoltners, Sinha and Lorimer (2019) frame the CSM role around adoption, value delivery and renewal, and Kleinaltenkamp, Prohl-Schwenke and Elgeti (2023) place customer success management within B2B relationship management for subscription businesses. Madhwacharyula and Ramdas (2023) organise customer success at scale around customer tiers, onboarding methodology, leading versus lagging health indicators, Customer 360 dashboards and process automation; this report follows that sequence.'),
  P('On measurement, Bendle and Bagga (2016) warn that popular metrics such as NPS are often misunderstood when used alone, while Reichheld, Darnell and Burns (2021) link promoter behaviour to "earned growth". I therefore combine survey scores with behavioural data (seat activation, feature use, SLA breaches). On AI, Davenport and Mittal (2023) argue that value comes when AI is embedded in everyday workflows, and Saxena and Prashar (2023) show in telemedicine that satisfaction depends on both empathetic human care and robotic assistance. My design applies this balance: AI scores and routes accounts, and a human CSM owns every recovery conversation. **Gap addressed:** few published cases connect onboarding metrics, health zones and automated playbooks for one SaaS firm in a single, testable model.'),

  H1('4. Methodology'),
  ...img('fig/method.png', 6.1, 'Figure 1. Method flow. Blue: AI-assisted steps; green: my review and decision points; red: steps I completed without AI.'),
  P('**Data.** A Python simulator produced six linked tables for 100 customers (45 SMB, 40 mid-market, 15 enterprise): accounts, subscriptions (127), feature usage (1,149), support tickets (885), renewals and surveys (270). Prices and plans come from freshworks.com; a hidden customer-fit factor correlates adoption, friction, NPS and churn. A raw export with 47 defects was cleaned with 16 rules that I approved one by one (Prompt logbook, Entry 2). A formula-driven master workbook (3,509 formulas, 0 errors) reproduces NRR 104.0%, GRR 87.4% and NPS 25. **Tools:** Python, Excel, HubSpot Sales Hub Professional and GitHub Pages.'),

  H1('5. Analysis and findings'),
  ...img('fig/panel.png', 6.25, 'Figure 2. Key results: NRR, health zones, onboarding index and customer value (n = 100; 92 active).'),
  H2('5.1 Customer goals (Step 2)'),
  P('The AI drafted 36 goals; I kept 25, reworded 8, cut 3 and added 4, giving **37 goals** (32 shown in the data, 5 partly shown). SMB customers want fast setup and self-service deflection; mid-market customers want fast, reliable service as ticket volume grows; enterprises want legacy helpdesks consolidated and an engaged executive sponsor. I added a cross-segment goal the draft missed, **reliable integrations and product stability**, backed by 140 integration and 163 bug tickets (Appendix 3.2).'),
  H2('5.2 Customer value (Step 3, my own logic, no AI)'),
  P('I defined **expected value** as the upfront commitment (starting ARR 35%, plan features 25%, agents 20%, Copilot seats 20%), **experienced value** as what the customer actually gets (features used 25%, active users 25%, ticket CSAT 20%, days to go-live 15% and SLA breach rate 15%, both lower-is-better) and **relationship value** as loyalty and spend (NPS 30%, current ARR 30%, survey CSAT 20%, effort 20%). Churned customers scored only 31.9 on experienced and 15.2 on relationship value, against 56.6 and 61.1 for customers who expanded. Expected value rises sharply with size (SMB 4, enterprise 59); I kept this on purpose, because bigger commitments set a higher bar that Freshworks must deliver against (Appendix 3.3).'),
  H2('5.3 Onboarding effectiveness (Step 4)'),
  P('The onboarding effectiveness index averages four equally weighted parts: time to first value, 90-day feature adoption, 90-day support friction and early churn. The book averages **65.1** (SMB 63.0, mid-market 68.6, enterprise 62.3). Median time to go-live is 12, 24 and 37 days by segment, and four of 15 enterprises took more than 90 days. Early churn (within 180 days) hit 4 of 100 customers, all SMB or mid-market (Appendix 3.4).'),
  gap(30), judge('My judgement – equal onboarding weights:', 'Each metric captures a different piece of onboarding—how fast they go live, whether they actually use features, how much friction they hit, and early drop-off—so none of them should hide a problem in another. Equal weights keep it balanced, and the gap between churned (39) and expanded (75) accounts shows it already separates good onboarding from bad.'), gap(60),
  H2('5.4 Customer health score (Step 5)'),
  P('Four components are scored 0–100: **value realisation** (SLA attainment after day 90 and go-live speed), **adoption** (seat activation and feature breadth), **support health** (inverted ticket volume, escalations, breaches and reopens) and **relationship** (NPS, CSAT and renewal outcome). Of three weighting options (balanced, outcome-led, early-warning), all separate the eight churned customers almost equally in a leakage-free back-test (AUC 0.82–0.85), so I chose the balanced option with green ≥ 70 and red < 50: **49 green ($8.89M ARR), 34 yellow ($2.62M) and 9 red ($0.52M)**. Six of the nine red accounts are SMB, but the largest yellow account, FW-C100, alone carries $746k.'),
  ...insight('the weakest onboarding, the biggest revenue and the highest churn risk do not sit in the same accounts: SMB holds most red accounts, but enterprise yellow holds the revenue, so one playbook cannot fit all.'),
  gap(30), judge('My judgement – segment priority:', 'Mid-market should be the main growth focus because it has the strongest NRR at 126%… At the same time, Enterprise can\'t be ignored on retention since just 15 accounts hold two-thirds of the sample ARR at 97% NRR—saving even one or two renewals protects a lot of revenue, though we shouldn\'t over-generalise since this sample isn\'t proportional.'), gap(60),

  H1('6. Strategy for at-risk customers (Step 6, no AI)'),
  P('I selected one yellow and three red accounts covering all three segments. The diagnosis, playbook and interventions below are my own; the full table is in Appendix 3.6.'),
  table([['Customer', 1500], ['Diagnosis', 2600], ['Playbook and why', 1950], ['Key interventions', 2976]], [
    ['**FW-C100** Pinnacle EdTech\nEnterprise · Yellow 56\n$746k ARR', 'Renewed but contracted ($755k → $746k); 108-day go-live, 28% seats active, 34% SLA breach; legacy helpdesks not fully replaced; reporting too rigid.', '**Adoption** (secondary value): relationship intact (NPS 7); the risk is shelfware before next renewal.', 'Reporting workshop with a solutions engineer; seat audit and 30-day migration sprint for two departments; fix SLA breach drivers in routing and escalation.'],
    ['**FW-C091** Indigo Retail\nEnterprise · Red 45\n$323k ARR', 'Renewal due; NPS 5; 91-day go-live with 0% early feature use; small team finds product complex, so the Freddy AI savings they bought are not visible.', '**Adoption → value**: they are stuck, not hostile; simpler daily use unlocks the ROI they want.', 'Role-based workspace with only 2–3 Freddy AI workflows; two hands-on trainings, cheat sheet, weekly check-ins; fix top breach queues and share a cost-per-ticket snapshot.'],
    ['**FW-C051** Ember Industries\nMid-market · Red 36\n$80k ARR', 'Value realisation 3/100; 8% early feature use; 44% SLA breach; routing never set up; pushing back on renewal price.', '**Value**: their own complaint is price versus value; they need proof first.', 'Sponsor reset call and pause the price increase; two-week solutions specialist to configure routing; 30-day ROI one-pager for a flat or phased renewal.'],
    ['**FW-C017** Lumen Consulting\nSMB · Red 39\n$19k ARR', 'Fast go-live (8 days) and NPS 7, but 60% SLA breach, 31% seats active, inconsistent agent answers: no shared knowledge base.', '**Adoption, tech-touch**: high-touch is uneconomic at $19k.', 'Video guide on knowledge base and canned responses; SMB office hours to connect the knowledge base to Freddy AI Agent; automated SLA-alert template.'],
  ], { size: 18 }),

  H1('7. Ethics, AI use and limitations'),
  P('All customer records are synthetic, so no personal data was processed; company names are fictitious. AI was used for simulation, coding, calculation, the goal-map draft and report drafting, and every use is disclosed in the prompt logbook; Steps 3 and 6 and all weighting, cut-off and segment decisions are my own. **Limitations:** the stratified sample over-weights enterprise relative to Freshworks\' SMB-heavy base; the health score is rule-based and back-tested on only eight churners; the signup-based 90-day window penalises long enterprise rollouts; and the HubSpot trial ends after 14 days, so the workflow is preserved as screenshots and a run log in the repository.'),
  P('**Expected impact.** Yellow and red accounts together hold $3.14M, or 26% of the $12.03M book ARR. The four accounts in my plans alone hold $1.17M (9.7%), so saving them protects more revenue than all nine red accounts combined ($0.52M). That is why enterprise yellow gets named-CSM time first, while the digital pod handles small red accounts at low cost.'),
  H1('8. Conclusion'),
  P('Freshworks\' retention risk is concentrated, not evenly spread: it is set in the first 90 days of onboarding, and the revenue at risk sits in a few enterprise accounts. A balanced health score, zone-based automation in HubSpot and playbooks matched to each account\'s root cause let the CS team act earlier and more consistently. **Next steps:** re-validate the weights on real churn data, measure enterprise onboarding from go-live as well as signup, and track NRR monthly against the 104% baseline.'),
];

// ---------------- PART B ----------------
const I = JSON.parse(fs.readFileSync('improvement.json'));
const partB = [
  new Paragraph({ pageBreakBefore: true, alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [new TextRun({ text: 'Workflow and Dashboard (Pages 6–8)', bold: true, font: F, size: 32, color: '0B2B5C' })] }),
  H2('A. Recovery Plan across Green, Yellow and Red'),
  P('The plan below covers all three zones. Phase 1 (first 45–60 days) fixes the operational basics; Phase 2 (days 60–90) adds feature-adoption workshops and a QBR with updated ROI numbers, followed by a CSAT and NPS re-survey. Current NPS and CSAT come from the survey table.'),
  table([['Customer · zone', 1700], ['Playbook', 1100], ['NPS · CSAT now', 1150], ['Recovery or growth metric and target (my targets)', 3076], ['Owner · timeframe', 2000]], [
    ['**FW-C096** Granite Cloud\nEnterprise · **Green 93**', 'Advocacy and expansion', 'NPS 10 · CSAT 96', 'Published case study and reference/referral programme; cross-sell to other departments or products at the next QBR. Track reference-influenced pipeline/ARR, reference calls or referrals, NPS ≥ 9 sustained, multi-product expansion ARR.', 'Olivia T. · next QBR'],
    ['**FW-C100** Pinnacle EdTech\nEnterprise · **Yellow 56**', 'Adoption', 'NPS 7 · CSAT 53', 'Active seats 28% → ≥ 55%; SLA breach 34% → < 15%; health 56 → ≥ 70.', 'Olivia T. · 90 days'],
    ['**FW-C091** Indigo Retail\nEnterprise · **Red 45**', 'Adoption → value', 'NPS 5 · CSAT 55', 'SLA breach 33% → < 15%; seats 42% → ≥ 65%; NPS 5 → ≥ 7; health 45 → ≥ 65.', 'Rahul S. · 60 days, before renewal'],
    ['**FW-C051** Ember Industries\nMid-market · **Red 36**', 'Value', 'NPS 5 · CSAT 44', 'SLA breach 44% → < 20%; automated routing on ≥ 50% of tickets; value realisation 3 → ≥ 40.', 'Daniel K. · 45–60 days'],
    ['**FW-C017** Lumen Consulting\nSMB · **Red 39**', 'Adoption (digital)', 'NPS 7 · CSAT 50', 'SLA breach 60% → < 25%; seats 31% → ≥ 55%; ≥ 20% AI Agent deflection.', 'Digital CS pod · 45 days'],
  ], { size: 18, fills: ['E8F6EA', 'FFF6DC', 'FDE8E8', 'FDE8E8', 'FDE8E8'] }),

  H2('B. Automated Recovery Workflow (HubSpot)'),
  P('The 92 active customers were loaded into HubSpot with four custom properties (health score, health zone, onboarding index, segment), and the workflow **"Freshworks CS: Health-zone recovery workflow"** was built on my zone model and cut-offs. A company enrols when its zone is yellow or red. **Red:** a high-priority "recovery call within 48 hours" task for the CSM, an internal alert email to the CS lead, a seven-day wait, then a re-check; if health is still below 50, an escalation task for the CS manager and an executive-sponsor call. **Yellow:** a medium-priority adoption check-in due in five business days. On publishing, HubSpot enrolled **43 companies (34 yellow, 9 red)**, exactly matching the model: 43 runs, 34 complete, 9 waiting in the seven-day delay, 0 errors and 43 tasks created.'),
  ...img('fig/hs_combo.png', 5.3, 'Figure 3. Live HubSpot workflow (left) and its run history after publishing (right).'),

  H2('C. Health-Score Improvement Model'),
  P('To test whether my plans are enough, each customer was re-scored with my targets applied and every other input held at today\'s value (script 08_improvement_model.py).'),
  ...img('fig/improve.png', 5.0, 'Figure 4. Projected health if the recovery targets are met.'),
  table([['Customer', 1900], ['Value realisation', 1400], ['Adoption', 1250], ['Support health', 1400], ['Relationship', 1350], ['Health score', 1726]],
    I.map(r => [`${r.id} ${r.name.split(' ')[0]}`, ...r.now.map((v, k) => `${v.toFixed(1)} → ${r.after[k].toFixed(1)}`)]).map(r => { r[5] = '**' + r[5] + '**'; return r; }), { size: 18, keep: true }),
  P('The targets lift health by 7–16 points and take three of four accounts out of red, but none reaches green, because feature breadth, CSAT and NPS barely move in Phase 1; FW-C051 stays red at 47. I kept my targets and sequenced the rest into Phase 2.'),
  gap(30), judge('My judgement – why operations first:', 'Fixing SLA breaches and getting seats active has to come first because customers won\'t adopt extra features or raise their NPS/CSAT while daily support is broken and half the team isn\'t even logging in.'), gap(60),

  H2('D. CSAT and NPS'),
  ...img('fig/csatnps.png', 4.3, 'Figure 5. NPS and average CSAT of active customers by health zone.'),
  P('The zones line up with what customers say: NPS is +65 in green, 0 in yellow and −88 in red, and CSAT falls from 81 to 48. Current NPS and CSAT for each plan account are in the recovery table, and each plan ends with a CSAT/NPS re-survey in Phase 2.'),
  H2('E. Interactive Dashboard Snapshot'),
  P('The dashboard is live at ', { children: [...runs('The dashboard is published at '), link(DASH, DASH), ...runs('. It opens on my default (balanced weights, 70/50), and its sliders and presets let the reader change any weight or cut-off and watch zone counts, ARR at risk, back-test AUC and all seven views update live: zones by segment, health versus ARR, NRR by segment, onboarding index by outcome, ticket categories, customer value and a customer list with a component radar. Appendix 3.5 gives six visual insights from it.')] }),
  ...img('fig/dash_top.png', 4.2, 'Figure 6. Dashboard header, health-score model and live zone results.'),
  H2('F. Risk Map: Health vs Revenue'),
  P('The health-versus-ARR view shows where CSM time pays back most: most red accounts are small, but FW-C100 and FW-C091 combine warning-zone health with $1.07M of ARR, so they get named-CSM recovery, while small red accounts like FW-C017 go to the digital pod (chart: Appendix 3.5, insight 6).'),
];
// fix P with children override

// ---------------- REFERENCES ----------------
const refs = [
  'Bendle, N. T., & Bagga, C. K. (2016). The metrics that marketers muddle. ~MIT Sloan Management Review, 57~(3), 73–82.',
  'Davenport, T. H., & Mittal, N. (2023). ~All-in on AI: How smart companies win big with artificial intelligence~. Harvard Business Review Press.',
  'Freshworks Inc. (2026a, November 3). ~Freshworks reports record third quarter 2026 results~ [Press release, Form 8-K, Exhibit 99.1]. U.S. Securities and Exchange Commission. https://www.sec.gov/Archives/edgar/data/0001544522/000154452226000170/q326quarterlyearningsrelea.htm',
  'Freshworks Inc. (2026b). ~Quarterly report (Form 10-Q) for the period ended September 30, 2026~. U.S. Securities and Exchange Commission. https://www.sec.gov/Archives/edgar/data/0001544522/000154452226000172/frsh-20260930.htm',
  'Kleinaltenkamp, M., Prohl-Schwenke, K., & Elgeti, M. (Eds.). (2023). ~Customer success management~. Springer.',
  'Madhwacharyula, A., & Ramdas, S. (2023). ~Scaling customer success: Building a customer success center of excellence~. Apress. https://doi.org/10.1007/978-1-4842-9192-4',
  'Reichheld, F. F., Darnell, D., & Burns, M. (2021, November–December). Net Promoter 3.0. ~Harvard Business Review, 99~(6). https://hbr.org/2021/11/net-promoter-3-0',
  'Saxena, S., & Prashar, S. (2023). How satisfactory are empathetic care and robotic assistance in telemedicine services? ~The Service Industries Journal, 43~(11–12), 827–853. https://doi.org/10.1080/02642069.2023.2199990',
  'Zoltners, A. A., Sinha, P., & Lorimer, S. E. (2019, November 4). What is a customer success manager? ~Harvard Business Review~. https://hbr.org/2019/11/what-is-a-customer-success-manager',
];
const refSec = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'References', font: F })] }),
  ...refs.map(r => new Paragraph({ children: runs(r), alignment: AlignmentType.LEFT, indent: { left: 720, hanging: 720 }, spacing: { after: 100, line: 360 } })),
];

// ---------------- PROMPT LOGBOOK ----------------
const L = JSON.parse(fs.readFileSync('logbook.json'));
const logSec = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'Prompt logbook', font: F })] }),
  P('**Tool:** Claude (Anthropic). **How I worked:** I wrote the prompts, set every requirement, made every decision, designed the customer value logic (Step 3) and the recovery strategy (Step 6), and wrote all judgement statements. AI was used as an assistant for simulation, computation, coding and drafting. Each entry shows my prompt, my contribution, the AI\'s assistance and the checks applied. Quoted prompts are verbatim; ~Summary of my brief~ marks instructions I gave over several messages. The full logbook is in the repository (docs/WAI_Prompt_Logbook.md).'),
  cap('Table L1. Contribution by step'),
  table([['Step', 1900], ['My contribution', 4326], ['AI assistance', 2800]], [
    ['1 Data', 'Data brief, NRR anchor, verification rule; approved all 16 cleaning rules', 'Simulation code; defect list'],
    ['2 Goals', 'Independent review: cut, reworded and added goals; segment priority', 'First draft; consistency check'],
    ['3 Value', '**Entire value model** (fields, weights, method)', '**None** (arithmetic only)'],
    ['4–5 Onboarding, health', 'Weights, cut-offs, choice of option A after back-test', 'Metric calculation; options'],
    ['6 Strategy', '**All diagnoses, playbooks, targets, Phase 2, green plan**', '**None** (arithmetic only)'],
    ['Workflow, dashboard, report', 'Requirements, HubSpot set-up, format, judgements, final approval', 'Code, configuration, drafting'],
  ], { size: 18 }),
  gap(60),
  cap('Table L2. Prompt log'),
  table([['#', 360], ['Step', 1060], ['My prompt or instruction', 2020], ['My contribution and decision', 2280], ['AI assistance', 1420], ['Checks', 1886]], L, { size: 16 }),
];

// ---------------- APPENDIX INDEX ----------------
const appx = [
  new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'Appendices', font: F })] }),
  P('The appendices are supplied in the folder **03_Appendices_Himanshu_Rai** and in the repository. They do not count towards the eight-page limit.'),
  table([['No.', 700], ['Appendix', 2900], ['File(s)', 5426]], [
    ['3.1', 'Datasets (6 tables + master)', 'Freshworks_CS_Master_Dataset.xlsx (cleaned tables, master, calibration, cleaning log, data dictionary); Freshworks_CS_Raw_Data.xlsx; Step4_5_Onboarding_and_Health_Calculations.xlsx'],
    ['3.2', 'Customer goal map (Step 2)', '3.2_Customer_Goal_Map.docx'],
    ['3.3', 'Customer value table (Step 3)', '3.3_Customer_Value_Table.docx and .xlsx; my completed specification worksheet'],
    ['3.4', 'Onboarding effectiveness index (Step 4)', '3.4_Onboarding_Effectiveness_Index.docx'],
    ['3.5', 'Dashboard: six visual insights', '3.5_Dashboard_Visual_Insights.docx; live dashboard link'],
    ['3.6', 'Step 6 strategy table (full, no AI)', '3.6_Step6_Strategy_Table.docx; my completed answers workbook'],
  ], { size: 19 }),
];

// ---------------- DOC ----------------
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Himanshu Rai  |  XW013-25  |  Page ', font: F, size: 18, color: '444444' }), new TextRun({ children: [PageNumber.CURRENT], font: F, size: 18, color: '444444' })] })] });
const header = new D.Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'LCSAI | Customer Success Research Report', italics: true, font: F, size: 18, color: '1F4E9C' })] })] });
const pb = { style: BorderStyle.DOUBLE, size: 6, color: '2E8B57', space: 24 };
function frameRun() { const EMU = 914400; return new ImageRun({ type: 'png', data: fs.readFileSync('fig/frame.png'), transformation: { width: 6.94 * 96, height: 11.13 * 96 },
  altText: { title: 'page border', description: 'page border', name: 'frame' },
  floating: { horizontalPosition: { relative: D.HorizontalPositionRelativeFrom.PAGE, offset: Math.round(0.667 * EMU) }, verticalPosition: { relative: D.VerticalPositionRelativeFrom.PAGE, offset: Math.round(0.28 * EMU) },
    behindDocument: true, allowOverlap: true, wrap: { type: D.TextWrappingType.NONE } } }); }
const coverHeader = new D.Header({ children: [new Paragraph({ children: [frameRun()] })] });
const pageProps = (fmt, start) => ({ page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1200, left: 1440, right: 1440, header: 560, footer: 520 }, pageNumbers: { start, formatType: fmt } } });
const doc = new Document({
  creator: 'Himanshu Rai', title: 'LCSAI WAI – Freshworks customer success strategy',
  styles: {
    default: { document: { run: { font: F, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 28, bold: true, color: '0B2B5C' }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: F, size: 25, bold: true, color: '8B4513' }, paragraph: { spacing: { before: 120, after: 40 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: 'bul', levels: [{ level: 0, format: D.LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [
    { properties: pageProps(NumberFormat.LOWER_ROMAN, 1), headers: { default: coverHeader }, children: [...cover] },
    { properties: pageProps(NumberFormat.DECIMAL, 1), headers: { default: header }, footers: { default: footer }, children: [...partA, ...partB, ...refSec, ...logSec, ...appx] },
  ],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('01_Research_Report_Himanshu_Rai.docx', b); console.log('written'); });
