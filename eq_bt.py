import numpy as np,pandas as pd
from eq_lib import *
SLIP=0.0003; FEE=0.00065
def run(x,d,p):
    """p: dict of rule parameters. returns trades DataFrame"""
    q=d[(d.rv>=p['rv'])&(d.gap.abs()<p['gap_max'])&(d.chg>=p['chg_lo'])&(d.chg<=p['chg_hi'])&d.pc.notna()&(d.dgap<=6)&(d.gap>-0.2)&(d.gap<0.2)].copy()
    if 'mkt' not in q: q['mkt']=q.groupby('date').chg.transform('median') if False else q.date.map(d.groupby('date').chg.median())
    if p.get('peer'): q=q[q.peer>p.get('peer_min',0)]
    if p.get('mkt_min') is not None: q=q[q.mkt>p['mkt_min']]
    if p.get('prevsurge'): q=q[q.prev_dayvol_ratio>=p['prevsurge']]
    if p.get('prev_ret_max') is not None: q=q[q.prev_ret<=p['prev_ret_max']]
    xs=x.merge(q[['sym','date','fh','fl','h10','h5','pc','rv','gap','chg','peer','prev_dayvol_ratio']],on=['sym','date'])
    out=[]
    for (s,dt_),g in xs.groupby(['sym','date']):
        g=g.sort_values('ts').reset_index(drop=True); fh=g.fh[0]; row=g.iloc[0]
        e=None; seen_v=g.v[0]
        for i in range(1,len(g)):
            c=g.iloc[i]
            if c.tm>p.get('last_entry','10:00'): break          # candle start; its close = start+15min
            red_vol = p.get('skip_redvol',True) and c.c<c.o and c.v>=seen_v
            if red_vol: break
            if c.c>fh and c.c>c.o:
                ent=c.c*(1+SLIP)
                if p.get('overhead',0.02) is not None and row.h10>ent and row.h10<=ent*(1+p.get('overhead',0.02)): break
                e=(i,ent); break
            seen_v=max(seen_v,c.v)
        if e is None: continue
        i,ent=e
        if p.get('struct'): stop=max(row.fl*0.999,ent*(1-p['stop'])); stop=min(stop,ent*(1-p.get('min_risk',0.006)))
        else: stop=ent*(1-p['stop'])
        risk=ent-stop; tgt=ent+p['rmult']*risk if p.get('rmult') else ent*(1+p['target']); res=None; mfe=0.0; tmax=p.get('tmax','15:00')
        for j in range(i+1,len(g)):
            c=g.iloc[j]; mfe=max(mfe,c.h/ent-1)
            if c.o<=stop: res=('stop',c.o); break
            if c.l<=stop: res=('stop',stop); break
            if c.h>=tgt: res=('target',tgt); break
            if c.tm>=tmax: res=('time',c.c); break
            if p.get('be_at') and c.h>=ent*(1+p['be_at']): stop=max(stop,ent*1.001)
            if p.get('trail'): stop=max(stop,c.h*(1-p['trail']))
        if res is None: res=('time',g.iloc[-1].c)
        px=res[1]*(1-SLIP); gross=px/ent-1; net=gross-FEE
        out.append(dict(sym=s,date=dt_,entry_tm=g.iloc[i].tm,ent=ent,why=res[0],gross=gross,net=net,R=net/(risk/ent),mfe=mfe,rv=row.rv,gap=row.gap,chg=row.chg,peer=row.peer,prevsurge=row.prev_dayvol_ratio))
    return pd.DataFrame(out)
def summ(t,label=''):
    if len(t)==0: return f'{label}: 0 trades'
    r=t.R; se=r.std(ddof=1)/np.sqrt(len(r)) if len(r)>1 else np.nan
    gp=t.net[t.net>0].sum(); gl=-t.net[t.net<0].sum()
    return f"{label}: n={len(t)} win={100*(t.net>0).mean():.0f}% target={100*(t.why=='target').mean():.0f}% stop={100*(t.why=='stop').mean():.0f}% avg_net={100*t.net.mean():.2f}% exp={r.mean():+.3f}R (±{1.96*se:.3f}) PF={gp/gl if gl>0 else float('inf'):.2f} sumNet={100*t.net.sum():.0f}%"
