import numpy as np, pandas as pd, datetime as dt, json, sys
import os; os.makedirs('work',exist_ok=True)
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 2027
rng=np.random.default_rng(SEED)
SNAP=pd.Timestamp('2026-11-30')
lg=lambda x:1/(1+np.exp(-x))
# ---------- segments ----------
seg_n={'SMB':45,'Mid-market':40,'Enterprise':15}
industries=['IT & ITeS','E-commerce & Retail','FinTech & BFSI','EdTech','Healthcare','Manufacturing','Professional Services','Travel & Hospitality']
ind_p=[.22,.16,.14,.12,.1,.1,.1,.06]
regions={'India':('APAC',.34),'United States':('North America',.24),'United Kingdom':('EMEA',.1),'Germany':('EMEA',.06),'UAE':('EMEA',.06),'Australia':('APAC',.07),'Singapore':('APAC',.05),'Canada':('North America',.04),'Brazil':('LATAM',.04)}
countries=list(regions); cp=np.array([regions[c][1] for c in countries]); cp/=cp.sum()
pre=['Nimbus','Kestrel','Arcadia','Bluefin','Zenith','Orbit','Lumen','Vertex','Sapphire','Cobalt','Indigo','Pinnacle','Saffron','Tundra','Harbor','Crescent','Quartz','Mosaic','Evergreen','Falcon','Juniper','Sterling','Meridian','Aurora','Banyan','Cedar','Delta','Ember','Granite','Helix','Ivory','Jade','Krypton','Lotus','Monsoon','Nova','Onyx','Peak','Quill','Riverstone','Summit','Teal','Unity','Vista','Willow','Xenon','Yarrow','Zephyr','Amber','Basalt']
mid={'IT & ITeS':['Tech','Systems','Digital','Cloud'],'E-commerce & Retail':['Retail','Mart','Commerce','Brands'],'FinTech & BFSI':['Finserv','Pay','Capital','Credit'],'EdTech':['Learning','Academy','EdTech','Skills'],'Healthcare':['Health','Care','Diagnostics','Medtech'],'Manufacturing':['Industries','Components','Motors','Polymers'],'Professional Services':['Consulting','Advisory','Partners','Services'],'Travel & Hospitality':['Travels','Stays','Holidays','Journeys']}
suf={'India':'Pvt Ltd','United States':'Inc.','United Kingdom':'Ltd','Germany':'GmbH','UAE':'LLC','Australia':'Pty Ltd','Singapore':'Pte Ltd','Canada':'Corp.','Brazil':'Ltda'}
goals={'SMB':['Cut first-response time on email and chat','Move support out of shared inboxes into one ticketing tool','Deflect repetitive queries with self-service and AI Agent','Scale support without hiring more agents'],
 'Mid-market':['Reduce average resolution time and SLA breaches','Automate ticket routing and triage','Unify omnichannel support (email, chat, WhatsApp, phone)','Standardise IT service management (ITSM) across offices','Raise CSAT through faster, more consistent answers'],
 'Enterprise':['Consolidate legacy helpdesks onto one platform','Achieve ITIL-aligned incident and change management','Lower cost per ticket with Freddy AI deflection','Give leadership real-time service analytics','Improve employee IT experience across business units']}
