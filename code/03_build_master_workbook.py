import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.comments import Comment
P='work/'
C=pd.read_pickle(P+'clean.pkl'); LOG=pd.read_pickle(P+'log.pkl')
wb=Workbook(); F='Arial'
H=PatternFill('solid',fgColor='1F3864'); HF=Font(name=F,bold=True,color='FFFFFF',size=10); BF=Font(name=F,size=10)
BLUE=Font(name=F,size=10,color='0000FF'); GREEN=Font(name=F,size=10,color='008000')
FLAG=PatternFill('solid',fgColor='FFF2CC')
thin=Side(style='thin',color='D9D9D9')
def hdr(ws,cols,row=1):
    for j,c in enumerate(cols,1):
        x=ws.cell(row,j,c); x.font=HF; x.fill=H; x.alignment=Alignment(wrap_text=True,vertical='center')
    ws.row_dimensions[row].height=32
def fmt_col(ws,j,name,n,start=2):
    f=None
    if any(k in name for k in ['date','_start','_end']) : f='yyyy-mm-dd'
    elif name.endswith('_usd') or 'price' in name: f='$#,##0'
    elif name=='discount_pct': f='0%'
    elif name.endswith('_hrs'): f='0.0'
    if f:
        for i in range(start,start+n): ws.cell(i,j).number_format=f
COLS={}
def write_df(name,df,extra=None):
    ws=wb.create_sheet(name); cols=list(df.columns)+([e[0] for e in extra] if extra else [])
    hdr(ws,cols); COLS[name]={c:CL(j+1) for j,c in enumerate(cols)}
    for i,row in enumerate(df.itertuples(index=False),2):
        for j,val in enumerate(row,1):
            if pd.isna(val) if not isinstance(val,(list,str)) else False: val=None
            elif hasattr(val,'to_pydatetime'): val=val.to_pydatetime()
            c=ws.cell(i,j,val); c.font=BF
            if cols[j-1] in ('industry_inferred','resolution_corrected') and val=='Yes': c.fill=FLAG
        if extra:
            for k,(en,ef) in enumerate(extra):
                c=ws.cell(i,len(df.columns)+k+1,ef(i)); c.font=BF
    for j,c in enumerate(cols,1):
        fmt_col(ws,j,c,len(df))
        ws.column_dimensions[CL(j)].width=min(42,max(12,len(c)+2, int(df[c].astype(str).str.len().quantile(.9))+2 if c in df else 14))
    ws.freeze_panes='B2'; ws.auto_filter.ref=f"A1:{CL(len(cols))}{len(df)+1}"
    return ws
wb.remove(wb.active)
readme=wb.create_sheet('README')
for n in ['Accounts','Subscriptions','Feature_Usage','Support_Tickets']: write_df(n,C[n])
r=C['Churn_Renewal']; rc={c:CL(j+1) for j,c in enumerate(r.columns)}
ws=write_df('Churn_Renewal',r,extra=[('net_arr_change_usd',lambda i:f"={rc['arr_current_usd']}{i}-{rc['arr_at_start_usd']}{i}"),('retained_arr_capped_usd',lambda i:f"=IF({rc['renewal_status']}{i}=\"Renewal upcoming\",\"\",MIN({rc['arr_current_usd']}{i},{rc['arr_at_start_usd']}{i}))")])
for j in (len(r.columns)+1,len(r.columns)+2):
    for i in range(2,len(r)+2): ws.cell(i,j).number_format='$#,##0;($#,##0);-'
