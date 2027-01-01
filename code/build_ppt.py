from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image
import copy, sys

M = '/home/claude/ref/media/'
FG = '/home/claude/report/fig/'
HS = '/home/claude/freshworks-customer-health/docs/hubspot/'
NAVY = RGBColor(0x1A, 0x2D, 0x68); INK = RGBColor(0x22, 0x22, 0x22); MUTED = RGBColor(0x5A, 0x5A, 0x5A)
RED = RGBColor(0xDC, 0x3C, 0x3D); GREEN = RGBColor(0x0A, 0xAC, 0x23); AMBER = RGBColor(0xC9, 0x8A, 0x00); WHITE = RGBColor(255, 255, 255)
CARD = RGBColor(0xEE, 0xF2, 0xFA); MINT = RGBColor(0xE3, 0xF4, 0xEA)
WHO = 'Himanshu Rai  |  XW013-25  |  LCSAI'

prs = Presentation(); prs.slide_width = Inches(20); prs.slide_height = Inches(11.25)
BL = prs.slide_layouts[6]

def tb(s, x, y, w, h, text, size=20, color=INK, bold=False, font='Calibri', align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = t.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor; tf.margin_left = tf.margin_right = Inches(0.05)
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align; p.space_after = Pt(6)
        parts = ln.split('**')
        for k, part in enumerate(parts):
            if not part: continue
            r = p.add_run(); r.text = part; r.font.size = Pt(size); r.font.name = font
            r.font.bold = bold or (k % 2 == 1); r.font.color.rgb = color
    return t

def box(s, x, y, w, h, fill=CARD, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    b.fill.solid(); b.fill.fore_color.rgb = fill
    if line: b.line.color.rgb = line; b.line.width = Pt(1.25)
    else: b.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: b.adjustments[0] = 0.06
    b.shadow.inherit = False
    return b

def pic(s, path, x, y, w=None, h=None):
    im = Image.open(path); ar = im.height / im.width
    if w and h:  # fit inside
        if w * ar > h: w = h / ar
        else: h = w * ar
    elif w: h = w * ar
    else: w = h / ar
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))

n = [0]
def content(title):
    n[0] += 1
    s = prs.slides.add_slide(BL)
    s.shapes.add_picture(M + 'image4.png', 0, 0, prs.slide_width, prs.slide_height)
    tb(s, 1.68, 1.55, 16.5, 0.9, title.upper(), 46, NAVY, True, 'Montserrat')
    tb(s, 11.59, 10.8, 7.45, 0.35, WHO, 17, RGBColor(0x13, 0x21, 0x4D), True, 'Montserrat', PP_ALIGN.RIGHT)
    tb(s, 19.22, 10.68, 0.7, 0.5, f'{n[0]+1:02d}', 24, WHITE, True, 'Montserrat', PP_ALIGN.CENTER)
    return s

WITH = sys.argv[1] == 'notes'
def note(s, text):
    if WITH: s.notes_slide.notes_text_frame.text = text

def insight(s, text, y=9.0, x=1.68, w=16.9, h=0.95):
    box(s, x, y, w, h, MINT); tb(s, x + 0.3, y + 0.08, w - 0.6, h - 0.1, text, 19, NAVY, anchor=MSO_ANCHOR.MIDDLE)

def kpi(s, x, y, w, h, val, lab, sub='', col=NAVY):
    box(s, x, y, w, h, CARD)
    tb(s, x + 0.3, y + 0.15, w - 0.5, 1.1, val, 50, col, True, 'Montserrat')
    tb(s, x + 0.3, y + 1.25, w - 0.5, 0.6, lab, 19, INK, True)
    if sub: tb(s, x + 0.3, y + 1.8, w - 0.5, 0.5, sub, 15, MUTED)