cust=[];i=0
used=set()
for seg,n in seg_n.items():
    for _ in range(n):
        i+=1
        ind=rng.choice(industries,p=ind_p); ctry=rng.choice(countries,p=cp)
        while True:
            nm=f"{rng.choice(pre)} {rng.choice(mid[ind])} {suf[ctry]}"
            if nm not in used: used.add(nm);break
        if seg=='SMB': emp=int(rng.integers(20,200)); ch=rng.choice(['Self-serve trial','Inbound sales','Partner'],p=[.5,.35,.15]); em='Tech-touch (digital)'
        elif seg=='Mid-market': emp=int(rng.integers(200,1500)); ch=rng.choice(['Inbound sales','Outbound sales','Partner'],p=[.35,.3,.35]); em='Pooled CSM'
        else: emp=int(rng.integers(1500,15000)); ch=rng.choice(['Outbound sales','Partner'],p=[.6,.4]); em='Named CSM (high-touch)'
        signup=pd.Timestamp('2025-01-06')+pd.Timedelta(days=int(rng.integers(0,540)))
        sponsor = rng.random() < {'SMB':.3,'Mid-market':.55,'Enterprise':.85}[seg]
        z=rng.normal()+ (0.35 if ch=='Partner' else 0)+(-0.3 if ch=='Self-serve trial' else 0)+(0.3 if sponsor else -0.15)
        cust.append(dict(customer_id=f"FW-C{i:03d}",company_name=nm,industry=ind,country=ctry,region=regions[ctry][0],segment=seg,employee_count=emp,acquisition_channel=ch,engagement_model=em,executive_sponsor='Yes' if sponsor else 'No',signup_date=signup,stated_business_goal=rng.choice(goals[seg]),zlat=z))
A=pd.DataFrame(cust)
csm={'SMB':['Digital CS Pod'],'Mid-market':['CSM - Ananya R.','CSM - Daniel K.','CSM - Farah M.'],'Enterprise':['CSM - Rahul S.','CSM - Olivia T.']}
A['csm_owner']=[rng.choice(csm[s]) for s in A.segment]
# onboarding milestones
base_gl={'SMB':9,'Mid-market':24,'Enterprise':52}
A['kickoff_date']=A.signup_date+pd.to_timedelta(rng.integers(1,6,len(A)),unit='D')
gl=[max(2,int(base_gl[s]*np.exp(-0.35*z+rng.normal(0,.3)))) for s,z in zip(A.segment,A.zlat)]
A['go_live_date']=A.kickoff_date+pd.to_timedelta(gl,unit='D')
A['onboarding_plan']=np.select([A.segment=='SMB',A.segment=='Mid-market'],['Self-guided (in-app + webinars)','Guided (CSM-led, 6 sessions)'],'Implementation partner + CSM')
# ---------- subscriptions ----------
price={('Freshdesk','Growth'):19,('Freshdesk','Pro'):55,('Freshdesk','Enterprise'):89,('Freshdesk Omni','Growth'):29,('Freshdesk Omni','Pro'):79,('Freshdesk Omni','Enterprise'):119,('Freshservice','Starter'):19,('Freshservice','Growth'):49,('Freshservice','Pro'):99,('Freshservice','Enterprise'):119}
MONTHLY_UPLIFT=1/0.8  # freshworks.com: 'Save 20%' with annual billing
COPILOT=29; AI_PACK=49  # $29/agent/month; $49 per 100 extra AI Agent sessions
S=[];sid=0
for r in A.itertuples():
    seg=r.segment
    if seg=='SMB':
        prods=[rng.choice(['Freshdesk','Freshdesk Omni'],p=[.65,.35])]
        if rng.random()<.12: prods.append('Freshservice')
    elif seg=='Mid-market':
        prods=[rng.choice(['Freshdesk','Freshdesk Omni','Freshservice'],p=[.3,.4,.3])]
        if rng.random()<.35: prods.append('Freshservice' if prods[0]!='Freshservice' else 'Freshdesk Omni')
    else:
        prods=['Freshservice','Freshdesk Omni'] if rng.random()<.7 else [rng.choice(['Freshservice','Freshdesk Omni'])]
    for k,p in enumerate(prods):
        sid+=1
        if seg=='SMB': plan=rng.choice(['Growth','Pro'],p=[.55,.45]) if p!='Freshservice' else rng.choice(['Starter','Growth']); ag=int(rng.integers(3,22)); bill=rng.choice(['Monthly','Annual'],p=[.45,.55]); disc=0.0
        elif seg=='Mid-market': plan=rng.choice(['Pro','Enterprise'],p=[.7,.3]); ag=int(rng.integers(20,110)); bill=rng.choice(['Monthly','Annual'],p=[.1,.9]); disc=float(rng.choice([0,.05,.1]))
        else: plan='Enterprise' if rng.random()<.8 else 'Pro'; ag=int(rng.integers(120,520)); bill='Annual'; disc=float(rng.choice([.1,.15,.2]))
        if k>0: ag=max(3,int(ag*rng.uniform(.4,.8)))
        lp=price[(p,plan)]
        cop_ok = plan in ('Pro','Enterprise')
        cop=int(ag*rng.uniform(.2,.7)) if cop_ok and rng.random()<{'SMB':.25,'Mid-market':.45,'Enterprise':.6}[seg] else 0
        start=r.signup_date+pd.Timedelta(days=int(rng.integers(30,240))) if k>0 else r.signup_date
        if start>SNAP-pd.Timedelta(days=30): start=r.signup_date
        up=MONTHLY_UPLIFT if bill=='Monthly' else 1.0
        packs=int(rng.choice([0,1,2,4],p=[.55,.25,.12,.08])) if (p!='Freshservice' and plan in('Pro','Enterprise') and rng.random()<lg(0.3+0.8*r.zlat)) else 0
        arr=round((ag*lp*up*(1-disc)+cop*COPILOT*up+packs*AI_PACK)*12,0)
        S.append(dict(subscription_id=f"FW-S{sid:04d}",customer_id=r.customer_id,product=p,plan=plan,billing_cycle=bill,contract_start=start,contract_term_months=1 if bill=='Monthly' else 12,agents_licensed=ag,list_price_per_agent_month_usd=lp,billing_price_uplift=round(up,2),discount_pct=disc,copilot_seats=cop,copilot_price_per_seat_month_usd=COPILOT if cop else 0,ai_agent_extra_session_packs_per_month=packs,arr_at_start_usd=arr))
