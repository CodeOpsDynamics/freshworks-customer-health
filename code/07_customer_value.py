"""Step 3: Customer value. Logic, fields, weights and directions are the student's own
(Step3_Customer_Value_Worksheet_Completed.xlsx, done without AI). This script only does the arithmetic as specified:
min-max normalise each field to 0-1 across the 100 customers, invert Lower = better fields, weighted average,
missing values handled by re-weighting the remaining fields (student's rule)."""
import pandas as pd, numpy as np, sys
M=pd.read_excel(sys.argv[1] if len(sys.argv)>1 else '../data/Freshworks_CS_Master_Dataset.xlsx',sheet_name='Master')
SPEC={'expected_value':{'arr_at_start_usd':(.35,1),'features_available':(.25,1),'agents_licensed':(.20,1),'copilot_seats':(.20,1)},
 'experienced_value':{'features_used_to_date':(.25,1),'active_users_last_30d':(.25,1),'days_signup_to_go_live':(.15,-1),'sla_breach_rate':(.15,-1),'avg_ticket_csat_1to5':(.20,1)},
 'relationship_value':{'latest_nps_score_0to10':(.30,1),'avg_survey_csat_1to5':(.20,1),'avg_customer_effort_1to7':(.20,-1),'arr_current_usd':(.30,1)}}
out=M[['customer_id','company_name','segment','renewal_status']].copy()
for vt,fields in SPEC.items():
    num=pd.Series(0.0,index=M.index); den=pd.Series(0.0,index=M.index)
    for f,(w,d) in fields.items():
        x=pd.to_numeric(M[f],errors='coerce')
        n=(x-x.min())/(x.max()-x.min())
        if d<0: n=1-n
        out[f+'_norm']=n.round(3)
        num+=n.fillna(0)*w; den+=n.notna()*w
    out[vt]=(num/den*100).round(1)
    out[vt+'_weight_used']=den.round(2)
out.to_excel('Step3_Customer_Value_Table.xlsx',index=False)
print(out[['expected_value','experienced_value','relationship_value']].describe().round(1))
print(out.groupby('segment')[['expected_value','experienced_value','relationship_value']].mean().round(1))
print(out.groupby('renewal_status')[['expected_value','experienced_value','relationship_value']].mean().round(1))
print('rows with re-weighting:',{vt:int((out[vt+'_weight_used']<0.999).sum()) for vt in SPEC})
for vt in SPEC:
    r2=out.groupby('segment')[vt].transform('mean'); print(vt,'share of variance explained by segment', round(1-((out[vt]-r2)**2).sum()/((out[vt]-out[vt].mean())**2).sum(),2))
