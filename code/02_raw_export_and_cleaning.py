import pandas as pd, numpy as np
rng=np.random.default_rng(640)
P='work/'
A,S,U,T,R,V=[pd.read_pickle(P+f'{n}.pkl') for n in ['accounts','subscriptions','usage','tickets','renewals','surveys']]
# ---------------- inject realistic raw-data problems ----------------
Ar=A.copy().astype(object); Sr=S.copy().astype(object); Ur=U.copy().astype(object); Tr=T.copy().astype(object); Rr=R.copy().astype(object); Vr=V.copy().astype(object)
idx=rng.choice(Ar.index[Ar.country=='India'],4,replace=False); Ar.loc[idx[:2],'country']='india'; Ar.loc[idx[2:],'country']='IN'
idx=rng.choice(Ar.index[Ar.country=='United States'],3,replace=False); Ar.loc[idx[0],'country']='USA'; Ar.loc[idx[1:],'country']='U.S.'
Ar.loc[rng.choice(Ar.index,2,replace=False),'industry']=None
for k in rng.choice(Ar.index[Ar.employee_count>999],2,replace=False): Ar.loc[k,'employee_count']=f"{Ar.loc[k,'employee_count']:,}"
Ar=pd.concat([Ar,Ar.iloc[[17]]]).reset_index(drop=True)                      # duplicate account
for k in rng.choice(Sr.index[Sr.discount_pct>0],3,replace=False): Sr.loc[k,'discount_pct']=f"{int(Sr.loc[k,'discount_pct']*100)}%"
for k in rng.choice(Sr.index,4,replace=False): Sr.loc[k,'plan']=str(Sr.loc[k,'plan']).lower()
Ur=pd.concat([Ur,Ur.iloc[[5,200,640]]]).reset_index(drop=True)               # duplicate usage rows
for k in rng.choice(Ur.index[Ur.first_used_date.notna()],3,replace=False): Ur.loc[k,'first_used_date']=pd.Timestamp(Ur.loc[k,'first_used_date']).strftime('%d/%m/%Y')
Tr=pd.concat([Tr,Tr.iloc[rng.choice(len(Tr),6,replace=False)]]).reset_index(drop=True)  # duplicated tickets (export glitch)
for k in rng.choice(Tr.index,3,replace=False): Tr.loc[k,'resolution_hrs']=-abs(Tr.loc[k,'resolution_hrs'])
for k in rng.choice(Tr.index,5,replace=False): Tr.loc[k,'priority']=str(Tr.loc[k,'priority']).upper()
orph=Tr.iloc[[10,11]].copy(); orph['customer_id']=['FW-C999','']; orph['ticket_id']=['FW-T99901','FW-T99902']; Tr=pd.concat([Tr,orph]).reset_index(drop=True)
for k in rng.choice(Rr.index[Rr.arr_current_usd>0],2,replace=False): Rr.loc[k,'arr_current_usd']=f"${Rr.loc[k,'arr_current_usd']:,.0f}"
nk=Vr.index[Vr.nps_0to10.notna()]
Vr.loc[nk[3],'nps_0to10']=11; Vr.loc[nk[40],'nps_0to10']=-1
o=Vr.iloc[[7]].copy(); o['customer_id']='FW-C999'; o['response_id']='FW-V9901'
Vr=pd.concat([Vr,o,Vr.iloc[[20]]]).reset_index(drop=True)
raw=dict(Accounts=Ar,Subscriptions=Sr,Feature_Usage=Ur,Support_Tickets=Tr,Churn_Renewal=Rr,NPS_CSAT=Vr)
with pd.ExcelWriter('../data/'+'Freshworks_CS_Raw_Data.xlsx',engine='openpyxl',datetime_format='YYYY-MM-DD') as w:
    for n,d in raw.items(): d.to_excel(w,sheet_name=n,index=False)
# ---------------- cleaning (rules approved by student, 18 Dec 2026; see prompt logbook Entry 2) ----------------
log=[]
def L(table,issue,rule,n): log.append(dict(table=table,issue_found=issue,cleaning_rule_applied=rule,rows_affected=int(n)))
A2=pd.read_excel('../data/'+'Freshworks_CS_Raw_Data.xlsx',sheet_name=None)
a=A2['Accounts']; s=A2['Subscriptions']; u=A2['Feature_Usage']; t=A2['Support_Tickets']; r=A2['Churn_Renewal']; v=A2['NPS_CSAT']
cmap={'india':'India','IN':'India','USA':'United States','U.S.':'United States'}
n=a.country.isin(cmap).sum(); a['country']=a.country.replace(cmap); L('Accounts','Inconsistent country names (india, IN, USA, U.S.)','Standardised to full ISO country name',n)
n=a.duplicated().sum(); a=a.drop_duplicates(); L('Accounts','Exact duplicate account record','Kept first occurrence; customer_id must be unique',n)
# Rule 3 (revised): infer industry only from an unambiguous keyword in the company name; flag every inferred value
KW={'EdTech':'EdTech','Learning':'EdTech','Academy':'EdTech','Skills':'EdTech','Capital':'FinTech & BFSI','Finserv':'FinTech & BFSI','Credit':'FinTech & BFSI',
    'Health':'Healthcare','Diagnostics':'Healthcare','Medtech':'Healthcare','Retail':'E-commerce & Retail','Commerce':'E-commerce & Retail',
    'Travels':'Travel & Hospitality','Holidays':'Travel & Hospitality','Consulting':'Professional Services','Advisory':'Professional Services',
    'Industries':'Manufacturing','Components':'Manufacturing','Polymers':'Manufacturing'}