NOTES = {}
# ---------- 1 COVER ----------
s = prs.slides.add_slide(BL)
s.shapes.add_picture(M + 'image1.png', 0, 0, prs.slide_width, prs.slide_height)
s.shapes.add_picture(M + 'image2.png', Inches(0.94), Inches(1.2), Inches(3.02))
tb(s, 0.93, 3.2, 7.6, 2.0, 'PROTECTING NRR AT FRESHWORKS', 38, WHITE, True, 'Montserrat')
tb(s, 0.93, 5.25, 7.6, 0.9, 'LCSAI · WAI Individual Assignment', 26, WHITE, False, 'Montserrat')
box(s, 0.95, 6.3, 4.8, 0.06, WHITE, shape=MSO_SHAPE.RECTANGLE)
box(s, 0, 7.22, 8.83, 2.25, WHITE, shape=MSO_SHAPE.RECTANGLE)
tb(s, 1.02, 7.45, 6.5, 0.9, 'Himanshu Rai', 42, NAVY, True, 'Montserrat')
tb(s, 1.02, 8.3, 6.5, 0.8, 'Roll No. XW013-25', 30, NAVY, False, 'Montserrat')
a = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(7.7), Inches(7.98), Inches(0.75), Inches(0.75)); a.rotation = 90
a.fill.solid(); a.fill.fore_color.rgb = NAVY; a.line.fill.background()
note(s, "Hi, I'm Himanshu Rai, XW013-25. My WAI assignment asks how customer success can protect and grow Freshworks' net revenue retention.")

# ---------- 2 CONTEXT ----------
s = content('Company context & data')
tb(s, 1.68, 2.75, 7.6, 4.4, ['**Freshworks Inc.** (Nasdaq: FRSH)', 'AI-powered service software: Freshdesk, Freshdesk Omni, Freshservice, Freddy AI.',
   '**Q3 2026:** revenue $245.4M (+14%), net dollar retention **104%** (105% a year earlier).',
   '**Upmarket:** 1,821 customers > $100k ARR (+25%) vs 25,498 > $5k ARR (+5%).',
   '**Problem:** catch at-risk accounts earlier so NRR rises above 104% as the mix shifts to larger accounts.'], 21, NAVY)
box(s, 1.68, 7.45, 7.6, 2.2, MINT)
tb(s, 1.95, 7.55, 7.1, 2.0, ['**Synthetic book, calibrated to reality:** 100 customers (45 SMB / 40 mid-market / 15 enterprise), list prices from freshworks.com, NRR 104.0%, GRR 87.4%, NPS 25. 47 defects cleaned with 16 rules I approved.'], 19, NAVY)
tb(s, 9.6, 2.75, 9.0, 0.6, 'Coverage of the six required data areas', 23, NAVY, True)
rows = [('Account', '100 accounts, goals, CSM'), ('Subscription', '127 subscriptions, ARR at start/now'), ('Feature usage', '1,149 rows, seats and features'),
        ('Support tickets', '885 tickets, SLA, CSAT'), ('Churn / renewal', '100 outcomes, 8 churned'), ('NPS / CSAT', '270 survey responses')]
for i, (a1, b1) in enumerate(rows):
    y = 3.5 + i * 1.03; box(s, 9.6, y, 9.0, 0.88, WHITE, RGBColor(0xD9, 0xDE, 0xE8))
    d = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.85), Inches(y + 0.24), Inches(0.4), Inches(0.4)); d.fill.solid(); d.fill.fore_color.rgb = GREEN; d.line.fill.background()
    tb(s, 10.45, y + 0.14, 3.6, 0.6, a1, 21, INK, True); tb(s, 13.9, y + 0.16, 4.6, 0.6, b1, 18, MUTED)
tb(s, 1.68, 10.0, 15.5, 0.45, 'Source: Freshworks Inc. (2026), Q3 2026 earnings release and Form 10-Q. Synthetic data permitted by the course.', 14, MUTED)
note(s, "Freshworks grew revenue 14% last quarter, but net revenue retention stayed at 104%. As it moves upmarket, every renewal carries more revenue. I built a 100-customer synthetic book calibrated to that 104%.")