S=pd.DataFrame(S)
# ---------- renewal / churn ----------
R=[];zmap=A.set_index('customer_id').zlat
segm=A.set_index('customer_id').segment
for r in A.itertuples():
    z=r.zlat; seg=r.segment; subs=S[S.customer_id==r.customer_id]
    monthly=(subs.billing_cycle=='Monthly').any()
    arr0=subs.arr_at_start_usd.sum()
    due=r.signup_date+pd.DateOffset(years=1)
    early = monthly and rng.random()<lg(-2.9-1.9*z)
    status=None; cdate=pd.NaT; reason=''; arr1=arr0
    reasons_low=['Low adoption / value not realised','Poor onboarding experience','Switched to competitor','Budget cuts','Missing integration','Product too complex for team']
    if early:
        cdate=r.go_live_date+pd.Timedelta(days=int(rng.integers(20,85)))
        if cdate<=SNAP: status='Churned'; reason=rng.choice(reasons_low[:2]+['Product too complex for team','Missing integration'],p=[.35,.3,.2,.15]); arr1=0
    if status is None:
        if due<=SNAP:
            pchurn=lg(-2.75-1.5*z+{'SMB':.8,'Mid-market':0,'Enterprise':-.8}[seg]+(.4 if monthly else 0))
            u=rng.random()
            if u<pchurn: status='Churned'; cdate=due; reason=rng.choice(reasons_low,p=[.28,.12,.22,.18,.12,.08]); arr1=0
            else:
                pexp=lg(-0.3+1.3*z+{'SMB':-.6,'Mid-market':.2,'Enterprise':.7}[seg])
                u2=rng.random()
                if u2<pexp: status='Expanded'; arr1=round(arr0*rng.uniform(1.12,1.65),0)
                elif u2>1-lg(-2.8-0.9*z): status='Contracted'; arr1=round(arr0*rng.uniform(.6,.9),0)
                else: status='Renewed'; arr1=round(arr0*rng.uniform(.98,1.06),0)
        else:
            status='Renewal upcoming'
    R.append(dict(customer_id=r.customer_id,renewal_due_date=due,renewal_status=status,churn_date=cdate,churn_reason=reason if status=='Churned' else '',arr_at_start_usd=arr0,arr_current_usd=arr1))
