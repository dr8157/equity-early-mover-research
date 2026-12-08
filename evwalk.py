import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
exec(open('evmodel.py').read().split("tr=ev[ev.yr<=2025]")[0].split("ev=pd.read_pickle")[0])
ev=pd.read_pickle('evtrade.pkl'); ev=ev[ev.net_A.notna()&ev.fwd_mfe.notna()].copy()
F=['rv','prev_dayvol_ratio','v_trend','rv_cum','first_rng','first_body','first_closeloc','avg_rng','range_exp','gap','chg_now','hi1030','vwap_dist','pull_from_hi','mom60','green','prev_ret','ret5','ret20','dist_h60','dist_h10','supply_above','maxret120','circ60','logturn','logprice','mkt','peer']
ev[F]=ev[F].replace([np.inf,-np.inf],np.nan)
for c in F: ev[c]=ev[c].clip(ev[c].quantile(0.005),ev[c].quantile(0.995))
ev['f5']=(ev.fwd_mfe>=0.05).astype(int); ev['f10']=(ev.fwd_mfe>=0.10).astype(int)
ev['half']=np.where(ev.date<'2025-01-01','2024H2',np.where(ev.date<'2025-07-01','2025H1',np.where(ev.date<'2026-01-01','2025H2','2026')))
def auc(y,v):
    y=np.asarray(y); r=pd.Series(v).rank().values; n1=y.sum(); n0=len(y)-n1; return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
NETS=[c for c in ev.columns if c.startswith('net_')]
print('base rates all events: fwd +5%',round(ev.f5.mean(),3),' fwd +10%',round(ev.f10.mean(),3),' | mean net by design:',{c:round(100*ev[c].mean(),2) for c in NETS})
print('forward label AUCs (single features, all 2024-26):',{f:round(auc(ev.f5,ev[f].fillna(ev[f].median())),3) for f in ('rv_cum','avg_rng','chg_now','supply_above','first_rng','rv','range_exp')})
folds=[('2025H2',['2024H2','2025H1']),('2026',['2024H2','2025H1','2025H2'])]
for tname,trainsets in folds:
    tr=ev[ev.half.isin(trainsets)]; te=ev[ev.half==tname]
    m=make_pipeline(SimpleImputer(strategy='median'),HistGradientBoostingClassifier(max_depth=3,learning_rate=0.05,max_iter=150,l2_regularization=5,random_state=0)).fit(tr[F],tr.f5)
    te=te.assign(sc=m.predict_proba(te[F])[:,1]); print(f'\nTEST {tname}: n={len(te)} AUC(fwd+5%)={auc(te.f5,te.sc):.3f} base fwd+5% {100*te.f5.mean():.1f}%')
    for top in (0.02,0.05,0.10):
        sel=te.sort_values('sc',ascending=False).head(int(len(te)*top))
        print(f'  top {int(top*100):2d}% n={len(sel):4d} fwd+5%: {100*sel.f5.mean():.0f}% fwd+10%: {100*sel.f10.mean():.0f}% meanFwdRet {100*sel.fwd_ret.mean():+.2f}% | net/trade: '+' '.join(f"{c[4]}={100*sel[c].mean():+.2f}%(w{100*(sel[c]>0).mean():.0f})" for c in NETS))