# ---------- 3 CHALLENGE ----------
s = content('The customer success challenge')
kpi(s, 1.68, 2.75, 5.3, 2.15, '104%', 'Net revenue retention', 'Matches Freshworks Q3 2026')
kpi(s, 1.68, 5.15, 5.3, 2.15, '87.4%', 'Gross revenue retention', 'Revenue kept before expansion', RED)
kpi(s, 1.68, 7.55, 5.3, 2.15, '14.3%', 'Logo churn at first renewal', '8 of 100 customers churned', RED)
pic(s, FG + 'nrr.png', 7.6, 2.65, 11.0, 6.2)
insight(s, '**Only mid-market expands (126%).** SMB (98%) and enterprise (97%) shrink, and 15 enterprise accounts hold two-thirds of sample ARR: protect enterprise, grow mid-market.', 8.95, 7.4, 11.2, 1.25)
note(s, "Only mid-market expands, at 126 percent. SMB and enterprise shrink, and fifteen enterprise accounts hold two-thirds of the revenue. So the plan is: grow mid-market, protect enterprise.")

# ---------- 4 GOALS & VALUE ----------
s = content('Customer goals & value')
tb(s, 1.68, 2.75, 7.4, 0.6, 'Goal map (Step 2): 37 goals', 23, NAVY, True)
tb(s, 1.68, 3.45, 7.4, 5.3, ['**SMB:** fast setup, self-service and AI deflection.', '**Mid-market:** fast, reliable service as ticket volume grows.',
   '**Enterprise:** consolidate legacy helpdesks; engaged executive sponsor.', '**All segments (my addition):** reliable integrations and product stability — 140 integration + 163 bug tickets.',
   'AI draft 36 → I kept 25, reworded 8, cut 3, added 4.'], 20, INK)
pic(s, FG + 'value.png', 9.4, 2.65, 9.3, 5.6)
insight(s, '**Customer value (Step 3, my own logic, no AI):** churned customers scored 32 on experienced and 15 on relationship value vs 57 and 61 for customers who expanded. Bigger commitments set a higher bar.', 8.75, 1.68, 16.9, 1.2)
note(s, "From the goal map, I added a goal the AI draft missed: reliable integrations. In my value model, churned customers experienced far less value than customers who expanded.")

# ---------- 5 ONBOARDING ----------
s = content('Onboarding effectiveness')
kpi(s, 1.68, 2.75, 5.3, 2.15, '65.1', 'Onboarding index (book)', 'SMB 63 · Mid 69 · Ent 62')
kpi(s, 1.68, 5.15, 5.3, 2.15, '12/24/37', 'Median days to go-live', 'SMB / mid-market / enterprise')
kpi(s, 1.68, 7.55, 5.3, 2.15, '4 of 15', 'Enterprises live after day 90', 'Long rollouts = early risk', RED)
pic(s, FG + 'oei.png', 7.6, 2.65, 11.0, 6.2)
insight(s, '**Onboarding predicts renewal:** churned 39 vs expanded 75. Equal weights on speed, adoption, friction and early churn so no part hides a problem in another.', 8.95, 7.4, 11.2, 1.25)
note(s, "Onboarding predicts renewal: churned customers scored 39 on my onboarding index, customers who expanded scored 75.")

# ---------- 6 HEALTH ----------
s = content('Health assessment')
tb(s, 1.68, 2.75, 7.4, 0.6, 'Health score (0–100) = four equal parts', 23, NAVY, True)
comp = [('25%', 'Value realisation', 'SLA attainment after day 90, go-live speed'), ('25%', 'Adoption', 'seat activation, feature breadth'),
        ('25%', 'Support health', 'inverted volume, escalations, breaches'), ('25%', 'Relationship', 'NPS, CSAT, renewal outcome')]
for i, (w_, a1, b1) in enumerate(comp):
    y = 3.5 + i * 1.18; box(s, 1.68, y, 7.4, 1.02, WHITE, RGBColor(0xD9, 0xDE, 0xE8))
    tb(s, 1.9, y + 0.17, 1.4, 0.7, w_, 30, AMBER, True, 'Montserrat'); tb(s, 3.4, y + 0.08, 5.5, 0.5, a1, 21, INK, True); tb(s, 3.4, y + 0.52, 5.5, 0.45, b1, 16, MUTED)