write_df('NPS_CSAT',C['NPS_CSAT'])
A=COLS['Accounts'];S=COLS['Subscriptions'];U=COLS['Feature_Usage'];T=COLS['Support_Tickets'];R=COLS['Churn_Renewal'];V=COLS['NPS_CSAT']
def col(sh,c): return f"{sh}!${COLS[sh][c]}:${COLS[sh][c]}"
def look(sh,c,key='customer_id'): return lambda i:f"=INDEX({col(sh,c)},MATCH($A{i},{col(sh,key)},0))"
M=[('customer_id',None,None),
('company_name',look('Accounts','company_name'),None),('segment',look('Accounts','segment'),None),('industry',look('Accounts','industry'),None),('region',look('Accounts','region'),None),
('acquisition_channel',look('Accounts','acquisition_channel'),None),('engagement_model',look('Accounts','engagement_model'),None),('executive_sponsor',look('Accounts','executive_sponsor'),None),
('signup_date',look('Accounts','signup_date'),'yyyy-mm-dd'),('go_live_date',look('Accounts','go_live_date'),'yyyy-mm-dd'),
('days_signup_to_go_live',lambda i:f"=J{i}-I{i}",'0'),
('products_subscribed',lambda i:f"=COUNTIFS({col('Subscriptions','customer_id')},$A{i})",'0'),
('agents_licensed',lambda i:f"=SUMIFS({col('Subscriptions','agents_licensed')},{col('Subscriptions','customer_id')},$A{i})",'#,##0'),
('copilot_seats',lambda i:f"=SUMIFS({col('Subscriptions','copilot_seats')},{col('Subscriptions','customer_id')},$A{i})",'#,##0'),
('arr_at_start_usd',look('Churn_Renewal','arr_at_start_usd'),'$#,##0'),('arr_current_usd',look('Churn_Renewal','arr_current_usd'),'$#,##0'),
('renewal_status',look('Churn_Renewal','renewal_status'),None),('churn_date',lambda i:f"=IF(INDEX({col('Churn_Renewal','churn_date')},MATCH($A{i},{col('Churn_Renewal','customer_id')},0))=0,\"\",INDEX({col('Churn_Renewal','churn_date')},MATCH($A{i},{col('Churn_Renewal','customer_id')},0)))",'yyyy-mm-dd'),
('features_available',lambda i:f"=COUNTIFS({col('Feature_Usage','customer_id')},$A{i})",'0'),
('features_used_first_90d',lambda i:f"=COUNTIFS({col('Feature_Usage','customer_id')},$A{i},{col('Feature_Usage','first_used_date')},\"<=\"&($I{i}+90))",'0'),
('features_used_to_date',lambda i:f"=COUNTIFS({col('Feature_Usage','customer_id')},$A{i},{col('Feature_Usage','first_used_date')},\"<>\")",'0'),
('active_users_last_30d',lambda i:f"=SUMIFS({col('Feature_Usage','active_users_last_30d')},{col('Feature_Usage','customer_id')},$A{i},{col('Feature_Usage','feature')},\"Ticketing & shared inbox\")+SUMIFS({col('Feature_Usage','active_users_last_30d')},{col('Feature_Usage','customer_id')},$A{i},{col('Feature_Usage','feature')},\"Incident management\")",'#,##0'),
('tickets_total',lambda i:f"=COUNTIFS({col('Support_Tickets','customer_id')},$A{i})",'0'),
('tickets_first_90d',lambda i:f"=COUNTIFS({col('Support_Tickets','customer_id')},$A{i},{col('Support_Tickets','created_date')},\"<=\"&($I{i}+90))",'0'),
('high_urgent_tickets_first_90d',lambda i:f"=COUNTIFS({col('Support_Tickets','customer_id')},$A{i},{col('Support_Tickets','created_date')},\"<=\"&($I{i}+90),{col('Support_Tickets','priority')},\"High\")+COUNTIFS({col('Support_Tickets','customer_id')},$A{i},{col('Support_Tickets','created_date')},\"<=\"&($I{i}+90),{col('Support_Tickets','priority')},\"Urgent\")",'0'),
('escalations_total',lambda i:f"=COUNTIFS({col('Support_Tickets','customer_id')},$A{i},{col('Support_Tickets','escalated')},\"Yes\")",'0'),
('sla_breach_rate',lambda i:f"=IF(W{i}=0,\"\",COUNTIFS({col('Support_Tickets','customer_id')},$A{i},{col('Support_Tickets','sla_breached')},\"Yes\")/W{i})",'0%'),
('avg_resolution_hrs',lambda i:f"=IFERROR(AVERAGEIFS({col('Support_Tickets','resolution_hrs')},{col('Support_Tickets','customer_id')},$A{i}),\"\")",'0.0'),
('avg_ticket_csat_1to5',lambda i:f"=IFERROR(AVERAGEIFS({col('Support_Tickets','ticket_csat_1to5')},{col('Support_Tickets','customer_id')},$A{i}),\"\")",'0.0'),
('nps_responses',lambda i:f"=COUNTIFS({col('NPS_CSAT','customer_id')},$A{i},{col('NPS_CSAT','nps_0to10')},\">=0\")",'0'),
('avg_nps_score_0to10',lambda i:f"=IFERROR(AVERAGEIFS({col('NPS_CSAT','nps_0to10')},{col('NPS_CSAT','customer_id')},$A{i}),\"\")",'0.0'),
('latest_nps_score_0to10',lambda i:f"=IF(AD{i}=0,\"\",SUMIFS({col('NPS_CSAT','nps_0to10')},{col('NPS_CSAT','customer_id')},$A{i},{col('NPS_CSAT','survey_date')},_xlfn.MAXIFS({col('NPS_CSAT','survey_date')},{col('NPS_CSAT','customer_id')},$A{i},{col('NPS_CSAT','nps_0to10')},\">=0\")))",'0'),
('avg_survey_csat_1to5',lambda i:f"=IFERROR(AVERAGEIFS({col('NPS_CSAT','csat_1to5')},{col('NPS_CSAT','customer_id')},$A{i}),\"\")",'0.0'),
('avg_customer_effort_1to7',lambda i:f"=IFERROR(AVERAGEIFS({col('NPS_CSAT','customer_effort_1to7')},{col('NPS_CSAT','customer_id')},$A{i}),\"\")",'0.0'),
]
ws=wb.create_sheet('Master',1); hdr(ws,[m[0] for m in M])
ids=list(C['Accounts'].customer_id)
for i,cid in enumerate(ids,2):
    ws.cell(i,1,cid).font=BF
    for j,(n,f,nf) in enumerate(M[1:],2):
        c=ws.cell(i,j,f(i)); c.font=GREEN if j<=18 and n not in('days_signup_to_go_live',) else BF
        if nf: c.number_format=nf
