"""Health-score improvement model: re-scores each at-risk customer with the student's recovery targets (Step 6),
holding every other input at today's value. Same component formulas as 04_onboarding_health.py."""
import pandas as pd, numpy as np, json
D=pd.read_pickle('/home/claude/step45/step45.pkl').set_index('customer_id')
escmax=D.esc_rate.max()
def comps(r,seat=None,breach=None,nps=None,vr_override=None):
    seat=r.seat_activation if seat is None else seat
    br_post=(1-r.sla_attainment) if breach is None else breach
    br_all=r.breach_rate if breach is None else breach
    vr=0.6*(1-br_post)*100+0.4*r.vr_speed if vr_override is None else vr_override
    ad=100*(0.5*seat+0.5*r.breadth)
    pct=D.tickets_per10_month.rank(pct=True)[r.name]
    sh=100*(1-(0.4*pct+0.2*r.esc_rate/escmax+0.25*br_all+0.15*r.reopen_rate))
    n=r.nps_score if nps is None else nps*10
    parts=[(n,.4),(r.csat_score,.35),(r.renewal_score,.25)]
    parts=[(x,w) for x,w in parts if pd.notna(x)]
    rel=sum(x*w for x,w in parts)/sum(w for _,w in parts)
    v=[vr,ad,sh,rel]; return [round(x,1) for x in v]+[round(np.mean(v),1)]
T={'FW-C100':dict(seat=.55,breach=.15),'FW-C091':dict(seat=.65,breach=.15,nps=7),'FW-C051':dict(breach=.20,vr_override=40),'FW-C017':dict(seat=.55,breach=.25)}
out=[]
for cid,t in T.items():
    r=D.loc[cid]; now=comps(r); after=comps(r,**t)
    out.append(dict(id=cid,name=r.company_name,seg=r.segment,arr=int(r.arr_current_usd),now=now,after=after,targets=t))
    print(cid,now,'->',after)
json.dump(out,open('improvement.json','w'),indent=1)