pic(s, FG + 'zones.png', 9.4, 2.65, 9.3, 5.4)
insight(s, '**49 green · 34 yellow · 9 red** of 92 active accounts; back-test AUC 0.84. My choice: all options give AUC 0.82–0.85, so equal weights stay simple for CSMs, and 70/50 gives a workload a team can act on.', 8.45, 1.68, 16.9, 1.3)
note(s, "My health score uses four equal parts. All weighting options predicted churn almost equally, so I kept the simplest. It flags 9 red and 34 yellow accounts, with a back-test AUC of 0.84.")

# ---------- 7 RISK MAP ----------
s = content('Risk map: health vs revenue')
pic(s, FG + 'scatter.png', 1.68, 2.6, 10.4, 6.3)
box(s, 12.5, 2.75, 6.1, 6.1, CARD)
tb(s, 12.8, 2.95, 5.6, 5.8, ['**Where CSM time pays back**', '9 red accounts hold $0.52M ARR; 34 yellow hold $2.62M.',
   '**FW-C100** ($746k, yellow 56) and **FW-C091** ($323k, red 45) → named-CSM recovery.',
   '**FW-C017** ($19k, red 39) → digital pod, tech-touch.', '**FW-C096** ($733k, green 93) → advocacy and expansion.'], 20, NAVY)
insight(s, '**Most red accounts are small, but the biggest risk sits in enterprise yellow.** Coverage model follows ARR: named CSM above ~$75k, digital pod below.', 9.15, 1.68, 16.9, 1.0)
note(s, "Most red accounts are small, but the biggest revenue risk sits in enterprise. That decides who gets a named CSM and who gets the digital pod.")

# ---------- 8 STRATEGY ----------
s = content('Strategy for at-risk customers')
cards = [('FW-C100 Pinnacle EdTech', 'YELLOW · 56', AMBER, 'Enterprise · $746k', 'Renewed but contracted; 28% seats active; 34% SLA breach; reporting too rigid.', 'Adoption', 'Reporting workshop; seat audit + 30-day migration sprint; fix SLA routing.', 'Seats ≥55%, breach <15%, health ≥70 in 90 days'),
         ('FW-C091 Indigo Retail', 'RED · 45', RED, 'Enterprise · $323k', 'Renewal due; NPS 5; 91-day go-live; small team finds product complex.', 'Adoption → value', 'Simpler role-based workspace with 2–3 Freddy AI workflows; trainings + weekly check-ins.', 'Breach <15%, seats ≥65%, NPS ≥7 in 60 days'),
         ('FW-C051 Ember Industries', 'RED · 36', RED, 'Mid-market · $80k', 'Value realisation 3/100; 44% SLA breach; routing never set up; price pushback.', 'Value', 'Sponsor reset, pause price rise; 2-week routing set-up; 30-day ROI one-pager.', 'Breach <20%, routing ≥50%, value ≥40 in 45–60 days'),
         ('FW-C017 Lumen Consulting', 'RED · 39', RED, 'SMB · $19k', '60% SLA breach; 31% seats; answers vary by agent.', 'Adoption (digital)', 'Knowledge-base guide; office hours to connect Freddy AI Agent; SLA-alert template.', 'Breach <25%, seats ≥55%, ≥20% deflection in 45 days')]
for i, (nm, z, col, seg, ev, pb, act, met) in enumerate(cards):
    x = 1.68 + i * 4.3; box(s, x, 2.7, 4.1, 6.9, CARD)
    tb(s, x + 0.2, 2.85, 3.8, 0.9, nm, 19, NAVY, True)
    b = box(s, x + 0.2, 3.7, 1.9, 0.42, col, shape=MSO_SHAPE.RECTANGLE); tb(s, x + 0.2, 3.7, 1.9, 0.42, z, 14, WHITE, True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.2, 4.2, 3.8, 0.4, seg, 15, MUTED)
    tb(s, x + 0.2, 4.65, 3.75, 4.9, ['**Diagnosis:** ' + ev, '**Playbook:** ' + pb, '**Actions:** ' + act, '**Metric:** ' + met], 17, INK)
tb(s, 1.68, 9.75, 16.9, 0.5, 'Written by me without AI (Step 6). Full table in Appendix 3.6.', 15, MUTED)
note(s, "These four recovery plans are my own. Each picks a playbook to fit the cause: adoption for Pinnacle and Lumen, value for Ember, whose complaint is price versus value.")

