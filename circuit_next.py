import pandas as pd, numpy as np, sys
sys.path.insert(0,'/tmp/gr/work'); from eq_lib import load15
x=load15(); x=x[(x.tm>='09:15')&(x.tm<='15:15')].sort_values(['sym','ts'])
g=x.groupby(['sym','date'])
day=g.agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'),n=('c','size'),lastl=('l','last'),lasth=('h','last')).reset_index().sort_values(['sym','date'])
day['pc']=day.groupby('sym').c.shift(1); day['pdate']=day.groupby('sym').date.shift(1)
day['nopen']=day.groupby('sym').o.shift(-1); day['ndate']=day.groupby('sym').date.shift(-1); day['nclose']=day.groupby('sym').c.shift(-1)
day['ret']=day.c/day.pc-1; day['hi']=day.h/day.pc-1
start=pd.Timestamp('2025-12-08')
q=day[(day.date>=start)&day.pc.notna()&((day.date-day.pdate).dt.days<=6)].copy()
q['at_high']=q.c>=q.h*0.999
cand=q[(q.ret>=0.095)&q.at_high][['sym','date']]
xx=x.merge(cand,on=['sym','date'])
def dip(gr):
    gr=gr.sort_values('ts'); H=gr.h.max(); first=int(np.argmax(gr.h.values>=H*0.999)); return 1-gr.l.values[first:].min()/H
md=xx.groupby(['sym','date']).apply(dip).rename('maxdip').reset_index(); q=q.merge(md,on=['sym','date'],how='left')
cases={'20% band: closed >= +19.5% and at the day high':q[(q.ret>=0.195)&q.at_high],
       '  of which locked (never fell >2% from the high after touching it)':q[(q.ret>=0.195)&q.at_high&(q.maxdip<=0.02)],
       'any band: closed >= +9.5% and at the day high (10%/20% mixed)':q[(q.ret>=0.095)&q.at_high],
       'closed +9.5% to +10.5% at the high (mostly 10%-band stocks)':q[(q.ret>=0.095)&(q.ret<0.105)&q.at_high]}
bins=[-1,0,0.02,0.05,0.10,10]; lab=['< 0%','0 to 2%','2 to 5%','5 to 10%','10 to 20%+']
print('window: circuit days',q.date.min().date(),'to',q.date.max().date(),'| next-day data to',day.ndate.max().date())
for name,c in cases.items():
    all_n=len(c); c=c[c.nopen.notna()&((c.ndate-c.date).dt.days<=6)].copy(); c['gap']=c.nopen/c.c-1; c['d2']=c.nclose/c.nopen-1
    print(f'\n== {name}: {all_n} events, {len(c)} with a next trading day, {c.sym.nunique()} stocks, {c.date.nunique()} days')
    b=pd.cut(c.gap,bins,labels=lab,right=False)
    t=pd.DataFrame({'n':b.value_counts().reindex(lab),}); t['%']=(100*t.n/len(c)).round(1)
    t['next-day open->close median %']=[round(100*c[b==l].d2.median(),2) for l in lab]; t['open->close mean %']=[round(100*c[b==l].d2.mean(),2) for l in lab]
    print(t.to_string()); print(f"gap-up median {100*c.gap.median():+.2f}%  mean {100*c.gap.mean():+.2f}%  | opened at/near next upper circuit (>=+19%): {(c.gap>=0.19).sum()} ({100*(c.gap>=0.19).mean():.1f}%) | opened above prev close: {100*(c.gap>0).mean():.0f}%")
q2=cases[list(cases)[0]]; q2=q2[q2.nopen.notna()].copy(); q2['gap']=q2.nopen/q2.c-1
q2.sort_values('date')[['sym','date','ret','gap','nclose']].assign(d2=lambda z:z.nclose/(z.gap*0+1)).to_csv('/tmp/gr/work/circuit_events.csv',index=False)
tmp=cases[list(cases)[0]]; tmp=tmp[tmp.nopen.notna()]; print('\nby half-year:'); 
tmp=tmp.assign(gap=tmp.nopen/tmp.c-1,h=np.where(tmp.date<'2026-06-08','Dec25-Jun26','Jun26-Dec26'))
for h,gg in tmp.groupby('h'): print(h,len(gg),'median gap %.2f%%'%(100*gg.gap.median()),'| <0:%.0f%% 0-2:%.0f%% 2-5:%.0f%% 5-10:%.0f%% 10+:%.0f%%'%tuple(100*np.histogram(gg.gap,bins=[-9,0,0.02,0.05,0.10,9])[0]/len(gg)))