for j,(n,_,_) in enumerate(M,1): ws.column_dimensions[CL(j)].width=max(12,min(30,len(n)+2))
ws.column_dimensions['B'].width=34; ws.freeze_panes='C2'; ws.auto_filter.ref=f"A1:{CL(len(M))}{len(ids)+1}"
names=[m[0] for m in M]; assert names[8]=='signup_date' and names[9]=='go_live_date' and names[22]=='tickets_total' and names[29]=='nps_responses', names
cs=wb.create_sheet('Calibration')
cs['A1']='Calibration: synthetic sample vs Freshworks public metrics'; cs['A1'].font=Font(name=F,bold=True,size=13)
cs['A2']='Blue = hard-coded public figure (source cited). Black = calculated live from this workbook.'; cs['A2'].font=Font(name=F,italic=True,size=9)
hdr(cs,['Metric','Freshworks reported','Synthetic sample (this file)','Source / formula note'],row=4)
rr=f"Churn_Renewal!${R['renewal_status']}:${R['renewal_status']}"
rows=[('Net dollar retention (NRR)',1.04,f"=SUMIFS(Churn_Renewal!${R['arr_current_usd']}:${R['arr_current_usd']},{rr},\"<>Renewal upcoming\")/SUMIFS(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},{rr},\"<>Renewal upcoming\")",'0.0%','Freshworks Q3 2026 results (8-K, 3 Nov 2026): NRR 104%. Sample calibrated to this: expansion uplift scaled by a single factor (1.15) so portfolio NRR = 104%. Formula: current ARR / starting ARR for customers whose first renewal has fallen due.'),
('Gross revenue retention (GRR)',None,f"=SUM(Churn_Renewal!${R['retained_arr_capped_usd']}:${R['retained_arr_capped_usd']})/SUMIFS(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},{rr},\"<>Renewal upcoming\")",'0.0%','Not disclosed by Freshworks. Sample: retained ARR capped at starting ARR (no expansion credit).'),
('Share of customers > $5,000 ARR',25498/74000,f"=COUNTIF(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},\">5000\")/COUNTA(Accounts!$A:$A)-0",'0%','Freshworks: 25,498 of 74,000+ customers (34%) are > $5K ARR (Q3 2026 results; customer count from freshworks.com/company/about). Sample is deliberately stratified toward mid-market/enterprise (45 SMB, 40 MM, 15 Ent) so each segment has enough rows to analyse.'),
('Customers > $5,000 ARR (count)',25498,f"=COUNTIF(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},\">5000\")",'#,##0','Freshworks Q3 2026 results; +5% YoY.'),
('Customers > $100,000 ARR (count)',1821,f"=COUNTIF(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},\">100000\")",'#,##0','Freshworks Q3 2026 results; +25% YoY (growth concentrated upmarket).'),
('Total customers',74000,"=COUNTA(Accounts!$A:$A)-1",'#,##0','freshworks.com/company/about: 74,000+ customers in 120+ countries. Sample = 100 accounts.'),
('Total ARR',1000000000,f"=SUM(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']})",'$#,##0','Freshworks crossed $1B ARR at end of Q3 2026. Sample = 100 accounts at contract start.'),
('Relationship NPS',None,f"=(COUNTIF(NPS_CSAT!${V['nps_0to10']}:${V['nps_0to10']},\">=9\")-COUNTIF(NPS_CSAT!${V['nps_0to10']}:${V['nps_0to10']},\"<=6\"))/COUNT(NPS_CSAT!${V['nps_0to10']}:${V['nps_0to10']})*100",'0','Not disclosed. Sample tuned to a B2B SaaS-typical NPS of about 30.'),
('Logo churn at first renewal',None,f"=COUNTIF({rr},\"Churned\")/(COUNTA({rr})-1-COUNTIF({rr},\"Renewal upcoming\"))",'0.0%','Includes early (pre-renewal) churn of monthly payers.'),
('Freddy AI Copilot price (per agent / month)',29,None,'$#,##0','freshworks.com/freshdesk/pricing (Dec 2026): $29/agent/month, Pro and Enterprise only.'),
('Freshdesk list price Growth / Pro / Enterprise','$19 / $55 / $89',None,None,'freshworks.com Freshdesk pricing guide, billed annually. Omni: $29 / $79 / $119.'),
('Freshservice list price Starter / Growth / Pro / Ent','$19 / $49 / $99 / $119*',None,None,'freshworks.com/freshservice/pricing (Dec 2026): $19 / $49 / $99, billed annually. *Enterprise is "contact sales" on the official page; $119 is taken from a freshworks.com Freshservice article (IT inventory software, 2026) and is the one assumed price.'),
('Monthly billing uplift','1 / 0.8',None,None,'freshworks.com pricing pages: "Save 20%" with annual billing. Monthly payers priced at list / 0.8.'),
('Freddy AI Agent extra sessions','$49 / 100 sessions',None,None,'freshworks.com Freshdesk pricing: 500 sessions included, then $49 per 100.'),
('Freddy AI Agent impact on resolution time','50% faster',None,None,'freshworks.com/company/about. Simulation: resolution time x 0.4-0.6 on tickets after a customer adopts Freddy AI Agent.'),
('Freddy AI Copilot impact on productivity','40-45%',None,None,'freshworks.com/company/about. Simulation: first-response time / 1.40-1.45 on tickets after Copilot adoption.')]
for k,(m,real,f,nf,src) in enumerate(rows,5):
    cs.cell(k,1,m).font=BF
    x=cs.cell(k,2,real if real is not None else 'Not disclosed'); x.font=BLUE if real is not None else Font(name=F,size=10,italic=True,color='808080')
    if nf and isinstance(real,(int,float)): x.number_format=nf
    if f: y=cs.cell(k,3,f); y.font=BF; y.number_format=nf
    else: cs.cell(k,3,'(input to simulation)').font=Font(name=F,size=9,italic=True,color='808080')
    cs.cell(k,4,src).font=Font(name=F,size=9); cs.cell(k,4).alignment=Alignment(wrap_text=True)