# ---------- 9 WORKFLOW ----------
s = content('Automated workflow in HubSpot')
pic(s, FG + 'hs_canvas.png', 1.68, 2.6, w=7.3, h=7.2)
pic(s, HS + '3_run_history.jpg', 9.3, 2.6, w=9.3, h=4.9)
box(s, 9.3, 7.75, 9.3, 2.05, MINT)
tb(s, 9.55, 7.85, 8.8, 1.9, ['**Trigger:** health zone is yellow or red.', '**Red:** CSM recovery call in 48h → alert to CS lead → wait 7 days → escalate if still <50.', '**Yellow:** adoption check-in in 5 business days.   **Result:** 43 enrolled (34 + 9), 43 tasks, 0 errors.'], 17, NAVY)
note(s, "I automated the response in HubSpot. Red accounts get a call within 48 hours, an alert, and an escalation if still red after a week. Yellow accounts get an adoption check-in. It enrolled exactly 43 accounts.")

# ---------- 10 RECOVERY + IMPROVEMENT ----------
s = content('Recovery plan & improvement model')
pic(s, FG + 'improve.png', 1.68, 2.6, w=11.0, h=5.8)
box(s, 13.0, 2.75, 5.6, 5.6, CARD)
tb(s, 13.25, 2.9, 5.1, 5.4, ['**If my targets are met:**', 'C100 56 → 62', 'C091 45 → 55', 'C051 36 → 47', 'C017 39 → 56',
   '**Three leave red; none reaches green yet.**', 'Phase 2 (days 60–90): feature workshops, QBR with ROI, CSAT/NPS re-survey.'], 19, NAVY)
insight(s, '**Green: FW-C096 Granite Cloud (93, NPS 10)** → case study, reference/referral programme, cross-sell at next QBR. Track reference-influenced pipeline, referrals, NPS ≥ 9.', 8.7, 1.68, 16.9, 1.25)
note(s, "The improvement model tested my plans: three accounts leave red but none reach green, so I fix SLA and seat activation first, then feature adoption. Our green account, Granite Cloud, becomes a reference customer.")

# ---------- 11 DASHBOARD ----------
s = content('Interactive dashboard')
pic(s, FG + 'dash_top.png', 1.68, 2.6, w=10.8, h=7.2)
box(s, 12.8, 2.75, 5.8, 7.0, CARD)
tb(s, 13.05, 2.9, 5.3, 6.8, ['**Live on GitHub Pages**', 'codeopsdynamics.github.io/ freshworks-customer-health', 'Move any weight or cut-off: zones, ARR at risk, AUC and seven views update live.',
   'Presets A/B/C; customer list with radar drill-down.', '**AI use:** simulation, calculations, drafting — all logged. Steps 3 and 6 and every decision are mine.'], 18, NAVY)
note(s, "Everything is on a live dashboard, where you can change any weight and see the effect. All AI use is logged; the value logic, the strategy and every decision are mine. Thank you.")

# ---------- 12 THANK YOU ----------
s = prs.slides.add_slide(BL)
s.shapes.add_picture(M + 'image7.jpg', 0, 0, prs.slide_width, prs.slide_height)
ov = box(s, 0, 0, 20, 11.25, NAVY, shape=MSO_SHAPE.RECTANGLE)
from pptx.oxml.ns import qn
sf = ov.fill._xPr.find(qn('a:solidFill')); clr = sf[0]; a_ = clr.makeelement(qn('a:alpha'), {'val': '55000'}); clr.append(a_)
s.shapes.add_picture(M + 'image8.png', Inches(8.4), Inches(2.6), Inches(3.2))
tb(s, 2, 5.6, 16, 1.6, 'THANK YOU', 80, WHITE, True, 'Montserrat', PP_ALIGN.CENTER)
tb(s, 2, 7.2, 16, 0.6, 'Himanshu Rai  |  XW013-25', 26, WHITE, True, 'Montserrat', PP_ALIGN.CENTER)

prs.save('/home/claude/ref/with_notes.pptx' if WITH else '/home/claude/ref/no_notes.pptx')
print('ok')
