import sys,pandas as pd,numpy as np,json
from eq_bt import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl')
d['mkt']=d.groupby('date').chg.transform('median')
DEV=pd.Timestamp('2026-07-01'); dd=d[d.date<DEV]; xx=x[x.date<DEV]
B=dict(rv=3,gap_max=0.03,chg_lo=0.02,chg_hi=0.06,peer=True,stop=0.02,target=0.04,overhead=0.02,skip_redvol=True)
V=[('V1 base',{}),
('V2 H1 prev-day surge>=2x',dict(prevsurge=2)),
('V3 H1 prev-day surge>=3x',dict(prevsurge=3)),
('V4 no peer filter',dict(peer=False)),
('V5 no red-vol skip',dict(skip_redvol=False)),
('V6 no overhead skip',dict(overhead=None)),
('V7 H4 gap<1%',dict(gap_max=0.01)),
('V8 H4 chg 3-5%',dict(chg_lo=0.03,chg_hi=0.05)),
('V9 rv>=5',dict(rv=5)),
('V10 rv>=8',dict(rv=8)),
('V11 target 3%',dict(target=0.03)),
('V12 target 6%',dict(target=0.06)),
('V13 stop 1.5% tgt 4%',dict(stop=0.015)),
('V14 entry until 10:15',dict(last_entry='10:00')),
('V15 entry until 9:45 only',dict(last_entry='09:30')),
('V16 prev-day ret<=0 (fresh)',dict(prev_ret_max=0.0)),
]
rows=[];TR={}
for name,ov in V:
    p=dict(B,**ov); t=run(xx,dd,p); TR[name]=t; print(summ(t,name),flush=True)
pd.to_pickle(TR,'/tmp/gr/work/tr_iter1.pkl')
