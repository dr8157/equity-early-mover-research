import sys,pandas as pd
from eq_bt import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_partial.pkl') if len(sys.argv)<2 else pd.read_pickle(sys.argv[1])
DEV=pd.Timestamp('2026-07-01')
dd=d[d.date<DEV]; xx=x[x.date<DEV]
base=dict(rv=3,gap_max=0.03,chg_lo=0.02,chg_hi=0.06,peer=True,stop=0.02,target=0.04,overhead=0.02,skip_redvol=True)
t=run(xx,dd,base); print(summ(t,'V1 dev')); print(t.groupby(t.date.dt.year).apply(lambda g:summ(g,'  yr')).to_string()); print(t.why.value_counts().to_dict())
print('MFE reaching +4%:',round(100*(t.mfe>=.04).mean()),'% +5%:',round(100*(t.mfe>=.05).mean()),'% +10%:',round(100*(t.mfe>=.10).mean()),'%')
t.to_pickle('/tmp/gr/work/t_v1.pkl')
# base rates: same price filters, no volume / peer filter; buy 9:30 close -> 15:15 close, and no-trigger version
b=dd[(dd.gap.abs()<0.03)&(dd.chg>=0.02)&(dd.chg<=0.06)&dd.pc.notna()&(dd.dgap<=6)]
print('filters without volume/peer: days',len(b),' with rv>=3:',int((b.rv>=3).sum()),' +peer>0:',int(((b.rv>=3)&(b.peer>0)).sum()))
