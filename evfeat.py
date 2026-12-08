import pandas as pd,numpy as np
from eq_lib import *
x=load15(); d=pd.read_pickle('/tmp/gr/work/d_full.pkl'); ev=pd.read_pickle('/tmp/gr/work/ev.pkl')
d['mkt']=d.groupby('date').chg.transform('median')
ev=ev[ev.hi1030>=0.03].copy()
# daily history features per symbol
d=d.sort_values(['sym','date']); d['dret']=d.groupby('sym').lc.pct_change()
d['maxret120']=d.groupby('sym').dret.transform(lambda s:s.shift(1).rolling(120,min_periods=30).max())
d['circ60']=d.groupby('sym').dret.transform(lambda s:(s.shift(1)>=0.09).rolling(60,min_periods=20).sum())
d['ret5']=d.groupby('sym').lc.transform(lambda s:s.shift(1)/s.shift(6)-1); d['ret20']=d.groupby('sym').lc.transform(lambda s:s.shift(1)/s.shift(21)-1)
d['rng10']=d.groupby('sym').apply(lambda g:((g.dh-g.dl)/g.lc).shift(1).rolling(10,min_periods=5).mean()).reset_index(level=0,drop=True)
d['h60']=d.groupby('sym').dh.transform(lambda s:s.shift(1).rolling(60,min_periods=20).max())
d['avgturn']=d.dayvol_avg*d.lc/1e7
dh=d[['sym','date','fo','fh','fl','fc','fv','avgv','rv','gap','pc','h10','h5','prev_ret','prev_dayvol_ratio','mkt','peer','maxret120','circ60','ret5','ret20','rng10','h60','avgturn','dgap']]
ev=ev.merge(dh,on=['sym','date'],suffixes=('','_d'))
# intraday features up to 10:30 (candles starting 09:15..10:15)
w=x[x.tm<='10:15'].merge(ev[['sym','date']],on=['sym','date']).sort_values(['sym','date','ts'])
w['tp']=(w.h+w.l+w.c)/3; w['pv']=w.tp*w.v
g=w.groupby(['sym','date'])
f=g.agg(vol_cum=('v','sum'),pv=('pv','sum'),hi=('h','max'),lo=('l','min'),last_c=('c','last'),ncan=('c','size'),green=('c',lambda s:0)).reset_index()
w['gr']=(w.c>w.o).astype(int); f['green']=g.gr.sum().values
w['rngp']=(w.h-w.l)/w.o; f['avg_rng']=g.rngp.mean().values; f['last_rng']=g.rngp.last().values
f['vwap']=f.pv/f.vol_cum
f['v_last2']=g.v.apply(lambda s:s.iloc[-2:].sum()).values; f['v_first']=g.v.first().values
f['v_trend']=f.v_last2/(2*f.v_first)                      # volume still strong vs first candle?
f['c_prev2']=g.c.apply(lambda s:s.iloc[-3] if len(s)>=3 else np.nan).values
ev=ev.merge(f,on=['sym','date'])
ev['vwap_dist']=ev.last_c/ev.vwap-1; ev['pull_from_hi']=ev.last_c/ev.hi-1; ev['mom60']=ev.last_c/ev.c_prev2-1
ev['rv_cum']=ev.vol_cum/(ev.avgv*3.0)      # rough: cumulative first 5 candles vs 3 first-candle-equivalents of average (relative scale only)
ev['range_exp']=ev.avg_rng/ev.rng10
ev['first_rng']=ev.fh/ev.fl-1; ev['first_body']=(ev.fc-ev.fo)/ev.fo; ev['first_closeloc']=(ev.fc-ev.fl)/(ev.fh-ev.fl).replace(0,np.nan)
ev['dist_h60']=ev.last_c/ev.h60-1; ev['dist_h10']=ev.last_c/ev.h10-1
ev['chg_now']=ev.last_c/ev.pc-1; ev['logprice']=np.log(ev.last_c); ev['logturn']=np.log(ev.avgturn.clip(lower=1e-3))
# volume profile / overhead supply proxy: share of last-10-session volume traded (typical price) above the 10:30 price
xs=x.copy(); xs['tp']=(xs.h+xs.l+xs.c)/3
sup=[]
for s,e in ev.groupby('sym'):
    xx=xs[xs.sym==s]; dates=np.sort(xx.date.unique()); by={dt_:g for dt_,g in xx.groupby('date')}
    idx={dt_:i for i,dt_ in enumerate(dates)}
    for r in e.itertuples():
        i=idx[r.date]; prev=[by[dates[k]] for k in range(max(0,i-10),i)]
        if len(prev)<5: sup.append(np.nan); continue
        p=pd.concat(prev); tot=p.v.sum(); sup.append(p.v[p.tp>r.last_c].sum()/tot if tot>0 else np.nan)
ev['supply_above']=sup
ev['y10']=(ev.dayhi>=0.10).astype(int); ev['y15']=(ev.dayhi>=0.15).astype(int); ev['y19']=(ev.dayhi>=0.19).astype(int)
ev.to_pickle('/tmp/gr/work/evfeat.pkl'); print(len(ev), ev.y10.sum(), ev.y15.sum(), ev.y19.sum()); print(ev.groupby('yr')[['y10','y15','y19']].agg(['size','sum']))
