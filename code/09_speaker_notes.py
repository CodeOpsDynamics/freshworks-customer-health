N = [
"Good morning. I'm Himanshu Rai, roll number XW013-25. My Working with AI assignment asks one question: how can customer success protect and grow Freshworks' net revenue retention?",
"Freshworks sells AI-powered service software. Last quarter revenue grew fourteen percent, but net revenue retention held at one hundred and four percent. As it moves upmarket, every renewal carries more revenue. I built a hundred-customer synthetic book calibrated to that number, covering all six required data areas.",
"Here is the challenge. Gross retention is eighty-seven percent and fourteen percent of customers churn at their first renewal. Only mid-market customers expand, at one hundred and twenty-six percent. SMB and enterprise both shrink, and just fifteen enterprise accounts hold two-thirds of the revenue. So my priority is simple: grow mid-market, protect enterprise.",
"From thirty-six AI-drafted goals, I finalised thirty-seven, adding one the draft missed: reliable integrations. I designed the customer value logic myself, without AI. Churned customers experienced far less value than those who expanded: thirty-two versus fifty-seven.",
"Onboarding is where risk starts. My onboarding index weighs speed to go-live, early adoption, early friction and early churn equally. Churned customers scored thirty-nine; customers who expanded scored seventy-five. And four of fifteen enterprises took more than ninety days to go live.",
"The health score has four equal parts: value realisation, adoption, support health and relationship. I tested three weighting options and all predicted churn almost equally, so I kept the simplest one, which is easiest for CSMs to explain. It flags nine red and thirty-four yellow accounts, with a back-test accuracy, or AUC, of zero point eight four.",
"Plotting health against revenue shows where CSM time pays back. Most red accounts are small, but the biggest revenue risk sits in enterprise yellow. So the coverage model follows revenue: named CSMs for large accounts, a digital pod for small ones.",
"These four recovery plans are my own. Pinnacle EdTech gets an adoption push. Indigo Retail is stuck, not hostile, so we simplify its workspace. Ember Industries questions price versus value, so we pause the price rise and prove ROI first. Lumen Consulting is small, so it gets a digital playbook.",
"I automated the response in HubSpot. A red account triggers a CSM call within forty-eight hours and an alert, then escalates if still red after a week. Yellow accounts get an adoption check-in. It enrolled exactly forty-three accounts with zero errors.",
"I then tested my own plans. If every target is met, three accounts leave red but none reaches green. So phase one fixes SLA breaches and seat activation, and phase two adds feature workshops and an ROI review. Our green account, Granite Cloud, becomes a reference customer.",
"Everything is on a live interactive dashboard. You can change any weight or cut-off and see zones, revenue at risk and accuracy update instantly. AI helped with simulation, calculations and drafting, and every use is in my prompt logbook. The value logic, the recovery strategy and every decision are mine.",
"To sum up: catch risk in the first ninety days, protect enterprise renewals, and let automation route every account to the right action. Thank you.",
]
import sys
from pptx import Presentation
p=Presentation(sys.argv[1])
assert len(p.slides)==len(N)
for s,t in zip(p.slides,N): s.notes_slide.notes_text_frame.text=t
p.save(sys.argv[1])
w=sum(len(t.split()) for t in N); print('words',w,'minutes at 140wpm',round(w/140,1),'at 150',round(w/150,1))
