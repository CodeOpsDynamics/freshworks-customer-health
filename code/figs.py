import json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888','axes.labelcolor':'#333','xtick.color':'#444','ytick.color':'#444'})
D=json.load(open('/home/claude/freshworks-customer-health/data/dashboard_data.json')); C=D['c']; A=D['agg']
SEG=['SMB','Mid-market','Enterprise']; SC={'SMB':'#0B2B5C','Mid-market':'#C9A227','Enterprise':'#8B4513'}
G,Yw,R='#0aac23','#fbb315','#dc3c3d'
act=[c for c in C if c['active']]
for c in act: c['h']=np.mean([c['vr'],c['ad'],c['sh'],c['rel']]); c['z']='G' if c['h']>=70 else ('R' if c['h']<50 else 'Y')
print('zones',{z:sum(c['z']==z for c in act) for z in 'GYR'})
def save(f,n): f.savefig(f'fig/{n}.png',dpi=220,bbox_inches='tight'); plt.close(f)
def bar_nrr(ax):
    v=[A['nrr'][s] for s in SEG]; b=ax.bar(SEG,v,color=[SC[s] for s in SEG],width=.55)
    ax.axhline(100,color='#999',lw=1,ls=':'); ax.axhline(A['nrr_book'],color='#333',lw=1,ls='--')
    ax.text(2.42,A['nrr_book']+2,f"Book {A['nrr_book']}%",ha='right',fontsize=8); ax.text(0.5,101.5,'100%',ha='center',fontsize=7,color='#777')
    for r,x in zip(b,v): ax.text(r.get_x()+r.get_width()/2,x-9,f'{x}%',ha='center',color='white',fontweight='bold',fontsize=9)
    ax.set_ylim(0,140); ax.set_ylabel('Net revenue retention (%)'); ax.set_title('NRR by segment',loc='center',fontweight='bold',color='#0B2B5C')
def zones(ax):
    for i,s in enumerate(SEG):
        L=0
        for z,col in zip('GYR',[G,Yw,R]):
            n=sum(1 for c in act if c['seg']==s and c['z']==z)
            ax.barh(i,n,left=L,color=col,height=.55,edgecolor='white',lw=1.5)
            if n: ax.text(L+n/2,i,str(n),ha='center',va='center',fontsize=8,color='white' if z!='Y' else '#333',fontweight='bold')
            L+=n
    ax.set_yticks(range(3)); ax.set_yticklabels(SEG); ax.invert_yaxis(); ax.set_xlabel('Active customers')
    ax.set_title('Health zones by segment (Option A, 70/50)',loc='center',fontweight='bold',color='#0B2B5C')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=G,label='Green ≥70'),Patch(color=Yw,label='Yellow 50–69'),Patch(color=R,label='Red <50')],fontsize=7,frameon=False,loc='lower right')
def oei(ax):
    order=['Churned','Contracted','Renewed','Renewal upcoming','Expanded']; v=[A['oei_ren'][k] for k in order]
    cols=[R if x<50 else '#0B2B5C' for x in v]
    b=ax.bar([o.replace('Renewal upcoming','Upcoming') for o in order],v,color=cols,width=.55)
    for r,x in zip(b,v): ax.text(r.get_x()+r.get_width()/2,x+2,f'{x}',ha='center',fontsize=8)
    ax.set_ylim(0,100); ax.set_ylabel('Avg onboarding index'); ax.set_title('Onboarding index by renewal outcome',loc='center',fontweight='bold',color='#0B2B5C')
def value(ax):
    w=.25
    for k,(key,lab) in enumerate([('ev','Expected'),('xv','Experienced'),('rv','Relationship')]):
        v=[np.mean([c[key] for c in C if c['seg']==s and c[key]==c[key]]) for s in SEG]
        b=ax.bar(np.arange(3)+(k-1)*w,v,w*0.92,color=['#C9A227','#8B4513','#0B2B5C'][k],label=lab)
        for r,x in zip(b,v): ax.text(r.get_x()+r.get_width()/2,x+1.5,f'{x:.0f}',ha='center',fontsize=7)
    ax.set_xticks(range(3)); ax.set_xticklabels(SEG); ax.set_ylim(0,80); ax.set_ylabel('Value score (0–100)')
    ax.legend(fontsize=7,frameon=False,ncol=3,loc='upper left'); ax.set_title('Customer value by segment (Step 3, no AI)',loc='center',fontweight='bold',color='#0B2B5C')
f,ax=plt.subplots(2,2,figsize=(9.2,5.6)); bar_nrr(ax[0,0]); zones(ax[0,1]); oei(ax[1,0]); value(ax[1,1]); f.tight_layout(h_pad=2); save(f,'panel')
for fn,n in [(bar_nrr,'nrr'),(zones,'zones'),(oei,'oei'),(value,'value')]:
    f,a=plt.subplots(figsize=(6,3.2)); fn(a); save(f,n)
