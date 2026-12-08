import pandas as pd,numpy as np
from eq_lib import *
x=load15(); ev=pd.read_pickle('evfeat.pkl')
FWD={}
SL=0.001; FEE=0.00065
X=x.merge(ev[['sym','date','pc']].rename(columns={'pc':'pcx'}),on=['sym','date'])
X=X[X.tm>='10:30'].sort_values(['sym','date','ts'])
rows={}
for (s,dt_),g in X.groupby(['sym','date']):
    rows[(s,dt_)]=g[['tm','o','h','l','c']].values
def sim(r,design):
    ent=r.last_c*(1+SL); cap=r.pc*1.195          # circuit approx
    if r.hi1030>=0.19: return np.nan                # already at the circuit: not buyable
    A=rows.get((r.sym,r.date)); 
    if A is None or len(A)==0: return np.nan
    stop=ent*(1-design['stop']); hi=ent; res=None
    for tm,o,h,l,c in A:
        if o<=stop: res=o; break
        if l<=stop: res=stop; break
        hi=max(hi,h)
        if design.get('trail') and hi>=ent*(1+design.get('trail_start',0.03)): stop=max(stop,hi*(1-design['trail']))
        if design.get('tgt') and h>=ent*(1+design['tgt']): res=ent*(1+design['tgt']); break
        if h>=cap: res=cap; break
        if tm>='15:15': res=c; break
    if res is None: res=A[-1][4]
    return (res*(1-SL)/ent-1)-FEE
D={'F stop3% tgt5%':dict(stop=0.03,tgt=0.05),'G stop3% tgt8%':dict(stop=0.03,tgt=0.08),'H stop2% tgt4%':dict(stop=0.02,tgt=0.04),'A stop3% tgt circuit':dict(stop=0.03),'B stop4% tgt circuit':dict(stop=0.04),'C stop3% tgt+6%':dict(stop=0.03,tgt=0.06),'D stop3% trail3% after +3%':dict(stop=0.03,trail=0.03,trail_start=0.03),'E stop2% tgt circuit':dict(stop=0.02)}
for k,dsg in D.items(): ev['net_'+k[0]]=[sim(r,dsg) for r in ev.itertuples()]
fm=[]
for r in ev.itertuples():
    A=rows.get((r.sym,r.date)); ent=r.last_c
    fm.append((A[:,2].max()/ent-1, (A[:,4][-1]/ent-1)) if A is not None and len(A) else (np.nan,np.nan))
ev['fwd_mfe']=[a for a,b in fm]; ev['fwd_ret']=[b for a,b in fm]
ev.to_pickle('evtrade.pkl'); print(ev[[c for c in ev.columns if c.startswith('net_')]].describe().T[['count','mean','50%']])