def infer(name):
    hits={KW[w] for w in str(name).split() if w in KW}
    return hits.pop() if len(hits)==1 else None
miss=a.industry.isna(); a['industry_inferred']='No'
inf=a.loc[miss,'company_name'].map(infer)
a.loc[inf.dropna().index,'industry']=inf.dropna(); a.loc[inf.dropna().index,'industry_inferred']='Yes'
still=a.industry.isna(); a.loc[still,'industry']='Unclassified'
L('Accounts','Missing industry ('+', '.join(a.loc[miss,'customer_id'])+')','Inferred only where the company name has one unambiguous industry keyword (e.g. "EdTech", "Capital"); industry_inferred = Yes. Otherwise "Unclassified".',miss.sum())
m=a.employee_count.astype(str).str.contains(','); a['employee_count']=a.employee_count.astype(str).str.replace(',','').astype(int); L('Accounts','Employee count stored as text with thousand separators','Converted to integer',m.sum())
m=s.discount_pct.astype(str).str.contains('%'); s.loc[m,'discount_pct']=s.loc[m,'discount_pct'].str.rstrip('%').astype(float)/100; s['discount_pct']=s.discount_pct.astype(float); L('Subscriptions','Discount stored as text percentage ("10%")','Converted to decimal fraction (0.10)',m.sum())
m=~s.plan.isin(['Growth','Pro','Enterprise','Starter']); s['plan']=s.plan.str.title(); L('Subscriptions','Plan names in inconsistent case ("pro")','Converted to title case to match price book',m.sum())
n=u.duplicated().sum(); u=u.drop_duplicates(); L('Feature_Usage','Duplicate customer-feature rows','Kept one row per customer x feature',n)
m=u.first_used_date.astype(str).str.contains('/'); u['first_used_date']=[pd.to_datetime(x,dayfirst=True) if isinstance(x,str) and '/' in x else pd.to_datetime(x) for x in u.first_used_date]; L('Feature_Usage','Dates in mixed formats (dd/mm/yyyy text)','Parsed day-first and stored as true dates',m.sum())
n=t.duplicated().sum(); t=t.drop_duplicates(); L('Support_Tickets','Duplicate ticket rows from helpdesk export','Removed exact duplicates (same ticket_id and fields)',n)
m=~t.customer_id.isin(a.customer_id); n=m.sum(); t=t[~m]; L('Support_Tickets','Orphan tickets (unknown or blank customer_id)','Dropped: cannot be attributed to a customer',n)
# Rule 11 (revised): absolute value + flag
m=t.resolution_hrs<0; t['resolution_corrected']=np.where(m,'Yes','No'); t.loc[m,'resolution_hrs']=t.loc[m,'resolution_hrs'].abs()
L('Support_Tickets','Negative resolution time ('+', '.join(t.loc[m,'ticket_id'])+')','Sign error: took absolute value (each lies within the normal range for its priority); SLA recomputed; resolution_corrected = Yes',m.sum())
t['sla_breached']=np.where(t.resolution_hrs>t.sla_target_hrs,'Yes','No')
m=~t.priority.isin(['Urgent','High','Medium','Low']); t['priority']=t.priority.str.title(); L('Support_Tickets','Priority in inconsistent case ("HIGH")','Converted to title case',m.sum())
m=r.arr_current_usd.astype(str).str.contains(r'\$'); r['arr_current_usd']=r.arr_current_usd.astype(str).str.replace(r'[\$,]','',regex=True).astype(float); L('Churn_Renewal','ARR stored as currency text ("$12,345")','Converted to number (USD)',m.sum())
# Rule 14 (kept): blank, do not cap
m=(v.nps_0to10>10)|(v.nps_0to10<0); n=m.sum(); ids=', '.join(v.loc[m,'customer_id']); v.loc[m,'nps_0to10']=np.nan
L('NPS_CSAT',f'NPS outside the 0-10 scale (11, -1; {ids})','Set to blank (invalid response), not capped: capping would invent sentiment. Customers left with no valid NPS are treated as "no response" in the health score.',n)
m=~v.customer_id.isin(a.customer_id); n=m.sum(); v=v[~m]; L('NPS_CSAT','Survey response for unknown customer (FW-C999)','Dropped: orphan record',n)
n=v.duplicated().sum(); v=v.drop_duplicates(); L('NPS_CSAT','Duplicate survey response','Removed exact duplicate',n)
for d,c in [(a,['signup_date','kickoff_date','go_live_date']),(s,['contract_start','contract_end']),(t,['created_date']),(r,['renewal_due_date','churn_date']),(v,['survey_date'])]:
    for col in c: d[col]=pd.to_datetime(d[col])
clean=dict(Accounts=a.reset_index(drop=True),Subscriptions=s.reset_index(drop=True),Feature_Usage=u.reset_index(drop=True),Support_Tickets=t.sort_values('created_date').reset_index(drop=True),Churn_Renewal=r.reset_index(drop=True),NPS_CSAT=v.reset_index(drop=True))
pd.to_pickle(clean,P+'clean.pkl'); pd.DataFrame(log).to_pickle(P+'log.pkl')
print({k:len(x) for k,x in raw.items()}); print({k:len(x) for k,x in clean.items()}); print(pd.DataFrame(log)[['table','issue_found','rows_affected']].to_string())
print(a.loc[a.industry_inferred=='Yes',['customer_id','company_name','industry']])
print(t.loc[t.resolution_corrected=='Yes',['ticket_id','priority','resolution_hrs','sla_target_hrs','sla_breached']])
nps=v.nps_0to10.dropna(); print('NPS',round(((nps>=9).sum()-(nps<=6).sum())/len(nps)*100,1),len(nps))