cs.cell(7,3).value=f"=COUNTIF(Churn_Renewal!${R['arr_at_start_usd']}:${R['arr_at_start_usd']},\">5000\")/(COUNTA(Accounts!$A:$A)-1)"
for c,w in zip('ABCD',[38,22,26,80]): cs.column_dimensions[c].width=w
cl=wb.create_sheet('Cleaning_Log'); hdr(cl,['#','Table','Issue found in raw export','Cleaning rule applied (approved by student; see prompt logbook Entry 2)','Rows affected'])
for k,rw in enumerate(LOG.itertuples(),2):
    for j,v in enumerate([k-1,rw.table,rw.issue_found,rw.cleaning_rule_applied,rw.rows_affected],1):
        c=cl.cell(k,j,v); c.font=BF; c.alignment=Alignment(wrap_text=True,vertical='top')
for c,w in zip('ABCDE',[5,18,48,62,12]): cl.column_dimensions[c].width=w
DD={'Accounts':{'customer_id':'Unique customer key (joins all tables)','company_name':'Fictional company name','industry':'Customer vertical','country':'HQ country','region':'Sales region','segment':'SMB / Mid-market / Enterprise (mirrors Freshworks customer tiers)','employee_count':'Employees at signup','acquisition_channel':'How the customer was won','engagement_model':'CS coverage model by tier (tech-touch, pooled, named CSM)','executive_sponsor':'Customer executive sponsor identified at kickoff','signup_date':'Contract signature date','stated_business_goal':'Primary business goal captured at sales handover','csm_owner':'Owning CSM or digital pod','kickoff_date':'Onboarding kickoff call','go_live_date':'First live ticket handled in production','onboarding_plan':'Onboarding programme type','industry_inferred':'Yes = industry was missing in the raw export and inferred from an unambiguous keyword in the company name (cleaning rule 3)'},
'Subscriptions':{'subscription_id':'Unique subscription key','product':'Freshdesk, Freshdesk Omni or Freshservice','plan':'Pricing tier','billing_cycle':'Monthly or annual','contract_start':'Subscription start','contract_term_months':'1 (monthly) or 12','agents_licensed':'Paid agent seats','list_price_per_agent_month_usd':'List price (USD, annual billing)','discount_pct':'Negotiated discount','copilot_seats':'Freddy AI Copilot add-on seats','billing_price_uplift':'1.00 annual billing; 1.25 monthly billing (freshworks.com: save 20% annually)','copilot_price_per_seat_month_usd':'$29 list (freshworks.com)','ai_agent_extra_session_packs_per_month':'Extra Freddy AI Agent packs of 100 sessions at $49','arr_at_start_usd':'(agents x list x uplift x (1-discount) + copilot seats x 29 x uplift + packs x 49) x 12','status':'Active or Churned','contract_end':'End date if churned'},
'Feature_Usage':{'subscription_id':'Subscription the feature belongs to','product':'Freshdesk, Freshdesk Omni or Freshservice','feature':'Capability as named on freshworks.com plan pages','min_plan':'Lowest plan that includes it (freshworks.com)','feature_category':'Core / Advanced / AI','first_used_date':'First recorded use (blank = never used)','active_users_last_30d':'Distinct active users in the 30 days to 30 Nov 2026 (0 if churned)','licensed_users':'Seats able to use the feature','usage_events_last_30d':'Feature events in the last 30 days'},
'Support_Tickets':{'ticket_id':'Unique ticket key','created_date':'Ticket raised','category':'Ticket reason','priority':'Urgent / High / Medium / Low','channel':'Contact channel','first_response_hrs':'Hours to first human response','resolution_hrs':'Hours to resolution','sla_target_hrs':'Resolution SLA by priority (8/24/48/72)','sla_breached':'Resolution > SLA target','escalated':'Escalated to tier-2 / engineering','reopened':'Reopened after resolution','ticket_csat_1to5':'Post-ticket CSAT (blank = no response)','resolution_corrected':'Yes = resolution time was negative in the raw export (sign error) and replaced by its absolute value (cleaning rule 11)'},
'Churn_Renewal':{'renewal_due_date':'First annual renewal date','renewal_status':'Renewed / Expanded / Contracted / Churned / Renewal upcoming','churn_date':'Date the customer left (early churn can precede renewal)','churn_reason':'Primary reason from the exit interview','arr_at_start_usd':'Customer ARR at contract start','arr_current_usd':'ARR after first renewal, or start ARR if renewal not yet due; 0 if churned','net_arr_change_usd':'Formula: current minus start','retained_arr_capped_usd':'Formula: MIN(current, start), used for GRR'},
'NPS_CSAT':{'response_id':'Unique response key','survey_date':'Response date','survey_type':'Onboarding CSAT (~day 45), Relationship NPS (~day 120/300/480), QBR CSAT (MM/Ent)','respondent_role':'Role of the respondent','nps_0to10':'Likelihood to recommend, 0-10 (out-of-range values blanked, cleaning rule 14)','csat_1to5':'Satisfaction, 1-5','customer_effort_1to7':'Customer effort score, 1 = very easy, 7 = very hard','verbatim_comment':'Open-text comment'}}
dd=wb.create_sheet('Data_Dictionary'); hdr(dd,['Table','Field','Definition']); k=2
for t,flds in DD.items():
    for f_,d in flds.items():
        for j,v in enumerate([t,f_,d],1): dd.cell(k,j,v).font=BF
        k+=1
