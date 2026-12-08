"""Pullback-entry variants. Event = stock whose running high reached +3% vs previous close by the 10:15 candle (known at 10:30).
Entry only AFTER the spike candle, never on a candle already in the past (no look-ahead). Costs: 0.03% slippage each way + 0.065% fees.
Pre-registered grid: 3 entries x 2 exits x 2 filters = 12 tests + 2 controls."""
import numpy as np, pandas as pd, sys, itertools
sys.path.insert(0,'/tmp/gr/work')
from eq_lib import load15
SLIP=0.0003; FEE=0.00065; DEV=pd.Timestamp('2026-07-01'); EXCL=(pd.Timestamp('2026-12-01'),pd.Timestamp('2026-12-07'))
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl')
d=d[d.pc.notna()&(d.dgap<=6)&(d.gap.abs()<0.2)][['sym','date','pc','rv']]
x=x.merge(d,on=['sym','date']); x=x[~((x.date>=EXCL[0])&(x.date<=EXCL[1]))]
rows=[]
for (s,dt_),g in x.groupby(['sym','date'],sort=False):
    g=g.sort_values('ts'); tm=g.tm.values; o=g.o.values; h=g.h.values; l=g.l.values; c=g.c.values; pc=g.pc.iloc[0]; rv=g.rv.iloc[0]
    early=(tm<='10:15'); 
    if not early.any() or h[early].max()<pc*1.03: continue
    spike=int(np.argmax((h>=pc*1.03)&early))             # first candle that touched +3%
    for tgt_mode,(stp) in (('p4',0.02),('hi',0.02)):
        pass
    def sim(i,ent,H,tmode):
        stop=ent*0.98
        tgt=ent*1.04 if tmode=='p4' else max(H,ent*1.01)
        if l[i]<=stop: return ('stop',stop)              # fill candle itself: stop-first
        for j in range(i+1,len(c)):
            if o[j]<=stop: return ('stop',o[j])
            if l[j]<=stop: return ('stop',stop)
            if h[j]>=tgt: return ('tgt',tgt)
            if tm[j]>='15:00': return ('time',c[j])
        return ('time',c[-1])
    H=h[:spike+1].max(); res={}
    for pb,name in ((0.015,'A_limit1.5'),(0.03,'B_limit3')):
        lvl=H*(1-pb)
        for i in range(spike+1,len(c)):
            if tm[i]>'12:00': break
            H=max(H,h[i-1]) if i-1>spike else H
            lvl=H*(1-pb)
            if lvl<pc*1.015: continue
            if l[i]<=lvl*0.999: res[name]=(i,lvl*(1+SLIP),H); break
    # C: pullback >=1.5% from high, then first green candle closing above previous candle's high (confirmation)
    H=h[:spike+1].max(); armed=False
    for i in range(spike+1,len(c)):
        if tm[i]>'12:00': break
        if armed and c[i]>o[i] and c[i]>h[i-1] and c[i]>=pc*1.015: res['C_reclaim']=(i,c[i]*(1+SLIP),H); break
        H=max(H,h[i-1]); 
        if l[i]<=H*0.985: armed=True
    # controls: K1 = buy 10:30 close; K2 = buy at the close of the candle after the spike
    j=int(np.argmax(tm>'10:15')) if (tm>'10:15').any() else None
    if j is not None and tm[j]<'10:45': res['K1_1030close']=(j-1 if j>0 else j, c[j-1]*(1+SLIP),h[:j].max())
    res['K2_afterspike']=(min(spike,len(c)-2), c[min(spike,len(c)-2)]*(1+SLIP), h[:spike+1].max())
    for name,(i,ent,Hh) in res.items():
        for tmode in ('p4','hi'):
            why,px=sim(i,ent,Hh,tmode); net=px*(1-SLIP)/ent-1-FEE
            for filt in ('all','rv2'):
                if filt=='rv2' and not rv>=2: continue
                rows.append(dict(sym=s,date=dt_,entry=name,exit=tmode,filt=filt,tm=tm[i],net=net,why=why))
t=pd.DataFrame(rows); t.to_pickle('/tmp/gr/work/pullback_trades.pkl')
def line(g):
    n=len(g); 
    if n<2: return f'n={n}'
    se=g.net.std(ddof=1)/np.sqrt(n); return f'n={n:5d} win={100*(g.net>0).mean():3.0f}% avg={100*g.net.mean():+.2f}% t={g.net.mean()/se:+.1f} sum={100*g.net.sum():+.0f}%'
for (e,ex,f),g in t.groupby(['entry','exit','filt']):
    print(f'{e:15s} {ex:3s} {f:3s} | DEV {line(g[g.date<DEV])} | HOLD {line(g[g.date>=DEV])}')