R=pd.DataFrame(R)
TARGET_NRR=1.04
d=R[R.renewal_status!='Renewal upcoming']; e=d.renewal_status=='Expanded'
base=d.arr_at_start_usd.sum(); other=d.loc[~e,'arr_current_usd'].sum(); eb=d.loc[e,'arr_at_start_usd'].sum(); ex=(d.loc[e,'arr_current_usd']-d.loc[e,'arr_at_start_usd']).sum()
K=(TARGET_NRR*base-other-eb)/ex if ex>0 else 1.0
R.loc[d.index[e],'arr_current_usd']=(R.loc[d.index[e],'arr_at_start_usd']+K*(R.loc[d.index[e],'arr_current_usd']-R.loc[d.index[e],'arr_at_start_usd'])).round(0)
lifeend=R.set_index('customer_id').churn_date.fillna(SNAP)
# ---------- feature usage ----------
RANK={'Starter':0,'Growth':1,'Pro':2,'Enterprise':3}
FD=[('Ticketing & shared inbox','Core','Growth',None),('Customer portal & knowledge base','Core','Growth',1.5),('Analytics & reporting','Core','Growth',1.4),('Threads & tasks','Core','Growth',1.2),
    ('Freddy AI Agent (500 sessions included)','AI','Growth',2.0),('Omnichannel support (chat, social, WhatsApp)','Advanced','Growth*Omni',0.9),
    ('Intelligent routing','Advanced','Pro',1.4),('Multiple SLA policies','Advanced','Pro',1.1),('Custom dashboards & advanced analytics','Advanced','Pro',1.9),('Multilingual helpdesk','Advanced','Pro',2.3),
    ('Freddy AI Copilot (add-on)','AI','Copilot',1.0),('Skill-based routing','Advanced','Enterprise',1.8),('Freddy AI Insights','AI','Enterprise',2.4)]
FS=[('Incident management','Core','Starter',None),('Knowledge management & support portal','Core','Starter',1.4),('Service catalog','Core','Growth',1.2),('SLA management','Core','Growth',1.0),
    ('On-call management','Advanced','Growth',2.1),('Problem & change management','Advanced','Pro',1.9),('Major incident & release management','Advanced','Pro',2.3),('Employee journeys','Advanced','Pro',2.5),
    ('Freddy AI Copilot (add-on)','AI','Copilot',1.0),('Freddy AI Agent (Classic)','AI','Enterprise',2.0),('Freddy AI Insights','AI','Enterprise',2.4)]
U=[]; AIAGENT={}; COPDATE={}
for r in A.itertuples():
    end=lifeend[r.customer_id]
    for sub in S[S.customer_id==r.customer_id].itertuples():
        cat_list=FS if sub.product=='Freshservice' else FD
        for f,cat,req,diff in cat_list:
            if req=='Copilot':
                if sub.copilot_seats==0: continue
            elif req=='Growth*Omni':
                if sub.product!='Freshdesk Omni': continue
            elif RANK[sub.plan]<RANK[req]: continue
            base=max(r.go_live_date,sub.contract_start)
            if diff is None: d=0
            else:
                pp=lg(1.6-diff+1.1*r.zlat+{'SMB':-.3,'Mid-market':.1,'Enterprise':.4}[r.segment])
                d=int(rng.exponential(35/(0.6+pp))) if rng.random()<pp+0.15 else None
            fu=base+pd.Timedelta(days=d) if d is not None else None
            if fu is not None and fu>end: fu=None
            lic=int(sub.copilot_seats if req=='Copilot' else sub.agents_licensed)
            if fu is not None:
                act=min(1.0,max(0.03,lg(0.5+0.9*r.zlat+rng.normal(0,.5))*(1 if cat!='AI' else .7)))
                users=int(round(lic*act)) if end==SNAP else 0; ev=int(users*rng.uniform(8,40))
                if 'AI Agent' in f: AIAGENT[r.customer_id]=min(fu,AIAGENT.get(r.customer_id,fu))
                if 'Copilot' in f: COPDATE[r.customer_id]=min(fu,COPDATE.get(r.customer_id,fu))
            else: users=0; ev=0
            U.append(dict(customer_id=r.customer_id,subscription_id=sub.subscription_id,product=sub.product,feature=f,feature_category=cat,min_plan=('Add-on' if req=='Copilot' else req.replace('*Omni',' (Omni only)')),first_used_date=fu,active_users_last_30d=users,licensed_users=lic,usage_events_last_30d=ev))
