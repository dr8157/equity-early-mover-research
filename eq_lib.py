import json,os,glob,numpy as np,pandas as pd
def load15(d='/tmp/gr/eq15'):
    fr=[]
    for f in sorted(glob.glob(d+'/*.json')):
        sym=os.path.basename(f)[:-5]; c=json.load(open(f))
        if not c: continue
        x=pd.DataFrame([r[:6] for r in c],columns=['ts','o','h','l','c','v']); x['sym']=sym; fr.append(x)
    x=pd.concat(fr,ignore_index=True); x['ts']=pd.to_datetime(x['ts']); x['date']=x.ts.dt.normalize(); x['tm']=x.ts.dt.strftime('%H:%M')
    x=x[(x.tm>='09:15')&(x.tm<='15:15')]
    body_hi=x[['o','c']].max(axis=1); body_lo=x[['o','c']].min(axis=1)
    bad_h=x.h>body_hi*1.10; bad_l=x.l<body_lo*0.90; load15.flagged=(int(bad_h.sum()),int(bad_l.sum()))
    x.loc[bad_h,'h']=body_hi[bad_h]; x.loc[bad_l,'l']=body_lo[bad_l]            # impossible wicks (feed glitches such as a 97,405 high on 12 May 2025) are clipped to the candle body
    x=x.drop_duplicates(['sym','ts']).sort_values(['sym','ts']).reset_index(drop=True)
    return x

def build(x):
    """per symbol-day table of the opening candle + previous close, 14d avg first-candle volume, and 9:30 change for peers"""
    g=x.groupby(['sym','date'])
    last=g.agg(lc=('c','last'),dh=('h','max'),dl=('l','min'),n=('c','size')).reset_index()
    f=x[x.tm=='09:15'][['sym','date','o','h','l','c','v']].rename(columns=dict(o='fo',h='fh',l='fl',c='fc',v='fv'))
    d=last.merge(f,on=['sym','date'],how='inner').sort_values(['sym','date']).reset_index(drop=True)
    d['pc']=d.groupby('sym').lc.shift(1); d['gap']=d.fo/d.pc-1; d['chg']=d.fc/d.pc-1
    d['dgap']=d.groupby('sym').date.diff().dt.days
    d['avgv']=d.groupby('sym').fv.transform(lambda s:s.shift(1).rolling(14,min_periods=10).mean())
    d['rv']=d.fv/d.avgv
    d['h10']=d.groupby('sym').dh.transform(lambda s:s.shift(1).rolling(10,min_periods=5).max())
    d['h5']=d.groupby('sym').dh.transform(lambda s:s.shift(1).rolling(5,min_periods=3).max())
    d['dv_prev']=d.groupby('sym').fv.shift(1)
    d['dayvol']=x.groupby(['sym','date']).v.sum().reindex(pd.MultiIndex.from_frame(d[['sym','date']])).values
    d['dayvol_avg']=d.groupby('sym').dayvol.transform(lambda s:s.shift(1).rolling(14,min_periods=10).mean())
    d['prev_dayvol_ratio']=d.groupby('sym').dayvol.shift(1)/d.dayvol_avg
    d['prev_ret']=d.groupby('sym').lc.pct_change().shift(1)
    # peers: 10 most-correlated stocks over the previous 60 sessions, refreshed monthly
    R=d.pivot(index='date',columns='sym',values='lc').pct_change(); C=d.pivot(index='date',columns='sym',values='chg')
    peer={}; months=sorted({(t.year,t.month) for t in R.index}); dates=R.index
    for (yy,mm) in months:
        first=dates[(dates.year==yy)&(dates.month==mm)][0]; hist=R[R.index<first].tail(60)
        if len(hist)<40: continue
        cr=hist.corr(min_periods=40).copy(); a=cr.to_numpy().copy(); np.fill_diagonal(a,np.nan); cr=pd.DataFrame(a,index=cr.index,columns=cr.columns)
        for s in cr.columns: peer[(yy,mm,s)]=cr[s].nlargest(10).index.tolist()
    pm=[]
    for s,dd in zip(d.sym,d.date):
        pr=peer.get((dd.year,dd.month,s)); pm.append(np.nanmedian(C.loc[dd,pr].values) if pr and dd in C.index else np.nan)
    d['peer']=pm
    return d
