"""Step 4: Onboarding Effectiveness Index (OEI). Equal weights (25% each), student decision 31 Dec 2026."""
import pandas as pd, numpy as np
D=pd.read_pickle('work/step45.pkl')
D['oei_ttfv']=D.vr_speed.round(1)
D['oei_adoption']=(D.adoption_90d_pct*100).round(1)
fr=0.5*D.tickets_90d_per10agents.rank(pct=True)+0.25*D.high_urgent_share_90d.fillna(0)+0.25*D.sla_breach_rate_90d.fillna(0)
D['oei_friction']=(100*(1-fr)).clip(0,100).round(1)
D['oei_churn']=np.where(D.early_churn,0,100)
W={'oei_ttfv':.25,'oei_adoption':.25,'oei_friction':.25,'oei_churn':.25}
D['OEI']=sum(D[k]*w for k,w in W.items()).round(1)
D['OEI_band']=pd.cut(D.OEI,[-1,49.999,69.999,101],labels=['Ineffective (<50)','Needs attention (50-69)','Effective (70+)'])
D.to_pickle('work/step45.pkl')
seg=D.groupby('segment').agg(customers=('customer_id','count'),median_ttfv=('ttfv_days','median'),adoption_90d=('adoption_90d_pct','mean'),tickets_90d_per10=('tickets_90d_per10agents','median'),high_urgent=('high_urgent_share_90d','mean'),sla_breach_90d=('sla_breach_rate_90d','mean'),early_churn=('early_churn','mean'),OEI=('OEI','mean'))
print(seg.round(3)); print(pd.crosstab(D.segment,D.OEI_band))
print(D.groupby('renewal_status').OEI.mean().round(1))
print('corr OEI vs health A',D[['OEI','A. Balanced']].corr().iloc[0,1].round(2))
print(D.sort_values('OEI').head(8)[['customer_id','segment','ttfv_days','adoption_90d_pct','tickets_90d','early_churn','OEI','renewal_status']].to_string(index=False))
print('book OEI',D.OEI.mean().round(1),'early churn rate',D.early_churn.mean())
