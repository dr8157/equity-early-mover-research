import pandas as pd,numpy as np
from eq_bt import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl')
DEV=pd.Timestamp('2026-07-01'); dd=d[d.date<DEV]; xx=x[x.date<DEV]
B=dict(rv=3,gap_max=0.03,chg_lo=0.02,chg_hi=0.06,peer=True,stop=0.02,target=0.04,overhead=0.02,skip_redvol=True)
V=[('V17 market up (>0.3%) at 9:30',dict(mkt_min=0.003)),
('V18 market up + prev-day surge>=2',dict(mkt_min=0.003,prevsurge=2)),
('V19 peers>+0.5%',dict(peer_min=0.005)),
('V20 structure stop (1st-candle low, cap 2%), tgt 2R',dict(struct=True,rmult=2)),
('V21 structure stop, tgt 3R',dict(struct=True,rmult=3)),
('V22 struct stop, tgt 4% + BE at +2%',dict(struct=True,be_at=0.02)),
('V23 fixed 2% stop, BE at +2%, tgt 6%',dict(be_at=0.02,target=0.06)),
('V24 fixed 2%, trail 1.5% from high, no target',dict(trail=0.015,target=0.5)),
('V25 fixed 2%, tgt 5%, exit 13:30',dict(target=0.05,tmax='13:30')),
('V26 fixed 2%, tgt 5%, exit 11:30',dict(target=0.05,tmax='11:30')),
('V27 rv>=5 + market up + prev-day surge>=2',dict(rv=5,mkt_min=0.003,prevsurge=2)),
('V28 market up, struct stop, trail 1.5%',dict(mkt_min=0.003,struct=True,trail=0.015,target=0.5)),
]
TR={}
for name,ov in V:
    p=dict(B,**ov); t=run(xx,dd,p); TR[name]=t; print(summ(t,name),flush=True)
pd.to_pickle(TR,'/tmp/gr/work/tr_iter2.pkl')
