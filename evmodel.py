import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
ev=pd.read_pickle('evtrade.pkl'); ev=ev[ev.net_A.notna()].copy()
F=['rv','prev_dayvol_ratio','v_trend','rv_cum','first_rng','first_body','first_closeloc','avg_rng','range_exp','gap','chg_now','hi1030','vwap_dist','pull_from_hi','mom60','green','prev_ret','ret5','ret20','dist_h60','dist_h10','supply_above','maxret120','circ60','logturn','logprice','mkt','peer']
ev[F]=ev[F].replace([np.inf,-np.inf],np.nan)
for c in F: ev[c]=ev[c].clip(ev[c].quantile(0.005),ev[c].quantile(0.995))
tr=ev[ev.yr<=2025]; te=ev[ev.yr==2026]
def auc(y,v):
    y=np.asarray(y); r=pd.Series(v).rank().values; n1=y.sum(); n0=len(y)-n1; return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
models={'logit':make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(C=0.3,max_iter=2000)),
        'gbm':make_pipeline(SimpleImputer(strategy='median'),HistGradientBoostingClassifier(max_depth=3,learning_rate=0.05,max_iter=150,l2_regularization=5,random_state=0))}
for tgt in ('y10','y19'):
    for mn,m in models.items():
        m.fit(tr[F],tr[tgt]); p_te=m.predict_proba(te[F])[:,1]; p_tr=m.predict_proba(tr[F])[:,1]
        te=te.assign(**{f's_{mn}_{tgt}':p_te})
        print(f'{tgt} {mn}: AUC train {auc(tr[tgt],p_tr):.3f}  TEST(2026) {auc(te[tgt],p_te):.3f}')
        for top in (0.02,0.05,0.10):
            k=int(len(te)*top); sel=te.sort_values(f's_{mn}_{tgt}',ascending=False).head(k)
            print(f'   top {int(top*100)}% (n={k}): hit y10 {100*sel.y10.mean():.1f}% y15 {100*sel.y15.mean():.1f}% y19 {100*sel.y19.mean():.1f}% | net per trade A {100*sel.net_A.mean():+.2f}% win {100*(sel.net_A>0).mean():.0f}% | D {100*sel.net_D.mean():+.2f}% | C {100*sel.net_C.mean():+.2f}%')
te.to_pickle('te_scored.pkl')
