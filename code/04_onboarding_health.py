"""Steps 4-5: onboarding effectiveness metrics and customer health-score components.
Input: cleaned tables (clean.pkl). Output: step45.pkl + printed summary.
All component definitions are AI proposals logged in the prompt logbook; weights/cut-offs are the student's decision."""
import pandas as pd, numpy as np
C=pd.read_pickle('work/clean.pkl')
a,s,u,t,r,v=[C[k] for k in ['Accounts','Subscriptions','Feature_Usage','Support_Tickets','Churn_Renewal','NPS_CSAT']]
SNAP=pd.Timestamp('2026-11-30')
D=a[['customer_id','company_name','segment','engagement_model','signup_date','go_live_date']].merge(r[['customer_id','renewal_status','churn_date','churn_reason','arr_at_start_usd','arr_current_usd']],on='customer_id')
D['active']=D.renewal_status!='Churned'
sig=D.set_index('customer_id').signup_date
# ---------- Step 4: onboarding metrics ----------
D['ttfv_days']=(D.go_live_date-D.signup_date).dt.days
u['d']=(u.first_used_date-u.customer_id.map(sig)).dt.days
fa=u.groupby('customer_id').feature.count(); f90=u[u.d<=90].groupby('customer_id').feature.count()
D['features_available']=D.customer_id.map(fa); D['features_used_90d']=D.customer_id.map(f90).fillna(0)
D['adoption_90d_pct']=D.features_used_90d/D.features_available
t['d']=(t.created_date-t.customer_id.map(sig)).dt.days; t90=t[t.d<90]
g=t90.groupby('customer_id')
D['tickets_90d']=D.customer_id.map(g.size()).fillna(0)
D['high_urgent_share_90d']=D.customer_id.map(g.priority.apply(lambda x:x.isin(['High','Urgent']).mean()))
D['sla_breach_rate_90d']=D.customer_id.map(g.sla_breached.apply(lambda x:(x=='Yes').mean()))
agents=s.groupby('customer_id').agents_licensed.sum(); D['agents']=D.customer_id.map(agents)
D['tickets_90d_per10agents']=D.tickets_90d/D.agents*10
D['early_churn']=(D.renewal_status=='Churned')&((D.churn_date-D.signup_date).dt.days<=180)
# ---------- Step 5: health components (0-100, higher = healthier) ----------
clip=lambda x:np.clip(x,0,100)
segmed=D.groupby('segment').ttfv_days.transform('median')
# Value realisation: did the customer reach and sustain the outcome they bought? (a) SLA attainment on tickets after onboarding, (b) go-live speed vs segment median
post=t[t.d>=90].groupby('customer_id').sla_breached.apply(lambda x:(x=='Yes').mean())
allb=t.groupby('customer_id').sla_breached.apply(lambda x:(x=='Yes').mean())
D['sla_attainment']=1-D.customer_id.map(post).fillna(D.customer_id.map(allb)).fillna(0)
D['vr_sla']=clip(D.sla_attainment*100)
D['vr_speed']=clip(50+50*(segmed-D.ttfv_days)/segmed)  # median ->50, twice as fast ->75, twice as slow ->0
D['value_realisation']=(0.6*D.vr_sla+0.4*D.vr_speed).round(1)
# Adoption: seat activation on the core feature + breadth of features used to date
core=u[u.feature.isin(['Ticketing & shared inbox','Incident management'])].groupby('customer_id')[['active_users_last_30d','licensed_users']].sum()
D['seat_activation']=D.customer_id.map(core.active_users_last_30d/core.licensed_users)
D['breadth']=D.customer_id.map(u.groupby('customer_id').first_used_date.apply(lambda x:x.notna().mean()))
D['adoption']=clip(100*(0.5*D.seat_activation.fillna(0)+0.5*D.breadth)).round(1)
# Support friction (inverted): tickets per 10 agents per month, escalation, SLA breach, reopen
life=((D.churn_date.fillna(SNAP)-D.signup_date).dt.days/30).clip(lower=1)
tg=t.groupby('customer_id')
D['tickets_per10_month']=D.customer_id.map(tg.size()).fillna(0)/D.agents*10/life
D['esc_rate']=D.customer_id.map(tg.escalated.apply(lambda x:(x=='Yes').mean())).fillna(0)
D['breach_rate']=D.customer_id.map(allb).fillna(0)
D['reopen_rate']=D.customer_id.map(tg.reopened.apply(lambda x:(x=='Yes').mean())).fillna(0)
p=lambda x:x.rank(pct=True)  # percentile within book
D['support_health']=clip(100*(1-(0.4*p(D.tickets_per10_month)+0.2*D.esc_rate/D.esc_rate.max()+0.25*D.breach_rate+0.15*D.reopen_rate))).round(1)
# Relationship: latest NPS, average CSAT (survey + ticket), renewal outcome
vv=v.sort_values('survey_date'); lastnps=vv.dropna(subset=['nps_0to10']).groupby('customer_id').nps_0to10.last()
csat=pd.concat([v[['customer_id','csat_1to5']].rename(columns={'csat_1to5':'c'}),t[['customer_id','ticket_csat_1to5']].rename(columns={'ticket_csat_1to5':'c'})]).groupby('customer_id').c.mean()
D['nps_score']=D.customer_id.map(lastnps)*10
D['csat_score']=(D.customer_id.map(csat)-1)/4*100
ren={'Expanded':100,'Renewed':75,'Renewal upcoming':None,'Contracted':35,'Churned':0}
D['renewal_score']=D.renewal_status.map(ren)
def rel(row,use_renewal=True):
    parts=[(row.nps_score,0.4),(row.csat_score,0.35)]+([(row.renewal_score,0.25)] if use_renewal else [])
    parts=[(x,w) for x,w in parts if pd.notna(x)]
    return round(sum(x*w for x,w in parts)/sum(w for _,w in parts),1) if parts else np.nan
D['relationship']=D.apply(rel,axis=1)
D['relationship_no_renewal']=D.apply(lambda r_:rel(r_,False),axis=1)
D.to_pickle('work/step45.pkl')
COMP=['value_realisation','adoption','support_health','relationship']
print(D[COMP].describe().round(1))
print('early churn',D.early_churn.sum(),'of',len(D),'| churned',(~D.active).sum())
print(D.groupby('segment')[['ttfv_days','adoption_90d_pct','tickets_90d_per10agents','high_urgent_share_90d','sla_breach_rate_90d']].median().round(2))
