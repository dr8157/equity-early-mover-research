import pandas as pd,numpy as np
from eq_bt import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl'); d['mkt']=d.groupby('date').chg.transform('median')
DEV=pd.Timestamp('2026-07-01'); dd=d[d.date<DEV].copy(); xx=x[x.date<DEV]
a=xx[xx.tm>='09:30'].groupby(['sym','date']).agg(hi=('h','max'),close=('c','last')).reset_index()
q=dd[(dd.rv>=3)&(dd.gap.abs()<0.03)&(dd.chg>=0.02)&(dd.chg<=0.06)&dd.pc.notna()&(dd.dgap<=6)].merge(a,on=['sym','date'])
q['entry']=q.fc; q['hi_ret']=q.hi/q.entry-1; q['cl_ret']=q.close/q.entry-1
print('candidates',len(q))
for th in (.04,.06,.10,.15,.20): print(f'  reach +{int(th*100)}% after 9:30 close: {100*(q.hi_ret>=th).mean():.1f}%')
print('  day close >= +4%:',round(100*(q.cl_ret>=.04).mean(),1),'%  mean close ret',round(100*q.cl_ret.mean(),2),'%  median',round(100*q.cl_ret.median(),2))
q['big']=(q.hi_ret>=.10)
def grp(col,bins,lab=None):
    c=pd.cut(q[col],bins); g=q.groupby(c,observed=True).agg(n=('big','size'),big10=('big','mean'),cl=('cl_ret','mean'),reach6=('hi_ret',lambda s:(s>=.06).mean()))
    print(col); print(g.round(3).to_string())
grp('rv',[3,5,8,15,1e9]); grp('prev_dayvol_ratio',[0,1,2,3,6,1e9]); grp('mkt',[-1,-0.005,0,0.003,0.006,1]); grp('peer',[-1,0,0.003,0.008,1]); grp('prev_ret',[-1,-0.02,0,0.03,0.1,1]); grp('gap',[-0.03,0,0.01,0.02,0.03]); grp('fc',[0,50,100,300,1000,1e6])
q['prev_circ']=q.prev_ret>=0.09
print(q.groupby('prev_circ').agg(n=('big','size'),big10=('big','mean'),cl=('cl_ret','mean')).round(3))
q.to_pickle('/tmp/gr/work/cands.pkl')
