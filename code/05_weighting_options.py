import pandas as pd, numpy as np
D=pd.read_pickle('work/step45.pkl')
COMP=['value_realisation','adoption','support_health','relationship']
OPT={'A. Balanced':[25,25,25,25],'B. Outcome-led':[35,20,15,30],'C. Early-warning':[20,35,25,20]}
CUTS=[(70,50),(75,55)]
def auc(score,bad):
    s=score[~bad]; b=score[bad]
    return np.mean([(x<y)+0.5*(x==y) for x in b for y in s])
# leakage-free version for back-test: adoption = breadth only (seat activation is 0 after churn), relationship without renewal outcome
V=D.copy(); V['adoption']=V.breadth*100; V['relationship']=V.relationship_no_renewal
act=D[D.active]
rows=[]
for k,w in OPT.items():
    w=np.array(w)/100
    D[k]=D[COMP].values@w  # unrounded, so zone cut-offs match the dashboard exactly
    bt=V[COMP].values@w
    a_=auc(pd.Series(bt),pd.Series(~D.active.values))
    for g,rd in CUTS:
        sc=D.loc[D.active,k]
        rows.append(dict(option=k,weights='/'.join(map(str,OPT[k])),cutoffs=f'green>={g}, red<{rd}',green=(sc>=g).sum(),yellow=((sc<g)&(sc>=rd)).sum(),red=(sc<rd).sum(),backtest_auc=round(a_,2),churned_avg=round(bt[~D.active.values].mean(),1),retained_avg=round(bt[D.active.values].mean(),1)))
R=pd.DataFrame(rows); print(R.to_string(index=False))
for k in OPT:
    sc=D[D.active]
    print(k,'red by segment', sc[sc[k]<50].segment.value_counts().to_dict(),'ARR in red $',int(sc[sc[k]<50].arr_current_usd.sum()))
D.to_pickle('work/step45.pkl'); R.to_pickle('work/options.pkl')
# overlap: customers whose zone changes across options (70/50)
z=pd.DataFrame({k:pd.cut(D.loc[D.active,k],[-1,49.999,69.999,101],labels=['Red','Yellow','Green']) for k in OPT})
print('customers whose zone differs between options:',(z.nunique(axis=1)>1).sum())
print(D.loc[D.active].sort_values('A. Balanced').head(8)[['customer_id','segment','arr_current_usd']+COMP+list(OPT)].to_string(index=False))