U=pd.DataFrame(U)
# ---------- tickets ----------
cats=['Onboarding & configuration','How-to / usage question','Integration issue','Bug / defect','Performance / outage','Billing & licensing','Feature request']
T=[];tid=0
for r in A.itertuples():
    end=lifeend[r.customer_id]; life=(end-r.signup_date).days
    if life<=0: continue
    lam_on={'SMB':2.0,'Mid-market':4,'Enterprise':7}[r.segment]*np.exp(-0.45*r.zlat)
    lam_mo={'SMB':.25,'Mid-market':.55,'Enterprise':1.1}[r.segment]*np.exp(-0.35*r.zlat)
    n_on=rng.poisson(lam_on); n_after=rng.poisson(lam_mo*max(0,life-90)/30)
    days=list(rng.integers(0,min(90,life),n_on))+list(rng.integers(90,max(91,life),n_after) if life>90 else [])
    for d in days:
        tid+=1
        onb=d<90
        cp_=np.array([.38,.22,.15,.1,.04,.06,.05]) if onb else np.array([.08,.3,.15,.2,.08,.09,.1])
        if r.zlat< -0.8: cp_=cp_*np.array([1.3,1,1.4,1.4,1.2,1,1])
        cp_/=cp_.sum(); cat=rng.choice(cats,p=cp_)
        hp=lg(-1.6-0.6*r.zlat+(0.8 if cat in('Performance / outage','Bug / defect','Integration issue') else 0))
        pr=rng.choice(['Urgent','High','Medium','Low'],p=[hp*.3,hp*.7,(1-hp)*.6,(1-hp)*.4])
        frt=round(float(rng.gamma(2,{'Urgent':.4,'High':1.2,'Medium':3,'Low':6}[pr])*np.exp(-0.15*r.zlat)),1)
        res=round(float(rng.gamma(2,{'Urgent':4,'High':10,'Medium':20,'Low':30}[pr])*np.exp(-0.2*r.zlat)),1)
        tdate=r.signup_date+pd.Timedelta(days=int(d))
        if r.customer_id in AIAGENT and tdate>=AIAGENT[r.customer_id]: res=round(res*rng.uniform(0.4,0.6),1)
        if r.customer_id in COPDATE and tdate>=COPDATE[r.customer_id]: frt=round(frt/rng.uniform(1.40,1.45),1)
        sla={'Urgent':8,'High':24,'Medium':48,'Low':72}[pr]
        esc=rng.random()<lg(-3+(1.5 if pr in('Urgent','High') else 0)-0.5*r.zlat)
        reo=rng.random()<lg(-2.4-0.5*r.zlat)
        cs=int(np.clip(round(4+0.55*r.zlat-(0.8 if res>sla else 0)-(0.6 if reo else 0)+rng.normal(0,.7)),1,5)) if rng.random()<.6 else None
        T.append(dict(ticket_id=f"FW-T{tid:05d}",customer_id=r.customer_id,created_date=tdate,category=cat,priority=pr,channel=rng.choice(['Email','Chat','Phone','Portal'],p=[.4,.3,.12,.18]),first_response_hrs=frt,resolution_hrs=res,sla_target_hrs=sla,sla_breached='Yes' if res>sla else 'No',escalated='Yes' if esc else 'No',reopened='Yes' if reo else 'No',ticket_csat_1to5=cs))