for c,w in zip('ABC',[18,34,95]): dd.column_dimensions[c].width=w
lines=[('Freshworks Inc. - Customer Success dataset (synthetic, calibrated)',True),('LCSAI Working with AI assignment - Himanshu Rai (XW013-25), IIM Ranchi EMBA',False),('',False),
('What this is',True),('A simulated book of 100 Freshworks B2B customers across six linked tables plus a master view. Customer-level data is synthetic (Freshworks does not publish it); portfolio-level figures are calibrated to Freshworks public disclosures (see Calibration).',False),
('Snapshot date: 30 November 2026. Contracts signed Jan 2025 - Jun 2026, so every customer has a complete first-90-day onboarding window.',False),
("Sample design: stratified - 45 SMB, 40 Mid-market, 15 Enterprise - so each segment can be analysed. Not proportional to Freshworks' full base, which is SMB-heavy.",False),('',False),
('Sheets',True),('Master - one row per customer; every column is an Excel formula over the six tables (green = looked up, black = calculated).',False),
('Accounts - firmographics, segment, channel, CS coverage model, stated goal, onboarding milestones.',False),
('Subscriptions - product, plan, seats, pricing, Freddy AI Copilot add-on, ARR.',False),
('Feature_Usage - customer x subscription x feature: first-use date and current activity. Features and plan gating taken from freshworks.com pricing pages (Freshdesk, Omni, Freshservice, Freddy AI).',False),
('Support_Tickets - ticket-level friction: category, priority, response/resolution time, SLA, escalation, CSAT.',False),
('Churn_Renewal - first renewal outcome, churn date and reason, start vs current ARR.',False),
('NPS_CSAT - onboarding CSAT, relationship NPS, QBR CSAT, customer effort, verbatims (structure follows the CSAT survey template, Scaling Customer Success, Appendix C).',False),
('Cleaning_Log - every data-quality issue found in the raw export and the rule applied. Raw file: Freshworks_CS_Raw_Data.xlsx. Cells changed by a judgement-based rule are flagged (industry_inferred, resolution_corrected) and shaded yellow.',False),
('Calibration - sample metrics vs Freshworks public metrics, with sources.',False),('Data_Dictionary - field definitions.',False),('',False),
('Simulation logic (for transparency)',True),('Each customer carries a hidden "fit" factor driven by channel (partner +), executive sponsorship (+) and self-serve signup (-). It shapes go-live speed, feature adoption, ticket volume and severity, survey scores, and the probability of churn or expansion, so the tables relate to each other the way real CS data does. Portfolio NRR is then calibrated to Freshworks\' reported 104% by scaling expansion uplift with one factor (1.15). Freddy AI effects follow Freshworks\' published claims. Random seed 23.',False),('',False),
('Sources',True),('Freshworks Inc., Q3 2026 earnings release (Form 8-K, 3 Nov 2026) and Form 10-Q for the quarter ended 30 Sep 2026 - NRR, ARR bands, revenue.',False),('freshworks.com pricing pages, accessed 18 Dec 2026 - Freshdesk, Freshdesk Omni, Freshservice, Freddy AI add-ons, plan features.',False),('freshworks.com/company/about - 74,000+ customers; Freddy AI Agent 50% faster resolution; Copilot 40-45% productivity.',False)]
for k,(t,b) in enumerate(lines,1):
    c=readme.cell(k,1,t); c.font=Font(name=F,bold=b,size=13 if k==1 else (11 if b else 10)); c.alignment=Alignment(wrap_text=True,vertical='top')
readme.column_dimensions['A'].width=130
wb.move_sheet('Master',offset=-(wb.sheetnames.index('Master')-1))
wb.save('../data/'+'Freshworks_CS_Master_Dataset.xlsx'); print(wb.sheetnames)
