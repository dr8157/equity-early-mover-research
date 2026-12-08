import pandas as pd,numpy as np
from eq_bt import *
x=load15(); d=pd.read_pickle('d_full.pkl'); d['mkt']=d.groupby('date').chg.transform('median')
x['rng']=x.h/x.l-1
dm=x.groupby(['sym','date']).agg(maxrng=('rng','max')).reset_index()
d=d.merge(dm,on=['sym','date'],how='left').sort_values(['sym','date'])
for N in (10,15):
    d[f'prevmax{N}']=d.groupby('sym').maxrng.transform(lambda s:s.shift(1).rolling(N,min_periods=N-3).max())
d['frng']=d.fh/d.fl-1
d['big10']=d.frng>d.prevmax10; d['big15']=d.frng>d.prevmax15
a=x[x.tm>='09:30'].groupby(['sym','date']).agg(hi=('h','max'),close=('c','last')).reset_index()
q=d.merge(a,on=['sym','date']); q=q[q.pc.notna()&(q.dgap<=6)&(q.gap.abs()<0.2)]
q['hi_ret']=q.hi/q.fc-1; q['cl_ret']=q.close/q.fc-1; q['up']=q.chg>0.02
q['yr']=q.date.dt.year
print('all days',len(q),'| first candle biggest of last 10d:',round(100*q.big10.mean(),1),'%, 15d:',round(100*q.big15.mean(),1),'%')
def show(m,label):
    s=q[m]; print(f'{label}: n={len(s)}  mean close ret {100*s.cl_ret.mean():+.2f}%  reach+4% {100*(s.hi_ret>=.04).mean():.1f}%  +6% {100*(s.hi_ret>=.06).mean():.1f}%  +10% {100*(s.hi_ret>=.10).mean():.1f}%  +19%(vs pc) {100*(s.hi/s.pc-1>=.19).mean():.2f}%')
for yr in (2024,2025,2026):
    print('YEAR',yr); y=q.yr==yr
    show(y&(q.chg>0.02),' base: up>2% at 9:30')
    show(y&q.big10&(q.chg>0.02),' + biggest first candle (10d)')
    show(y&q.big15&(q.chg>0.02)&(q.rv>=2),' + biggest (15d) + vol>=2x')
    show(y&q.big15&(q.chg>0.02)&(q.rv>=3),' + biggest (15d) + vol>=3x')
    show(y&q.big15&(q.chg>0.04)&(q.rv>=3),' + biggest (15d) + vol>=3x + chg>4%')
# trade: buy at 9:30 close, stop 2%, target 4%/6%/trail, exit 15:15, costs
X=x.merge(q[q.big15&(q.chg>0.02)&(q.rv>=2)][['sym','date','fc']],on=['sym','date']); X=X[X.tm>='09:30'].sort_values(['sym','date','ts'])
rows={k:g[['tm','o','h','l','c']].values for k,g in X.groupby(['sym','date'])}
res=[]
for (s,dt_),A in rows.items():
    ent=A[0,1]*1.0003  # next candle open after 9:30 signal
    out={}
    for nm,(st,tg) in {'stop2 tgt4':(0.02,0.04),'stop2 tgt6':(0.02,0.06),'stop3 tgt8':(0.03,0.08)}.items():
        stop=ent*(1-st); tgt=ent*(1+tg); r=None
        for tm,o,h,l,c in A:
            if o<=stop: r=o;break
            if l<=stop: r=stop;break
            if h>=tgt: r=tgt;break
            if tm>='15:15': r=c;break
        r=A[-1,4] if r is None else r; out[nm]=r*0.9997/ent-1-0.00065
    out.update(sym=s,date=dt_); res.append(out)
R=pd.DataFrame(res); R['yr']=R.date.dt.year
for nm in ('stop2 tgt4','stop2 tgt6','stop3 tgt8'):
    for yr in (2024,2025,2026):
        r=R[R.yr==yr][nm]; print(f'TRADE {nm} {yr}: n={len(r)} win={100*(r>0).mean():.0f}% avg net {100*r.mean():+.2f}% sum {100*r.sum():.0f}%')
