import pandas as pd,numpy as np
from eq_lib import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl')
x=x.merge(d[['sym','date','pc']],on=['sym','date']); x=x[x.pc.notna()]
x['hr']=x.h/x.pc-1
g=x.groupby(['sym','date'])
early=x[x.tm<='10:15'].groupby(['sym','date']).agg(hi1030=('hr','max'),c1030=('c','last')).reset_index()
day=g.agg(dayhi=('hr','max'),dayc=('c','last'),pc=('pc','first')).reset_index(); day['dayhi']=day.dayhi; day['dayclose']=day.dayc/day.pc-1
# when did high first reach thresholds
ev=day.merge(early,on=['sym','date']); ev['c1030r']=ev.c1030/ev.pc-1
ev=ev.merge(d[['sym','date','gap','dgap']],on=['sym','date'])
ev=ev[(ev.dgap<=6)&(ev.gap.abs()<0.2)]
ev['yr']=ev.date.dt.year
print('sym-days',len(ev))
for y in (2024,2025,2026):
    e=ev[ev.yr==y]; print(y,'days',len(e),'| day high>=+10%:',(e.dayhi>=.10).sum(),' >=+15%:',(e.dayhi>=.15).sum(),' >=+19%:',(e.dayhi>=.19).sum())
for th in (0.03,0.04):
    p=ev[ev.hi1030>=th]
    print(f'touched >= +{int(th*100)}% by 10:30:')
    for y in (2024,2025,2026):
        e=p[p.yr==y]; print('  ',y,'n',len(e),' reach 10%:',(e.dayhi>=.10).sum(),f'({100*(e.dayhi>=.10).mean():.1f}%)',' 15%:',(e.dayhi>=.15).sum(),f'({100*(e.dayhi>=.15).mean():.1f}%)',' 19%+:',(e.dayhi>=.19).sum(),f'({100*(e.dayhi>=.19).mean():.2f}%)',' | price at 10:30 med',round(100*e.c1030r.median(),1),'% close med',round(100*e.dayclose.median(),1),'%')
ev.to_pickle('/tmp/gr/work/ev.pkl')