T=pd.DataFrame(T).sort_values('created_date').reset_index(drop=True)
T['ticket_id']=[f"FW-T{k+1:05d}" for k in range(len(T))]
# ---------- NPS / CSAT surveys ----------
pos=['Freddy AI Agent now deflects a large share of our repetitive tickets.','Setup was quick and the team picked it up easily.','Automation rules saved our agents hours every week.','Our CSM understands our business and checks in proactively.','SLA dashboards finally give leadership visibility.','Good value for money compared with our previous tool.']
neu=['Works well for basics, but reporting needs more flexibility.','Decent product; onboarding took longer than promised.','Useful, but we are not using many of the advanced features yet.','Support is fine, but answers vary by agent.']
neg=['Integration with our CRM keeps breaking and support is slow to fix it.','Price increase at renewal was hard to justify for the value we get.','We were left on our own after go-live; adoption stalled.','Copilot suggestions are often inaccurate for our domain.','Too many escalations before issues are resolved.','The product feels complex for our small team.']
V=[];vid=0
roles={'SMB':['Support Lead','Founder / Owner','Agent'],'Mid-market':['Support Manager','Head of CX','IT Manager','Agent'],'Enterprise':['VP Customer Service','IT Service Owner','CIO Office','Team Lead']}
for r in A.itertuples():
    end=lifeend[r.customer_id]
    pts=[('Onboarding CSAT',45)]+[('Relationship NPS',d) for d in (120,300,480)]+[('QBR CSAT',d) for d in ((200,380) if r.segment!='SMB' else ())]
    for typ,d in pts:
        dt_=r.signup_date+pd.Timedelta(days=int(d+rng.integers(-10,10)))
        if dt_>end or dt_>SNAP: continue
        if rng.random()>{'SMB':.6,'Mid-market':.75,'Enterprise':.85}[r.segment]: continue
        vid+=1
        drift=-0.4 if (end<SNAP and (end-dt_).days<120) else 0
        nps=int(np.clip(round(8.0+1.5*r.zlat+drift+rng.normal(0,1.3)),0,10))
        csat=int(np.clip(round(3.9+0.7*r.zlat+drift+rng.normal(0,.6)),1,5))
        ces=int(np.clip(round(3.2-0.8*r.zlat+rng.normal(0,.8)),1,7))
        bank=pos if nps>=9 else (neu if nps>=7 else neg)
        V.append(dict(response_id=f"FW-V{vid:04d}",customer_id=r.customer_id,survey_date=dt_,survey_type=typ,respondent_role=rng.choice(roles[r.segment]),nps_0to10=nps if typ=='Relationship NPS' else None,csat_1to5=csat if typ!='Relationship NPS' else None,customer_effort_1to7=ces,verbatim_comment=rng.choice(bank) if rng.random()<.7 else ''))
V=pd.DataFrame(V)
A=A.drop(columns=['zlat'])
R2=R.set_index('customer_id')
S['status']=np.where(S.customer_id.map(R2.renewal_status)=='Churned','Churned','Active')
S['contract_end']=[ (R2.churn_date[c] if R2.renewal_status[c]=='Churned' else pd.NaT) for c in S.customer_id]
for name,df in dict(accounts=A,subscriptions=S,usage=U,tickets=T,renewals=R,surveys=V).items(): df.to_pickle(f'work/{name}.pkl')
due=R[R.renewal_status!='Renewal upcoming']
nrr=due.arr_current_usd.sum()/due.arr_at_start_usd.sum()
grr=due.apply(lambda x:min(x.arr_current_usd,x.arr_at_start_usd),axis=1).sum()/due.arr_at_start_usd.sum()
print(json.dumps(dict(seed=SEED,K=round(K,2),n_subs=len(S),n_usage=len(U),n_tix=len(T),n_surv=len(V),due=len(due),status=R.renewal_status.value_counts().to_dict(),nrr=round(nrr,3),grr=round(grr,3),arr0=int(R.arr_at_start_usd.sum()),share_5k=round((R.arr_at_start_usd>5000).mean(),2),nps=round(((V.nps_0to10>=9).sum()-(V.nps_0to10<=6).sum())/V.nps_0to10.notna().sum()*100,1),early=int(((R.churn_date-A.signup_date).dt.days<=120).sum())),default=str))