# tickets
f,ax=plt.subplots(figsize=(6.5,3.4)); lab=A['cats']['labels']; y=np.arange(len(lab)); h=.26
for k,s in enumerate(SEG):
    ax.barh(y+(k-1)*h,A['cats'][s],h*.9,color=SC[s],label=s)
ax.set_yticks(y); ax.set_yticklabels(lab); ax.invert_yaxis(); ax.set_xlabel('Tickets'); ax.legend(frameon=False,fontsize=8)
ax.set_title('Support tickets by category and segment (n = 885)',loc='center',fontweight='bold',color='#0B2B5C'); save(f,'tickets')
# scatter
f,ax=plt.subplots(figsize=(6.5,3.6))
for z,col,lab in [('G',G,'Green'),('Y',Yw,'Yellow'),('R',R,'Red')]:
    p=[c for c in act if c['z']==z]; ax.scatter([c['arr'] for c in p],[c['h'] for c in p],s=34,color=col,edgecolor='white',lw=1,label=lab,zorder=3)
ax.set_xscale('log'); ax.axhline(70,color='#aaa',ls=':',lw=1); ax.axhline(50,color='#aaa',ls=':',lw=1)
for cid in ['FW-C100','FW-C091','FW-C051','FW-C017','FW-C096']:
    c=next(x for x in act if x['id']==cid); ax.annotate(cid.replace('FW-',''),(c['arr'],c['h']),xytext=(5,4),textcoords='offset points',fontsize=7)
ax.set_xlabel('Current ARR (USD, log scale)'); ax.set_ylabel('Health score'); ax.legend(frameon=False,fontsize=8,loc='lower right')
ax.set_title('Health score vs ARR, 92 active customers',loc='center',fontweight='bold',color='#0B2B5C'); save(f,'scatter')
# improvement
I=json.load(open('improvement.json')); f,ax=plt.subplots(figsize=(6.6,2.7))
ax.axvspan(0,50,color=R,alpha=.07); ax.axvspan(50,70,color=Yw,alpha=.10); ax.axvspan(70,100,color=G,alpha=.07)
for i,r in enumerate(I):
    a,b=r['now'][4],r['after'][4]; ax.plot([a,b],[i,i],color='#555',lw=2,zorder=2)
    ax.scatter([a],[i],s=60,color='white',edgecolor='#555',lw=1.5,zorder=3); ax.scatter([b],[i],s=60,color='#0B2B5C',zorder=3)
    ax.text(a-1.2,i,f'{a:.0f}',ha='right',va='center',fontsize=8); ax.text(b+1.2,i,f'{b:.0f}',ha='left',va='center',fontsize=8,fontweight='bold')
ax.scatter([93],[4],s=60,color=G,zorder=3); ax.text(91.8,4,'93',ha='right',va='center',fontsize=8)
ax.set_yticks(range(5)); ax.set_yticklabels([f"{r['id'][3:]} {r['name'].split()[0]} ({r['seg'][:3]})" for r in I]+['C096 Granite (Ent) – green, sustain'])
ax.invert_yaxis(); ax.set_xlim(25,100); ax.set_xlabel('Health score   (○ now   ● if my recovery targets are met)')
ax.set_title('Health-score improvement model',loc='center',fontweight='bold',color='#0B2B5C'); save(f,'improve')

# CSAT/NPS by zone
def npsv(xs):
    xs=[x for x in xs if x==x and x is not None]
    return 100*(sum(x>=9 for x in xs)-sum(x<=6 for x in xs))/len(xs), len(xs)
f,ax=plt.subplots(1,2,figsize=(6.8,2.6))
zs=[('G','Green',G),('Y','Yellow',Yw),('R','Red',R)]
nv=[npsv([c['nps'] for c in act if c['z']==z]) for z,_,_ in zs]
b=ax[0].bar([l for _,l,_ in zs],[v for v,_ in nv],color=[c for *_,c in zs],width=.55)
for r,(v,n) in zip(b,nv): ax[0].text(r.get_x()+r.get_width()/2,v+3 if v>=0 else v-22,f'{v:+.0f}\nn={n}',ha='center',fontsize=7)
ax[0].axhline(0,color='#888',lw=.8); ax[0].set_ylim(-115,100); ax[0].set_title('NPS by health zone',fontweight='bold',color='#0B2B5C')
cv=[np.nanmean([c['csat'] for c in act if c['z']==z and c['csat'] is not None and c['csat']==c['csat']]) for z,_,_ in zs]
b=ax[1].bar([l for _,l,_ in zs],cv,color=[c for *_,c in zs],width=.55)
for r,v in zip(b,cv): ax[1].text(r.get_x()+r.get_width()/2,v+2,f'{v:.0f}',ha='center',fontsize=8)
ax[1].set_ylim(0,100); ax[1].set_title('Avg CSAT (0–100) by health zone',fontweight='bold',color='#0B2B5C')
f.tight_layout(); save(f,'csatnps')
print('nps',nv,'csat',cv)
